"""Find resume files, read their text page by page, and check quotes against it."""
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

import pymupdf

SUFFIXES = {".pdf", ".jpg", ".jpeg", ".png"}
MIN_TEXT = 30  # a PDF page with fewer characters is treated as a scan
MIN_LINE = 8  # shorter quote lines ("at", "2021") prove nothing on their own


@dataclass
class Page:
    number: int
    text: str
    scanned: bool


def find_resumes(folder: Path) -> list[tuple[str, Path]]:
    paths = sorted(p for p in Path(folder).rglob("*") if p.suffix.lower() in SUFFIXES and p.is_file())
    stems = [p.stem.casefold() for p in paths]
    used, found = set(), []
    for path in paths:
        base = path.stem
        if stems.count(base.casefold()) > 1:
            base += "_" + path.suffix[1:].lower()
        resume_id, n = base, 1
        while resume_id.casefold() in used:  # same name in two subfolders
            n += 1
            resume_id = f"{base}_{n}"
        used.add(resume_id.casefold())
        found.append((resume_id, path))
    return sorted(found)


def _clean(text: str) -> str:
    """Drop private-use glyphs (icon fonts) and lone surrogates, which cannot be encoded as UTF-8."""
    return re.sub(r"[\ud800-\uf8ff]", "", text)


def load_pages(path: Path) -> list[Page]:
    """Raises on a broken or password-protected PDF."""
    if path.suffix.lower() != ".pdf":
        return [Page(1, "", True)]
    with pymupdf.open(path) as doc:
        if doc.needs_pass:
            raise ValueError(f"{path.name}: password-protected PDF")
        if not doc.page_count:
            raise ValueError(f"{path.name}: PDF has no pages")
        texts = [_clean(page.get_text()) for page in doc]
    return [Page(i, t, len(t.strip()) < MIN_TEXT) for i, t in enumerate(texts, 1)]


def _fold(s: str) -> str:
    # PDF fonts often encode '-' as a soft hyphen (U+00AD)
    s = unicodedata.normalize("NFKC", s.replace("\u00ad", "-"))
    s = re.sub(r"[\u2010-\u2015]", "-", s).replace("\u2022", " ").replace("\u2019", "'")
    return s.casefold()


def _norm_spans(s: str) -> tuple[str, list[tuple[int, int]]]:
    """Normalized text plus, for each of its characters, the span of `s` it came from."""
    clusters: list[list[int]] = []
    for i, ch in enumerate(s):
        if clusters and unicodedata.combining(ch):  # keep decomposed accents with their letter
            clusters[-1][1] = i + 1
        else:
            clusters.append([i, i + 1])
    out, spans = [], []
    for start, end in clusters:
        for ch in _fold(s[start:end]):
            if ch.isspace():
                if not out or out[-1] == " ":
                    continue
                ch = " "
            out.append(ch)
            spans.append((start, end))
    if out and out[-1] == " ":
        out.pop()
        spans.pop()
    return "".join(out), spans


def norm(s: str) -> str:
    return _norm_spans(s)[0]


def match_quote(quote: str, page_text: str) -> str | None:
    """The verbatim span of the page matching the quote, else its longest matching line, else None."""
    page, spans = _norm_spans(page_text)

    def find(needle: str) -> str | None:
        at = page.find(needle)
        return page_text[spans[at][0]:spans[at + len(needle) - 1][1]] if needle and at >= 0 else None

    whole = find(norm(quote))
    if whole is not None:
        return whole
    for line in sorted(map(norm, quote.splitlines()), key=len, reverse=True):
        if len(line) >= MIN_LINE and (span := find(line)) is not None:
            return span
    return None
