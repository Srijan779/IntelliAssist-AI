import io

from intelliassist.document_loader import extract_text_from_file


class FakeUpload(io.BytesIO):
    def __init__(self, name, data):
        super().__init__(data)
        self.name = name


def test_txt_extraction_tags_document_name():
    out = extract_text_from_file(FakeUpload("a.txt", b"hello"))
    assert out == "\n[Document: a.txt]\nhello"


def test_unknown_extension_returns_empty():
    assert extract_text_from_file(FakeUpload("a.md", b"x")) == ""
