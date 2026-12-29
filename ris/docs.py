"""Find resume files, read their text page by page, and check quotes against it."""
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

import pymupdf

SUFFIXES = {".pdf", ".jpg", ".jpeg", ".png"}
MIN_TEXT = 30  # a PDF page with fewer characters is treated as a scan
MIN_TEXT_OVER_IMAGE = 200  # under an image covering most of the page, this little text is a stamp or header
MIN_LINE = 8  # shorter quote lines ("at", "2021") prove nothing on their own


@dataclass
class Page:
    number: int
    text: str
    scanned: bool


def find_resumes(folder: Path) -> list[tuple[str, Path]]:
    folder = Path(folder)
    paths = sorted(p for p in folder.rglob("*") if p.suffix.lower() in SUFFIXES and p.is_file()
                   and not any(part.startswith(".") or part == "__MACOSX" for part in p.relative_to(folder).parts))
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


def _scanned(page: pymupdf.Page) -> bool:
    chars = len(_clean(page.get_text()).strip())
    if chars >= MIN_TEXT_OVER_IMAGE:
        return False
    if chars < MIN_TEXT:
        return True
    area = page.rect * page.derotation_matrix  # image boxes are in unrotated coordinates
    covered = sum((pymupdf.Rect(image["bbox"]) & area).get_area() for image in page.get_image_info())
    return covered > area.get_area() / 2


def load_pages(path: Path) -> list[Page]:
    """Raises on a broken or password-protected PDF."""
    if path.suffix.lower() != ".pdf":
        return [Page(1, "", True)]
    with pymupdf.open(path) as doc:
        if doc.needs_pass:
            raise ValueError(f"{path.name}: password-protected PDF")
        if not doc.page_count:
            raise ValueError(f"{path.name}: PDF has no pages")
        return [Page(i, _clean(page.get_text()), _scanned(page)) for i, page in enumerate(doc, 1)]


QUOTES = str.maketrans("\u2018\u2019\u201c\u201d", "''\"\"")


def _fold(s: str) -> str:
    # PDF fonts often encode '-' as a soft hyphen (U+00AD)
    s = unicodedata.normalize("NFKC", s.replace("\u00ad", "-"))
    s = re.sub(r"[\u2010-\u2015]", "-", s).replace("\u2022", " ").translate(QUOTES)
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
