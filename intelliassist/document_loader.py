"""Text extraction for uploaded documents (PDF, DOCX, TXT).

Each file becomes a list of sections ``(label, text)``. A label such as
``[Document: report.pdf | Page 3]`` is repeated on every chunk cut from that
section, so the model can always cite the right document and page.
"""
import re

import docx
from pypdf import PdfReader

SUPPORTED_EXTENSIONS = (".pdf", ".docx", ".txt")


class DocumentError(ValueError):
    """A file that cannot be read (password-protected, corrupted...)."""


def _decode_text(data: bytes) -> str:
    """Decode a text file, tolerating BOMs, UTF-16 and Windows-1252."""
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16", errors="replace")
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("cp1252", errors="replace")


def _clean_cell(value) -> str:
    return " ".join(str(value or "").split())


def _looks_like_header(row) -> bool:
    """A header row has text cells and no purely numeric serial/ID cells."""
    cells = [c for c in row if c]
    return bool(cells) and not any(re.fullmatch(r"[\d.,%/ -]+", c) for c in cells)


def _unique_header(cells):
    """Name blank columns and make duplicate names unique, so rows can be dicts."""
    header, seen = [], {}
    for i, cell in enumerate(cells):
        name = cell or f"Column {i + 1}"
        seen[name] = seen.get(name, 0) + 1
        header.append(name if seen[name] == 1 else f"{name} ({seen[name]})")
    return header


class _TableCollector:
    """Gathers table rows per header (a table continuing over pages is merged)."""

    def __init__(self, name):
        self.name, self.tables = name, {}

    def add(self, header, row, page=None):
        table = self.tables.setdefault(tuple(header), {"columns": list(header), "rows": [], "pages": set()})
        table["rows"].append(dict(zip(header, row)))
        if page:
            table["pages"].add(page)

    def result(self, min_rows=3):
        out = []
        for t in self.tables.values():
            if len(t["rows"]) < min_rows:
                continue
            pages = sorted(t["pages"])
            where = f", pages {pages[0]}-{pages[-1]}" if len(pages) > 1 else (f", page {pages[0]}" if pages else "")
            out.append({"columns": t["columns"], "rows": t["rows"], "source": f"{self.name}{where}"})
        return out


def _table_lines(table, header, collector=None, page=None):
    """Render each row as 'Column: value | Column: value' so every line is self-describing.

    Returns (lines, header) so a header from page 1 can label continuation tables.
    """
    rows = [[_clean_cell(c) for c in row] for row in table if any(row)]
    if not rows:
        return [], header
    if _looks_like_header(rows[0]):
        header, rows = _unique_header(rows[0]), rows[1:]
    lines = []
    for row in rows:
        if header and len(header) == len(row):
            pairs = [f"{h}: {v}" for h, v in zip(header, row) if v]
            lines.append(" | ".join(pairs))
            if collector is not None:
                collector.add(header, row, page)
        else:
            lines.append(" | ".join(v for v in row if v))
    return lines, header


def _pdf_page_text_with_tables(plumber_page, header, collector, page_no):
    """Text outside tables, followed by table rows rendered line by line."""
    tables = plumber_page.find_tables()
    if not tables:
        return plumber_page.extract_text() or "", header

    boxes = [t.bbox for t in tables]

    def outside_tables(obj):
        x0, top, x1, bottom = obj.get("x0", 0), obj.get("top", 0), obj.get("x1", 0), obj.get("bottom", 0)
        return not any(b[0] <= x0 and x1 <= b[2] and b[1] <= top and bottom <= b[3] for b in boxes)

    parts = [plumber_page.filter(outside_tables).extract_text() or ""]
    for table in tables:
        lines, header = _table_lines(table.extract(), header, collector, page_no)
        parts.append("\n".join(lines))
    return "\n".join(p for p in parts if p.strip()), header


def _pdf_document(file, name):
    reader = PdfReader(file)
    if reader.is_encrypted:
        try:
            if not reader.decrypt(""):
                raise DocumentError(f"'{name}' is password-protected.")
        except DocumentError:
            raise
        except Exception as exc:
            raise DocumentError(f"'{name}' is password-protected.") from exc

    # Table-aware extraction first (keeps table rows intact); plain pypdf text as fallback
    page_texts = [""] * len(reader.pages)
    collector = _TableCollector(name)
    try:
        import pdfplumber

        file.seek(0)
        header = None
        with pdfplumber.open(file) as pdf:
            for i, page in enumerate(pdf.pages):
                page_texts[i], header = _pdf_page_text_with_tables(page, header, collector, i + 1)
    except Exception:
        collector = _TableCollector(name)  # partial results are not trusted; fall back to pypdf

    sections = []
    for i, page in enumerate(reader.pages):
        text = page_texts[i]
        if not text.strip():
            try:
                text = page.extract_text() or ""
            except Exception:
                text = ""
        if text.strip():
            sections.append((f"[Document: {name} | Page {i + 1}]", text))
    return sections, collector.result()


def _docx_document(file, name):
    """Paragraphs AND tables, in document order (tables were previously skipped)."""
    from docx.table import Table
    from docx.text.paragraph import Paragraph

    document = docx.Document(file)
    collector = _TableCollector(name)
    lines = []
    for child in document.element.body.iterchildren():
        tag = child.tag.rsplit("}", 1)[-1]
        if tag == "p":
            text = Paragraph(child, document).text
            if text.strip():
                lines.append(text)
        elif tag == "tbl":
            raw = [[cell.text for cell in row.cells] for row in Table(child, document).rows]
            table_lines, _ = _table_lines(raw, None, collector)
            lines.extend(table_lines)
    text = "\n".join(lines)
    return ([(f"[Document: {name}]", text)] if text.strip() else []), collector.result()


def extract_document(file):
    """Returns (sections, tables) for one uploaded file."""
    name = file.name
    ext = name.lower().rsplit(".", 1)[-1] if "." in name else ""
    if ext == "pdf":
        return _pdf_document(file, name)
    if ext == "docx":
        return _docx_document(file, name)
    if ext == "txt":
        text = _decode_text(file.read())
        return ([(f"[Document: {name}]", text)] if text.strip() else []), []
    return [], []


def extract_sections(file) -> list[tuple[str, str]]:
    return extract_document(file)[0]


def extract_text_from_file(file) -> str:
    return "".join(f"\n{label}\n{text}" for label, text in extract_sections(file))
