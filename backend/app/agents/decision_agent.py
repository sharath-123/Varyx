import json

from langchain_openai import ChatOpenAI
from pydantic import SecretStr

from app.core.config import get_settings
from app.schemas.agent import (
    ExperimentPlan,
    ExperimentDecision,
)


class DecisionAgent:

    def __init__(self):

        settings = get_settings()

        self.llm = ChatOpenAI(
            api_key=SecretStr(settings.llm_api_key),
            base_url=settings.llm_base_url,
            model=settings.llm_model,
            temperature=0,
            timeout=60,
            max_retries=1,
        )

    def analyze(
        self,
        experiment_data: dict,
        plan: ExperimentPlan | None = None,
    ) -> ExperimentDecision:

        schema = ExperimentDecision.model_json_schema()

        system_prompt = f"""
You are Varyx, an expert AI experiment analysis agent.

Your responsibility is to analyze experiment results
and recommend safe, evidence-based decisions.

Available recommendations:

1. rollout_treatment
2. retain_control
3. continue_experiment

Analysis requirements:

- Compare control and treatment token consumption.
- Compare answer correctness.
- Compare response latency.
- Identify execution errors and latency outliers.
- Examine differences in LLM model distribution.
- Consider sample size limitations.
- Evaluate success criteria when a plan is provided.
- Do not confuse completed-response accuracy with
  overall execution success.
- Do not silently discard outliers.
- Do not invent missing metrics.
- Do not claim statistical significance without evidence.
- If no approved plan is provided, treat the analysis
  as exploratory.
- Prefer continued experimentation when evidence
  is insufficient.
- Confidence is qualitative, not statistical.
- Never execute a rollout.
- Every recommendation requires human approval.

Return only valid JSON matching this schema:

{schema}
"""

        payload = {
            "experiment_plan": (
                plan.model_dump(mode="json")
                if plan else None
            ),
            "experiment_data": experiment_data,
        }

        response = self.llm.invoke([
            ("system", system_prompt),
            ("human", json.dumps(payload)),
        ])

        if not isinstance(response.content, str):
            raise ValueError(
                "Unexpected decision response format."
            )

        content = response.content.strip()

        if content.startswith("```"):
            lines = content.splitlines()
            content = "\n".join(lines[1:-1]).strip()

        decision = ExperimentDecision.model_validate_json(
            content
        )

        return decision