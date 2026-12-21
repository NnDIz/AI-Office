import json
import httpx

from backend.app.config import settings
from backend.app.schemas import GeneratedContent


class ModelUnavailableError(RuntimeError):
    pass


class ModelOutputError(RuntimeError):
    pass


async def generate_document_content(title: str, prompt: str, language: str, style: str) -> GeneratedContent:
    system_prompt = (
        "Ты — модуль подготовки офисных документов. Ты работаешь только с содержимым документов. "
        "Верни только корректный JSON без Markdown и пояснений. "
        "Структура: {title:string, subtitle:string, sections:[{heading:string, paragraphs:string[], bullets:string[]}]}. "
        "Не выдумывай факты, даты, источники или статистику. Если данных недостаточно, формулируй осторожно. "
        "Документ должен быть логичным, содержательным и не повторять одну мысль."
    )
    user_prompt = (
        f"Язык: {language}\nСтиль: {style}\nНазвание: {title}\n"
        f"Задание пользователя:\n{prompt}\n\n"
        "Подготовь готовую структуру документа. Для доклада используй введение, основные тематические разделы "
        "и заключение, если это уместно. Не добавляй фиктивные источники."
    )
    url = f"{settings.ollama_base_url.rstrip('/')}/api/generate"
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(180.0, connect=5.0)) as client:
            response = await client.post(url, json={
                "model": settings.ollama_model,
                "system": system_prompt,
                "prompt": user_prompt,
                "format": "json",
                "stream": False,
                "options": {"temperature": 0.35},
            })
            response.raise_for_status()
    except httpx.HTTPError as exc:
        raise ModelUnavailableError(
            "Не удалось связаться с Ollama. Проверьте, что Ollama запущена и модель установлена."
        ) from exc

    try:
        raw = response.json().get("response", "")
        data = json.loads(raw)
        return GeneratedContent.model_validate(data)
    except (ValueError, TypeError, KeyError) as exc:
        raise ModelOutputError(
            "Модель вернула документ в неподдерживаемом формате. Попробуйте повторить запрос."
        ) from exc
