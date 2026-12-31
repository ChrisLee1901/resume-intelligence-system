"""Index resume sections and find the passages that answer a question (BM25 + vectors, RRF)."""
import json
import math
import re
import sys
import unicodedata
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path

from ris import config, docs, extract, gemini

INDEX = gemini.ROOT / ".ris" / "index"
FILE = "index.json"  # the whole index is one file, so replacing it is atomic
MAX_WORDS = 250
RRF_K = 60

WORDS = (r"experience|employment|work history|education|skills|projects?|certifications?|certificates|summary|"
         r"profile|objective|awards|honors|achievements|activities|languages|contact|interests|references|"
         r"publications|courses|volunteering|kinh nghiệm(?: làm việc)?|học vấn|kỹ năng|dự án|chứng chỉ|"
         r"mục tiêu(?: nghề nghiệp)?|giải thưởng|hoạt động|liên hệ|sở thích|giới thiệu")
EXTRA = r"work|professional|employment|technical|personal|academic|selected|key|core|career|relevant|volunteer"
# a whole line that is only a section title
HEADING = re.compile(rf"(?:(?:{EXTRA}) )*(?:{WORDS})(?: (?:and|&) (?:{WORDS}))?(?: (?:{EXTRA}|history))?")


@dataclass
class Chunk:
    resume_id: str
    candidate: str
    page: int
    section: str
    text: str
    first: bool = False  # the opening passage of the resume, usually name and contacts

    def search_text(self) -> str:
        return f"{self.candidate} | {self.section}\n{self.text}"


def _heading(line: str) -> str | None:
    title = line.strip().rstrip(":").strip()
    folded = " ".join(unicodedata.normalize("NFC", title).casefold().split())
    return " ".join(title.split()) if title[:1].isupper() and HEADING.fullmatch(folded) else None


def chunk(resume_id: str, candidate: str, pages: list[docs.Page]) -> list[Chunk]:
    """Cut each page at section titles and every MAX_WORDS words; each text is a verbatim slice of its page."""
    chunks, section = [], "header"
    for page in pages:
        spans, words, body = [], 0, False  # spans: (start, end) of the lines in the open chunk

        def close():
            if spans:
                text = page.text[spans[0][0]:spans[-1][1]].strip()
                if text:
                    chunks.append(Chunk(resume_id, candidate, page.number, section, text))

        # a line, or a MAX_WORDS piece of a very long one
        for m in re.finditer(rf"(?:\S+[^\S\n]*){{1,{MAX_WORDS}}}|\n", page.text):
            count = len(m[0].split())
            if not count:
                continue
            title = _heading(m[0])
            if (title and body) or words + count > MAX_WORDS:
                close()
                spans, words, body = [], 0, False
            section = title or section
            body = body or not title
            spans.append(m.span())
            words += count
        close()
    if not chunks:  # nothing readable: the resume must still show up
        chunks.append(Chunk(resume_id, candidate, 1, section, candidate))
    chunks[0].first = True
    return chunks


def tokens(text: str) -> list[str]:
    """Lowercase words, keeping C++, C#, .NET and Node.js whole."""
    text = unicodedata.normalize("NFKC", text).casefold()
    return re.findall(r"(?:(?<!\w)\.)?\w[\w+#]*(?:\.\w[\w+#]*)*", text)


def bm25(query: list[str], documents: list[list[str]], k1: float = 1.5, b: float = 0.75) -> list[int]:
    """Indexes of the documents sharing a word with the query, best first."""
    counts = [Counter(d) for d in documents]
    average = sum(map(len, documents)) / len(documents) if documents else 0
    scores = Counter()
    for term in set(query):
        found = [i for i, c in enumerate(counts) if term in c]
        idf = math.log(1 + (len(documents) - len(found) + 0.5) / (len(found) + 0.5))
        for i in found:
            tf = counts[i][term]
            scores[i] += idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * len(documents[i]) / average))
    return sorted(scores, key=lambda i: (-scores[i], i))


def rrf(rankings: list[list[int]], k: int = RRF_K) -> list[int]:
    """Reciprocal rank fusion."""
    scores = Counter()
    for ranking in rankings:
        for position, i in enumerate(ranking, 1):
            scores[i] += 1 / (k + position)
    return sorted(scores, key=lambda i: (-scores[i], i))


def _cosine(a: list[float], b: list[float]) -> float:
    norms = math.hypot(*a) * math.hypot(*b)
    return sum(x * y for x, y in zip(a, b)) / norms if norms else 0.0


