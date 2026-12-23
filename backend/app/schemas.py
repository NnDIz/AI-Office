from pydantic import BaseModel, Field, field_validator


class DocumentRequest(BaseModel):
    title: str = Field(min_length=1, max_length=160)
    prompt: str = Field(min_length=10, max_length=12_000)
    language: str = Field(default="Русский", max_length=40)
    style: str = Field(default="Деловой", max_length=80)

    @field_validator("title", "prompt")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Поле не должно быть пустым")
        return value


class DocumentSection(BaseModel):
    heading: str = Field(default="", max_length=200)
    paragraphs: list[str] = Field(default_factory=list, max_length=30)
    bullets: list[str] = Field(default_factory=list, max_length=30)

    @field_validator("paragraphs", "bullets")
    @classmethod
    def limit_generated_text(cls, values: list[str]) -> list[str]:
        if any(len(value) > 8_000 for value in values):
            raise ValueError("Generated text items must not exceed 8000 characters")
        return values


class GeneratedContent(BaseModel):
    title: str = Field(min_length=1, max_length=160)
    subtitle: str = Field(default="", max_length=240)
    sections: list[DocumentSection] = Field(min_length=1, max_length=30)


class HealthResponse(BaseModel):
    status: str
    app: str
    ollama_available: bool
    model: str
