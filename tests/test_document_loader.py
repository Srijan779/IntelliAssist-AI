import io

import docx

from intelliassist.document_loader import extract_sections, extract_text_from_file


class FakeUpload(io.BytesIO):
    def __init__(self, name, data):
        super().__init__(data)
        self.name = name


def test_txt_extraction_tags_document_name():
    out = extract_text_from_file(FakeUpload("a.txt", b"hello"))
    assert out == "\n[Document: a.txt]\nhello"


def test_unknown_extension_returns_empty():
    assert extract_text_from_file(FakeUpload("a.md", b"x")) == ""


def test_uppercase_extension_is_read():
    assert "hello" in extract_text_from_file(FakeUpload("NOTES.TXT", b"hello"))


def test_txt_encodings():
    assert "café" in extract_text_from_file(FakeUpload("a.txt", "café".encode("cp1252")))
    assert "café" in extract_text_from_file(FakeUpload("a.txt", "café".encode("utf-16")))


def test_docx_tables_are_extracted():
    document = docx.Document()
    document.add_paragraph("Shortage list")
    table = document.add_table(rows=2, cols=2)
    table.cell(0, 0).text, table.cell(0, 1).text = "Name", "Entry No"
    table.cell(1, 0).text, table.cell(1, 1).text = "Abrar Arshid", "23BME003"
    buf = io.BytesIO()
    document.save(buf)
    sections = extract_sections(FakeUpload("list.docx", buf.getvalue()))
    assert "Name: Abrar Arshid | Entry No: 23BME003" in sections[0][1]


def test_empty_txt_gives_no_sections():
    assert extract_sections(FakeUpload("blank.txt", b"   ")) == []
