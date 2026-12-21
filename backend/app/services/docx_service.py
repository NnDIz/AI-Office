from datetime import datetime
from pathlib import Path
from uuid import uuid4

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt

from backend.app.config import settings
from backend.app.schemas import GeneratedContent


def create_docx(content: GeneratedContent) -> Path:
    output_dir = settings.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    document = Document()
    section = document.sections[0]
    section.top_margin = Inches(0.75)
    section.bottom_margin = Inches(0.75)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)

    normal = document.styles["Normal"]
    normal.font.name = "Arial"
    normal.font.size = Pt(11)

    title = document.add_heading(content.title, level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if content.subtitle:
        subtitle = document.add_paragraph(content.subtitle)
        subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER

    document.add_paragraph(f"Создано: {datetime.now().astimezone():%d.%m.%Y}")
    for item in content.sections:
        if item.heading:
            document.add_heading(item.heading, level=1)
        for paragraph in item.paragraphs:
            document.add_paragraph(paragraph)
        for bullet in item.bullets:
            document.add_paragraph(bullet, style="List Bullet")

    document.core_properties.title = content.title
    document.core_properties.subject = "Документ создан локальным AI Office"
    path = output_dir / f"document-{uuid4().hex[:12]}.docx"
    document.save(path)
    return path
