from fastapi.testclient import TestClient

from backend.app import main
from backend.app.schemas import GeneratedContent, DocumentSection


def test_docx_response_removes_temporary_file_and_sanitizes_filename(tmp_path, monkeypatch):
    generated_file = tmp_path / "generated.docx"
    generated_file.write_bytes(b"test-docx")

    async def fake_generate(*args, **kwargs):
        return GeneratedContent(
            title="Safe title",
            sections=[DocumentSection(heading="Section", paragraphs=["Text"])],
        )

    monkeypatch.setattr(main, "generate_document_content", fake_generate)
    monkeypatch.setattr(main, "create_docx", lambda content: generated_file)

    response = TestClient(main.app).post(
        "/api/documents/docx",
        json={"title": "../unsafe:name", "prompt": "Create a short document for testing."},
    )

    assert response.status_code == 200
    assert response.content == b"test-docx"
    assert "unsafe_name.docx" in response.headers["content-disposition"]
    assert not generated_file.exists()