def build_index(items: list[tuple[dict, list[docs.Page]]], folder: Path, *, strict: bool = False) -> None:
    """Replace the index in `folder`. Each dict is the extracted resume plus its "resume_id"."""
    resumes, chunks = {}, []
    for data, pages in items:
        data = dict(data)
        resume_id = data.pop("resume_id")
        candidate = data.get("name") or resume_id
        resumes[resume_id] = {"candidate": candidate, "data": data, "pages": [asdict(p) for p in pages]}
        chunks += chunk(resume_id, candidate, pages)
    model = config.load()["RIS_EMBED_MODEL"]
    try:
        vectors = gemini.embed([c.search_text() for c in chunks])
    except gemini.ApiError as e:  # BM25 still works without vectors
        if strict:  # eval must not score a BM25-only index as the shipped system
            raise
        print(f"warning: embedding failed, index is BM25 only: {e}", file=sys.stderr)
        model, vectors = None, []
    folder.mkdir(parents=True, exist_ok=True)
    extract._write(folder / FILE, {"embed_model": model, "resumes": resumes,
                                   "chunks": [asdict(c) for c in chunks], "vectors": vectors})


def load(folder: Path) -> dict:
    """{"resumes": {id: {"candidate", "data", "pages": [Page]}}, "chunks": [Chunk], "vectors": [...]}"""
    index = json.loads((folder / FILE).read_text(encoding="utf-8"))
    for resume in index["resumes"].values():
        resume["pages"] = [docs.Page(**p) for p in resume["pages"]]
    index["chunks"] = [Chunk(**c) for c in index["chunks"]]
    return index


def rank(question: str, folder: Path, *, hybrid: bool = True, strict: bool = False) -> list[Chunk]:
    """All chunks, best first. strict=True raises instead of falling back to BM25 (for eval)."""
    index = load(folder)
    chunks = index["chunks"]
    rankings = [bm25(tokens(question), [tokens(c.search_text()) for c in chunks])]
    model = config.load()["RIS_EMBED_MODEL"]
    if hybrid and index.get("embed_model") != model:
        problem = f"the index was embedded with {index.get('embed_model') or 'nothing'}, not {model}: run index again"
        if strict:
            raise gemini.ApiError(problem)
        print(f"warning: {problem}; ranking with BM25 only", file=sys.stderr)
    elif hybrid:
        try:
            [query] = gemini.embed([question])
        except gemini.ApiError as e:
            if strict:
                raise
            print(f"warning: embedding failed, ranking with BM25 only: {e}", file=sys.stderr)
        else:
            similarity = [_cosine(query, v) for v in index["vectors"]]
            rankings.append(sorted(range(len(chunks)), key=lambda i: -similarity[i]))
    order = rrf(rankings)
    order += sorted(set(range(len(chunks))) - set(order))
    return [chunks[i] for i in order]


def _cost(chunks: list[Chunk]) -> int:
    return sum(len(c.search_text()) // 4 + 1 for c in chunks)


def select(ranked: list[Chunk], *, mode: str = "per_resume", k: int = 3) -> list[Chunk]:
    """Chunks to show the model, in ranked order.

    per_resume: up to k per resume, always including its first chunk. global: top k. all: everything.
    Over RIS_MAX_CONTEXT_TOKENS or 3/4 of RIS_TPM, k is lowered, but never below 1 (so no resume is dropped).
    """
    if mode == "all":
        return list(ranked)
    if mode not in ("per_resume", "global"):
        raise ValueError(f"unknown select mode: {mode}")
    groups = {}
    for c in ranked:
        groups.setdefault(c.resume_id, []).append(c)
    cfg = config.load()
    budget = min(cfg["RIS_MAX_CONTEXT_TOKENS"], cfg["RIS_TPM"] * 3 // 4)  # one prompt must fit a minute's quota
    for n in range(max(k, 1), 0, -1):
        if mode == "global":
            chosen = ranked[:n]
        else:
            keep = set()
            for group in groups.values():
                opening = [c for c in group if c.first][:1]
                keep.update(map(id, (opening + [c for c in group if not c.first])[:n]))
            chosen = [c for c in ranked if id(c) in keep]
        if _cost(chosen) <= budget:
            break
    return chosen


def index_folder(folder: Path, out: Path = INDEX) -> int:
    """Extract (through its cache) and index every resume; return 1 if none could be indexed, else 0."""
    resumes, items = docs.find_resumes(folder), []
    if not resumes:  # the output folder of `extract`
        resumes = [(p.stem, p) for p in sorted(folder.glob("*.json"))]
    for resume_id, path in resumes:
        try:
            if path.suffix == ".json":
                data = json.loads(path.read_text(encoding="utf-8"))
                stored = extract.pages_file(resume_id, data)
                if not stored.is_file():
                    raise ValueError(f"{path.name} has no page text here: give index the folder of resume files")
                pages = [docs.Page(**p) for p in json.loads(stored.read_text(encoding="utf-8"))]
            else:
                data, pages = extract.extract(resume_id, path)
            items.append((data | {"resume_id": resume_id}, pages))
        except gemini.DailyQuota:  # out of quota: a partial index must not replace a complete one
            raise
        except Exception as e:  # one bad file must not stop the batch
            extract._report(resume_id, e)
    if not items:
        print(f"error: no resume in {folder} could be read, index left unchanged", file=sys.stderr)
        return 1
    build_index(items, out)
    print(f"indexed {len(items)} of {len(resumes)} resumes into {out}")
    return 0
