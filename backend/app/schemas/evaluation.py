from pydantic import BaseModel, Field

from app.schemas.llm import LLMResponse
from app.services.prompt_builder import PromptStrategy


class EvaluationQuestion(BaseModel):
    id: str
    question: str
    expected_answers: list[str] = Field(min_length=1)
    category: str


class EvaluationResult(BaseModel):
    identity: str
    question_id: str
    question: str
    variant: PromptStrategy
    expected_answers: list[str]
    passed: bool
    score: float = Field(ge=0, le=1)
    evaluation_method: str = "keyword_match"
    response: LLMResponse