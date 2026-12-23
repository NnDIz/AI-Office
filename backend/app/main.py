from pathlib import Path
import re

from starlette.background import BackgroundTask

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from backend.app.config import settings
from backend.app.schemas import DocumentRequest, HealthResponse
from backend.app.services.docx_service import create_docx
from backend.app.services.ollama_service import (
    ModelOutputError,
    ModelUnavailableError,
    generate_document_content,
)

def safe_download_filename(title: str) -> str:
    cleaned = re.sub(r'[\\x00-\\x1f\\x7f/\\\\:*?"<>|]+', "_", str(title))
    cleaned = re.sub(r"\\s+", " ", cleaned).strip(" .")
    return f"{(cleaned[:80] or 'document')}.docx"


app = FastAPI(title="AI Office API", version="0.1.0", description="Локальная генерация офисных документов")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


async def check_ollama() -> bool:
    try:
        async with httpx.AsyncClient(timeout=2.5) as client:
            response = await client.get(f"{settings.ollama_base_url.rstrip('/')}/api/tags")
            response.raise_for_status()
            return True
    except httpx.HTTPError:
        return False


@app.get("/api/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(
        status="ok", app="AI Office", ollama_available=await check_ollama(), model=settings.ollama_model
    )


@app.post("/api/documents/docx")
async def generate_docx(request: DocumentRequest):
    if len(request.prompt) > settings.max_prompt_chars:
        raise HTTPException(status_code=413, detail="Запрос слишком длинный.")
    try:
        content = await generate_document_content(request.title, request.prompt, request.language, request.style)
        path: Path = create_docx(content)
    except ModelUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ModelOutputError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except OSError as exc:
        raise HTTPException(status_code=500, detail="Не удалось сохранить DOCX на диск.") from exc
    return FileResponse(
        path,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename=safe_download_filename(request.title),
        background=BackgroundTask(path.unlink, missing_ok=True),
    )
