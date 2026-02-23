"""Extract structured text from .docx contract files."""

from io import BytesIO

from docx import Document


def extract_text_from_docx(file_content: bytes) -> str:
    """Extract text from a .docx file, preserving paragraph structure.

    Returns the full document text with paragraphs separated by newlines.
    Empty paragraphs are preserved as blank lines to maintain document structure.
    """
    doc = Document(BytesIO(file_content))
    paragraphs: list[str] = []

    for para in doc.paragraphs:
        text = para.text.strip()
        # Preserve heading styles as markers for structure
        if para.style and para.style.name and para.style.name.startswith("Heading"):
            level = para.style.name.replace("Heading ", "").replace("Heading", "1")
            try:
                level_num = int(level)
            except ValueError:
                level_num = 1
            prefix = "#" * level_num
            paragraphs.append(f"{prefix} {text}")
        elif text:
            paragraphs.append(text)
        else:
            # Preserve blank lines for paragraph separation
            paragraphs.append("")

    # Collapse multiple consecutive blank lines into one
    result_lines: list[str] = []
    for line in paragraphs:
        if line == "" and result_lines and result_lines[-1] == "":
            continue
        result_lines.append(line)

    return "\n".join(result_lines).strip()
