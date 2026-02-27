import docx
from docx.document import Document as DocxDocument
from docx.table import Table
from docx.text.paragraph import Paragraph
from docx.oxml.ns import qn


def _iter_block_items(doc: DocxDocument):
    """Yield each Paragraph or Table in document-body order.

    python-docx exposes doc.paragraphs and doc.tables separately, but the
    underlying XML keeps them interleaved inside <w:body>.  Walking the XML
    children directly preserves the original ordering.
    """
    body = doc.element.body
    for child in body.iterchildren():
        if child.tag == qn("w:p"):
            yield Paragraph(child, body)
        elif child.tag == qn("w:tbl"):
            yield Table(child, body)


def _table_to_text(table: Table) -> str:
    """Convert a docx Table to readable plain text, row by row."""
    rows_text = []
    for row in table.rows:
        cells = [cell.text.strip() for cell in row.cells]
        # Collapse duplicate cell values (merged cells repeat the same text)
        seen, unique = set(), []
        for c in cells:
            if c and c not in seen:
                seen.add(c)
                unique.append(c)
        if unique:
            rows_text.append(" | ".join(unique))
    return "\n".join(rows_text)


def extract_text_from_docx(file_path: str) -> str:
    """
    Reads a Microsoft Word (.docx) file and returns its full text content,
    including both paragraphs AND tables, in document order.

    Args:
        file_path (str): The path to the .docx file.

    Returns:
        str: The extracted text content.
    """
    try:
        doc = docx.Document(file_path)
        parts: list[str] = []

        for block in _iter_block_items(doc):
            if isinstance(block, Paragraph):
                text = block.text.strip()
                if text:
                    parts.append(text)
            elif isinstance(block, Table):
                table_text = _table_to_text(block)
                if table_text:
                    parts.append(table_text)

        return "\n".join(parts)
    except Exception as e:
        raise Exception(f"Error reading docx file '{file_path}': {e}")
