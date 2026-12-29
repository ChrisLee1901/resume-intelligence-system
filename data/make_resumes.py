"""Render the synthetic personas to PDF, check the text layer, then degrade some of them.

Own Typst designs (templates/resume.typ) plus RenderCV's built-in themes. No Typst Universe
downloads: templates/stub supplies the one icon function RenderCV imports.
Run: uv run --group data python data/make_resumes.py
"""

import json
import re
import shutil
import sys
import tempfile
import unicodedata
from pathlib import Path

import pymupdf
import typst
from rendercv.renderer.typst import generate_typst
from rendercv.schema.rendercv_model_builder import build_rendercv_dictionary_and_model

from degrade import degrade

DATA = Path(__file__).parent
OUT = DATA / "resumes"
SHOOT = DATA / "to_photograph"
SIZE_LIMIT = 25 * 1024 * 1024

# id: (design, output kind). "rc:<theme>" is a RenderCV built-in theme.
PLAN = {
    "p01": ("rc:engineeringclassic", "text"), "p02": ("single", "scan"), "p03": ("rc:classic", "text"),
    "p04": ("sidebar_left", "text"), "p05": ("dense", "text"), "p06": ("timeline", "png"),
    "p07": ("twocol", "photo"), "p08": ("creative", "photo"), "p09": ("table", "scan"),
    "p10": ("sidebar_right", "jpg"), "p11": ("cards", "text"), "p12": ("rc:sb2nov", "text"),
    "p13": ("rc:moderncv", "text"), "p14": ("labels", "scan"), "p15": ("band", "scan"),
    "p16": ("mono", "jpg"), "p17": ("banner", "photo"), "p18": ("timeline", "scan"),
    "p19": ("table", "scan"), "p20": ("band", "text"), "p21": ("rc:harvard", "text"),
    "p22": ("labels", "text"), "p23": ("creative", "text"), "p24": ("rc:ink", "text"),
    "p25": ("cards", "text"),
}
TO_PHOTOGRAPH = ["p07", "p08", "p14", "p17"]  # p07 two columns, p14 two pages

EN = "January February March April May June July August September October November December".split()


def fmt_date(value, style, lang):
    if not value:
        return ""
    if value == "present":
        return "Hiện tại" if lang == "vi" else "Present"
    if len(value) == 4:
        return value
    year, month = value.split("-")
    name = EN[int(month) - 1]
    return {
        "MMM YYYY": f"{name[:3]} {year}", "MMMM YYYY": f"{name} {year}", "MMM 'YY": f"{name[:3]} '{year[2:]}",
        "MM/YYYY": f"{month}/{year}", "YYYY-MM": value, "YYYY.MM": f"{year}.{month}", "YYYY": year,
    }[style]


def prepare(persona):
    """Printable copy of a persona: dates formatted, `render` and `design` dropped."""
    lang, style = persona["render"]["language"], persona["render"]["date_style"]
    d = {k: v for k, v in persona.items() if k not in ("id", "render", "design")}
    d["lang"] = lang
    for key in ("experience", "education", "projects"):
        d[key] = [dict(e) for e in d[key]]
        for e in d[key]:
            ends = [fmt_date(e.pop("start"), style, lang), fmt_date(e.pop("end"), style, lang)]
            e["dates"] = " – ".join(x for x in ends if x)
    d["certifications"] = [{**c, "date": fmt_date(c["date"], style, lang)} for c in d["certifications"]]
    return d


