"""Check that the dataset is complete and consistent. Run: uv run python data/check_dataset.py"""

import json
import sys
from collections import Counter
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parent.parent
LABELS = ROOT / "labels"
IMAGES = {".jpg", ".jpeg", ".png"}
TYPES = {"single", "list", "compare", "jd", "unanswerable"}
SPLITS = {"dev", "test"}
NEW = ("tune", "holdout")  # the later questions, one file per split
KEYS = {"id", "question", "type", "split", "answerable", "accept", "reject", "candidates", "sources"}


def read_resumes(folder: Path) -> tuple[dict[str, int], Counter]:
    """Page count per resume id, and how many files of each kind."""
    pages, kinds = {}, Counter()
    for path in sorted(folder.iterdir()):
        if path.suffix.lower() in IMAGES:
            count, kind = 1, "image"
        elif path.suffix.lower() == ".pdf":
            with pymupdf.open(path) as doc:
                count = len(doc)
                kind = "text pdf" if any(p.get_text().strip() for p in doc) else "scanned pdf"
        else:
            continue
        if path.stem in pages:
            sys.exit(f"FAIL duplicate resume id {path.stem}")
        pages[path.stem] = count
        kinds[kind] += 1
    return pages, kinds


def check_question(q: dict, pages: dict[str, int], splits: set[str] = SPLITS) -> list[str]:
    if set(q) != KEYS:
        return [f"keys differ from the format: {sorted(set(q) ^ KEYS)}"]
    errors = []
    if q["type"] not in TYPES:
        errors.append(f"bad type {q['type']!r}")
    if q["split"] not in splits:
        errors.append(f"bad split {q['split']!r}")
    if q["answerable"] is not (q["type"] != "unanswerable"):
        errors.append("answerable does not match type")
    if q["answerable"] and not (q["accept"] and q["sources"]):
        errors.append("answerable but accept or sources is empty")
    if not q["answerable"] and (q["accept"] or q["candidates"] or q["sources"]):
        errors.append("unanswerable but has accept, candidates or sources")
    if not all(isinstance(g, list) and g and all(isinstance(s, str) and s.strip() for s in g) for g in q["accept"]):
        errors.append("accept must be a list of non-empty lists of strings")
    if not all(isinstance(r, str) and r.strip() for r in q["reject"]):
        errors.append("reject must be a list of non-empty strings")
    if any(r.lower() in s.lower() for r in q["reject"] for g in q["accept"] for s in g):
        errors.append("a reject string is part of an accept string")
    if q["type"] == "list" and not q["candidates"]:
        errors.append("list question without candidates")
    cited = set()
    for s in q["sources"]:
        cited.add(s["resume_id"])
        if not 1 <= s["page"] <= pages.get(s["resume_id"], 0):
            errors.append(f"no such page: {s['resume_id']} page {s['page']}")
    if q["candidates"] and set(q["candidates"]) != cited:
        errors.append("candidates and sources name different resumes")
    if q["candidates"] and len(q["accept"]) != len(q["candidates"]):
        errors.append("accept needs one name group per candidate")
    return errors


def main() -> int:
    config = json.loads((LABELS / "config.json").read_text(encoding="utf-8"))
    pages, kinds = read_resumes(LABELS / config["resumes"])
    ie_path = LABELS / "ie_gold.json"
    ie = json.loads(ie_path.read_text(encoding="utf-8")) if ie_path.exists() else {}
    read = lambda name: [json.loads(line) for line in (LABELS / f"{name}.jsonl").read_text(encoding="utf-8").splitlines()
                         if line.strip()]
    qa, new = read("qa_gold"), {s: read(f"qa_{s}") for s in NEW}

    errors = [f"{q.get('id')}: {e}" for q in qa for e in check_question(q, pages)]
    errors += [f"{q.get('id')}: {e}" for s in NEW for q in new[s] for e in check_question(q, pages, {s})]
    errors += [f"duplicate question id {i}" for i, n in Counter(q.get("id") for part in (qa, *new.values()) for q in part).items() if n > 1]
    errors += [f"ie_gold: unknown resume {i}" for i in ie if i not in pages]
    errors += [f"ie_gold: bad split for {i}" for i, g in ie.items() if g.get("split") not in SPLITS]
    seen = set(pages)
    for name in ("extra", "holdout"):
        extra_config = json.loads((LABELS / name / "config.json").read_text(encoding="utf-8"))
        extra = json.loads((LABELS / name / "ie_gold.json").read_text(encoding="utf-8"))
        extra_pages, _ = read_resumes(LABELS / name / extra_config["resumes"])
        if set(extra) - set(extra_pages) or set(extra_pages) & seen:
            errors.append(f"{name} set: a label without a file, or an id that is used twice")
        seen |= set(extra_pages)
        print(f"{name} resumes outside the corpus:", len(extra_pages),
              "not labelled:", sorted(set(extra_pages) - set(extra)))
    unanswerable = sum(q.get("answerable") is False for q in qa)
    for ok, text in [
        (len(pages) >= 20, f"{len(pages)} resumes, need 20"),
        (len(kinds) == 3, f"file types {dict(kinds)}, need 3"),
        (len(ie) >= 10, f"{len(ie)} labelled resumes in ie_gold.json, need 10"),
        (len(qa) >= 20, f"{len(qa)} questions, need 20"),
        (unanswerable >= 3, f"{unanswerable} unanswerable questions, need 3"),
        ((ROOT / "job_description.md").exists(), "job_description.md exists"),
    ]:
        print("ok  " if ok else "FAIL", text)
        if not ok:
            errors.append(text)
    print("questions:", dict(sorted(Counter((q.get("type"), q.get("split")) for q in qa).items(), key=str)),
          {s: len(part) for s, part in new.items()})
    for e in errors:
        print("FAIL", e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
