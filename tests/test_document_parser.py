"""Tests for document parser service."""

from io import BytesIO
from pathlib import Path

from docx import Document

from api.services.document_parser import extract_text_from_docx


def _make_docx(paragraphs: list[tuple[str, str | None]]) -> bytes:
    """Create a .docx in memory. Each item is (text, style_name_or_None)."""
    doc = Document()
    for text, style in paragraphs:
        if style and style.startswith("Heading"):
            doc.add_heading(text, level=int(style.replace("Heading ", "").replace("Heading", "1")))
        else:
            doc.add_paragraph(text)
    buf = BytesIO()
    doc.save(buf)
    return buf.getvalue()


class TestExtractText:
    def test_basic_paragraphs(self):
        content = _make_docx([
            ("First paragraph.", None),
            ("Second paragraph.", None),
        ])
        text = extract_text_from_docx(content)
        assert "First paragraph." in text
        assert "Second paragraph." in text

    def test_headings_marked(self):
        content = _make_docx([
            ("Main Title", "Heading 1"),
            ("Some body text.", None),
            ("Subsection", "Heading 2"),
            ("More body text.", None),
        ])
        text = extract_text_from_docx(content)
        assert "# Main Title" in text
        assert "## Subsection" in text

    def test_empty_document(self):
        doc = Document()
        buf = BytesIO()
        doc.save(buf)
        text = extract_text_from_docx(buf.getvalue())
        assert text == ""

    def test_consecutive_blanks_collapsed(self):
        content = _make_docx([
            ("Line one.", None),
            ("", None),
            ("", None),
            ("", None),
            ("Line two.", None),
        ])
        text = extract_text_from_docx(content)
        # Should not have more than one blank line between content
        assert "\n\n\n" not in text

    def test_sample_saas_contract(self):
        """Verify the generated sample SaaS contract can be parsed."""
        path = Path(__file__).resolve().parent.parent / "data" / "sample" / "sample_saas_contract.docx"
        if not path.exists():
            return  # skip if not generated yet
        text = extract_text_from_docx(path.read_bytes())
        assert "Software-as-a-Service Agreement" in text
        assert "Indemnification" in text
        assert len(text) > 500

    def test_sample_vendor_contract(self):
        """Verify the generated sample vendor contract can be parsed."""
        path = Path(__file__).resolve().parent.parent / "data" / "sample" / "sample_vendor_contract.docx"
        if not path.exists():
            return
        text = extract_text_from_docx(path.read_bytes())
        assert "Master Services Agreement" in text
        assert "Indemnification" in text
        assert len(text) > 500