def rendercv_dict(d, theme):
    vi = d["lang"] == "vi"
    title = lambda en, v: v if vi else en
    contacts = [
        {"fontawesome_icon": icon, "placeholder": d[key], "url": None}
        for key, icon in [("email", "envelope"), ("phone", "phone"), ("location", "location-dot"), ("website", "link")]
        if d[key]
    ]
    job = lambda e: {"company": e["company"], "position": e["title"], "location": e["location"], "date": e["dates"], "highlights": e["highlights"]}
    school = lambda e: {
        "institution": e["institution"], "area": e["field"] or e["degree"], "degree": e["degree"] if e["field"] else None,
        "location": e["location"], "date": e["dates"], "highlights": ([e["grade"]] if e["grade"] else []) + e["highlights"],
    }
    project = lambda e: {"name": e["name"], "date": e["dates"], "summary": ", ".join(e["technologies"]), "highlights": e["highlights"]}
    sections = {
        title("Summary", "Giới thiệu"): [d["summary"]],
        title("Experience", "Kinh nghiệm làm việc"): [job(e) for e in d["experience"]],
        title("Education", "Học vấn"): [school(e) for e in d["education"]],
        title("Projects", "Dự án"): [project(e) for e in d["projects"]],
        title("Skills", "Kỹ năng"): [{"label": g["group"], "details": ", ".join(g["items"])} for g in d["skills"]],
        title("Certifications", "Chứng chỉ"): [{"bullet": f"{c['name']}, {c['issuer']}, {c['date']}"} for c in d["certifications"]],
        title("Languages", "Ngoại ngữ"): [{"label": x["name"], "details": x["level"]} for x in d["languages"]],
        **{s["title"]: [{"bullet": i} for i in s["items"]] for s in d["extra_sections"]},
    }
    font = {"classic": "Arial", "engineeringclassic": "Calibri", "sb2nov": "New Computer Modern",
            "moderncv": "Segoe UI", "harvard": "Times New Roman", "ink": "Libertinus Serif"}[theme]
    parts = ("body", "name", "headline", "connections", "section_titles")
    return {
        "cv": {"name": d["name"], "headline": d["headline"], "custom_connections": contacts,
               "sections": {k: v for k, v in sections.items() if v}},
        "design": {"theme": theme, "page": {"size": "a4", "show_footer": False, "show_top_note": False},
                   "typography": {"font_family": {p: font for p in parts}}},
    }


def render(pid, d, design, pdf):
    if not design.startswith("rc:"):
        typst.compile(DATA / "templates/resume.typ", output=pdf, root=str(DATA),
                      sys_inputs={"data": json.dumps(d, ensure_ascii=False), "design": design})
        return
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        source = tmp / "cv.yaml"
        source.write_text(json.dumps(rendercv_dict(d, design[3:]), ensure_ascii=False), encoding="utf-8")
        _, model = build_rendercv_dictionary_and_model(
            source.read_text(encoding="utf-8"), input_file_path=source, output_folder=tmp / "out")
        typ = generate_typst(model)
        shutil.copytree(DATA / "templates/stub", tmp / "packages")
        bundled = Path(sys.modules["rendercv"].__file__).parent / "renderer/rendercv_typst"
        package = tmp / "packages/preview/rendercv/0.3.0"
        package.mkdir(parents=True)
        for f in ("typst.toml", "lib.typ"):
            shutil.copy(bundled / f, package / f)
        typst.compile(typ, output=pdf, root=str(typ.parent), package_path=str(tmp / "packages"))


def squash(text):
    text = unicodedata.normalize("NFC", text).translate(str.maketrans("‘’“”", "''\"\""))  # Typst smart quotes
    return re.sub(r"\s+", "", text).casefold()


def facts(value):
    if isinstance(value, dict):
        for k, v in value.items():
            if k != "lang":
                yield from facts(v)
    elif isinstance(value, list):
        for v in value:
            yield from facts(v)
    elif value:
        # "a – b" date ranges may be split over lines or columns
        yield from str(value).split(" – ")


def missing(pdf, d):
    with pymupdf.open(pdf) as doc:
        text = squash("".join(page.get_text() for page in doc))
    return [f for f in facts(d) if squash(f) not in text]


def main():
    for folder in (OUT, SHOOT):
        shutil.rmtree(folder, ignore_errors=True)
        folder.mkdir()
    failed = 0
    with tempfile.TemporaryDirectory() as tmp:
        for number, (pid, (design, kind)) in enumerate(PLAN.items(), 1):
            d = prepare(json.loads((DATA / f"personas/{pid}.json").read_text(encoding="utf-8")))
            pdf = Path(tmp) / f"{pid}.pdf"
            render(pid, d, design, str(pdf))
            lost = missing(pdf, d)
            failed += bool(lost)
            with pymupdf.open(pdf) as doc:
                print(pid, design, kind, f"{doc.page_count}p", f"missing={lost}" if lost else "ok")
            if pid in TO_PHOTOGRAPH:
                shutil.copy(pdf, SHOOT / f"{pid}.pdf")
            if "--keep" in sys.argv:
                shutil.copy(pdf, Path(sys.argv[sys.argv.index("--keep") + 1]) / f"{pid}.pdf")
            if kind == "text":
                shutil.copy(pdf, OUT / f"{pid}.pdf")
            else:
                degrade(pdf, OUT / pid, kind, seed=1000 + number)
    size = sum(f.stat().st_size for folder in (OUT, SHOOT) for f in folder.iterdir())
    print(f"{len(list(OUT.iterdir()))} resumes, {size / 1024 / 1024:.1f} MB")
    assert not failed, f"{failed} resumes lost facts"
    assert size < SIZE_LIMIT


if __name__ == "__main__":
    main()
