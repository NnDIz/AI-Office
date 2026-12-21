from docx import Document

from backend.app.schemas import GeneratedContent, DocumentSection
from backend.app.services.docx_service import create_docx


def test_create_docx_writes_title_and_body(tmp_path, monkeypatch):
    from backend.app.services import docx_service
    monkeypatch.setattr(docx_service.settings, "output_dir", tmp_path)
    content = GeneratedContent(
        title="Тестовый документ",
        subtitle="Проверка генератора",
        sections=[DocumentSection(heading="Введение", paragraphs=["Первый абзац документа."], bullets=["Первый пункт"])],
    )
    path = create_docx(content)
    assert path.exists()
    assert path.suffix == ".docx"
    parsed = Document(path)
    all_text = "\n".join(p.text for p in parsed.paragraphs)
    assert "Тестовый документ" in all_text
    assert "Первый абзац документа." in all_text
    assert "Первый пункт" in all_text
