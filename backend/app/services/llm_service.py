import time

from functools import lru_cache

from openai import OpenAI

from app.core.config import get_settings
from app.schemas.llm import LLMResponse


class LLMService:

    def __init__(self):
        self.settings = get_settings()

        self.client = OpenAI(
            api_key=self.settings.llm_api_key,
            base_url=self.settings.llm_base_url,
            timeout=60.0,
            max_retries=0,
        )

    def generate(self, prompt: str) -> LLMResponse:

        start_time = time.perf_counter()

        response = self.client.chat.completions.create(
            model=self.settings.llm_model,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            temperature=self.settings.llm_temperature,
        )

        latency_ms = (
            time.perf_counter() - start_time
        ) * 1000

        usage = response.usage

        content = response.choices[0].message.content

        if not content:
            raise ValueError("LLM returned an empty response")

        return LLMResponse(
            content=content,
            model=response.model,
            latency_ms=round(latency_ms, 2),
            input_tokens=(
                usage.prompt_tokens if usage else None
            ),
            output_tokens=(
                usage.completion_tokens if usage else None
            ),
            total_tokens=(
                usage.total_tokens if usage else None
            ),
        )


@lru_cache
def get_llm_service() -> LLMService:
    return LLMService()