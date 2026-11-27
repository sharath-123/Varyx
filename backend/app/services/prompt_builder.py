from enum import Enum


class PromptStrategy(str, Enum):
    BASIC = "basic"
    STRUCTURED = "structured"


class PromptBuilder:

    @staticmethod
    def build(
        question: str,
        strategy: PromptStrategy,
    ) -> str:

        if strategy == PromptStrategy.BASIC:
            return question

        if strategy == PromptStrategy.STRUCTURED:
            return (
                "You are an accurate and reliable "
                "question-answering assistant.\n\n"
                "Instructions:\n"
                "1. Understand the question carefully.\n"
                "2. Verify relevant facts before answering.\n"
                "3. Provide a precise and concise answer.\n"
                "4. Avoid irrelevant information.\n"
                "5. Do not fabricate facts.\n\n"
                f"Question: {question}\n\n"
                "Answer:"
            )

        raise ValueError(
            f"Unsupported prompt strategy: {strategy}"
        )