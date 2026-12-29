import json
from pathlib import Path

from jsonschema import Draft202012Validator

SCHEMA = json.loads((Path(__file__).parents[1] / "resume.schema.json").read_text(encoding="utf-8"))
Draft202012Validator.check_schema(SCHEMA)
valid = Draft202012Validator(SCHEMA).is_valid


def empty():
    return {"name": None, "email": None, "phone": None, "education": [], "experience": [],
            "skills": [], "projects": [], "certifications": []}


def test_empty_resume_is_valid():
    assert valid(empty())


def test_missing_skills_is_invalid():
    cv = empty()
    del cv["skills"]
    assert not valid(cv)


def test_dates_and_evidence():
    def cv(date, **extra):
        item = {"name": "AWS", "issuer": None, "date": date, "page": 1, "quote": "AWS", **extra}
        return empty() | {"certifications": [item]}

    for date in ("present", "2024", "2024-03", None):
        assert valid(cv(date)), date
    for date in ("03/2024", "2024-13", "Present", "2024-03-01"):
        assert not valid(cv(date)), date
    assert not valid(cv(None, page=0))
    assert not valid(cv(None, quote=None))
