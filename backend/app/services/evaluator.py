import re
import unicodedata


class AnswerEvaluator:

    @staticmethod
    def normalize(text: str) -> str:

        # Unicode normalization
        text = unicodedata.normalize("NFKC", text)

        # Case-insensitive comparison
        text = text.casefold()

        # Remove Markdown formatting
        text = re.sub(r"[*_`]", "", text)

        # Remove LaTeX math delimiters
        text = text.replace("$", "")
        text = text.replace(r"\(", "")
        text = text.replace(r"\)", "")
        text = text.replace(r"\[", "")
        text = text.replace(r"\]", "")

        # Normalize common LaTeX commands
        text = re.sub(
            r"\\(log|ln|sqrt|times|cdot)\b",
            r"\1",
            text,
        )

        # Remove LaTeX sizing commands
        text = re.sub(
            r"\\(?:left|right)\b",
            "",
            text,
        )

        # Normalize logarithm notation
        text = re.sub(
            r"\blog\s*\(\s*n\s*\)",
            "log n",
            text,
        )

        text = re.sub(
            r"\blogn\b",
            "log n",
            text,
        )

        # Normalize whitespace
        text = re.sub(r"\s+", " ", text)

        return text.strip()

    def evaluate(
        self,
        answer: str,
        expected_answers: list[str],
    ) -> tuple[bool, float]:

        normalized_answer = self.normalize(answer)

        for expected in expected_answers:

            normalized_expected = self.normalize(
                expected
            )

            if not normalized_expected:
                continue

            pattern = (
                r"(?<!\w)"
                + re.escape(normalized_expected)
                + r"(?!\w)"
            )

            if re.search(pattern, normalized_answer):
                return True, 1.0

        return False, 0.0