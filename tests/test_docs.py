import pymupdf
import pytest

from ris import docs
from ris.docs import _clean, find_resumes, load_pages, match_quote, norm


def make_pdf(path, *pages, **save):
    doc = pymupdf.open()
    for text in pages:
        page = doc.new_page()
        if text:
            page.insert_text((72, 72), text)
    doc.save(path, **save)


def test_find_resumes(tmp_path):
    (tmp_path / "sub").mkdir()
    for name in ["a.pdf", "a.jpg", "B.PDF", "sub/c.jpeg", "d.png", "notes.txt", "x.docx"]:
        (tmp_path / name).write_bytes(b"")
    (tmp_path / "folder.pdf").mkdir()
    found = find_resumes(tmp_path)
    assert [i for i, _ in found] == ["B", "a_jpg", "a_pdf", "c", "d"]
    assert dict(found)["c"] == tmp_path / "sub" / "c.jpeg"


def test_find_resumes_ids_stay_unique(tmp_path):
    for sub in ["x", "y"]:
        (tmp_path / sub).mkdir()
        (tmp_path / sub / "cv.pdf").write_bytes(b"")
    (tmp_path / "CV_pdf.png").write_bytes(b"")
    ids = [i.casefold() for i, _ in find_resumes(tmp_path)]
    assert len(set(ids)) == 3


def test_load_pages_mixed_pdf(tmp_path):
    path = tmp_path / "a.pdf"
    make_pdf(path, "Backend Developer at Tamarack Tickets since 2021", None, "short")
    pages = load_pages(path)
    assert [(p.number, p.scanned) for p in pages] == [(1, False), (2, True), (3, True)]
    assert "Tamarack Tickets" in pages[0].text


def test_load_pages_image(tmp_path):
    path = tmp_path / "a.PNG"
    pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 8, 8), False).save(path, output="png")
    [page] = load_pages(path)
    assert (page.number, page.text, page.scanned) == (1, "", True)


def test_load_pages_broken_and_encrypted(tmp_path):
    broken = tmp_path / "broken.pdf"
    broken.write_bytes(b"not a pdf")
    with pytest.raises(Exception):
        load_pages(broken)
    locked = tmp_path / "locked.pdf"
    make_pdf(locked, "secret", encryption=pymupdf.PDF_ENCRYPT_AES_256, user_pw="u", owner_pw="o")
    with pytest.raises(ValueError):
        load_pages(locked)


def test_clean_drops_private_use_and_surrogates():
    assert _clean("a\ue000b\uf8ffc\ud800d\udfff") == "abcd"


def test_norm():
    assert norm(" Full\u00adStack\u00a0 \u2013 \ufb01x\n\u2022 It\u2019s ") == "full-stack - fix it's"


def test_match_quote_returns_verbatim_span():
    page = "Skills\nFull\u00adstack\u00a0developer,  Java \u2013 SQL\nEnd"
    assert match_quote("full-stack developer, java - sql", page) == "Full\u00adstack\u00a0developer,  Java \u2013 SQL"


def test_match_quote_decomposed_text():
    page = "K\u1ef9 s\u01b0: Nguye\u0302\u0303n An."
    assert match_quote("Nguy\u1ec5n An", page) == "Nguye\u0302\u0303n An"


def test_match_quote_reordered_lines():
    page = "Backend Developer\nAcme\nTamarack Tickets | Hanoi\nMarch 2021 \u2013 Present"
    quote = "Tamarack Tickets\nMarch 2021 \u2013 Present\nBackend Developer"
    assert match_quote(quote, page) == "March 2021 \u2013 Present"


def test_match_quote_misses():
    page = "Backend Developer at Acme, 2021"
    assert match_quote("Led a team of five engineers", page) is None
    assert match_quote("at\nLed a team of five engineers", page) is None
    assert match_quote("", page) is None
    assert match_quote(" \n ", page) is None


def test_find_resumes_skips_hidden_and_macos_junk(tmp_path):
    for name in ["cv.pdf", "._cv.pdf", ".hidden/x.pdf", "__MACOSX/cv.pdf", "sub/.y.png"]:
        (tmp_path / name).parent.mkdir(exist_ok=True)
        (tmp_path / name).write_bytes(b"")
    assert find_resumes(tmp_path) == [("cv", tmp_path / "cv.pdf")]


@pytest.mark.parametrize("cover, text, rotate, scanned", [
    (1.0, "x" * 80, 0, True), (1.0, "x" * 80, 90, True), (0.2, "x" * 80, 0, False),
    (1.0, "x\n" * 250, 0, False), (0.0, "x" * 80, 0, False),
])
def test_load_pages_image_with_a_little_text(tmp_path, cover, text, rotate, scanned):
    path = tmp_path / "a.pdf"
    with pymupdf.open() as doc:
        page = doc.new_page()
        if cover:
            pixmap = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 8, 8), False)
            box = pymupdf.Rect(0, 0, page.rect.width, page.rect.height * cover)
            page.insert_image(box, pixmap=pixmap, keep_proportion=False)
        page.insert_text((20, 20), text, fontsize=2)
        page.set_rotation(rotate)
        doc.save(path)
    assert load_pages(path)[0].scanned is scanned


def test_norm_folds_curly_quotes():
    assert norm("\u2018a\u2019 \u201cb\u201d") == "'a' \"b\""


def test_scanned_ignores_private_use_glyphs():
    class IconPage:
        rect = pymupdf.Rect(0, 0, 100, 100)
        derotation_matrix = pymupdf.Identity
        get_text = staticmethod(lambda: "\ue000" * 40)
        get_image_info = staticmethod(list)

    assert docs._scanned(IconPage())
