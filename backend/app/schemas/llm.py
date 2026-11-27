from pydantic import BaseModel, Field


class LLMResponse(BaseModel):
    content: str
    model: str
    provider: str = "freellmapi"

    latency_ms: float = Field(ge=0)

    input_tokens: int | None = None
    output_tokens: int | None = None
    total_tokens: int | None = None