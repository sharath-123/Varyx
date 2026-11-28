from langchain_openai import ChatOpenAI
from pydantic import SecretStr

from app.core.config import get_settings
from app.schemas.agent import ExperimentPlan


class ExperimentPlanner:

    def __init__(self):

        settings = get_settings()

        self.feature_name = settings.experiment_feature_name

        self.llm = ChatOpenAI(
            api_key=SecretStr(settings.llm_api_key),
            base_url=settings.llm_base_url,
            model=settings.llm_model,
            temperature=0,
            timeout=60,
            max_retries=1,
        )

    def generate_plan(
        self,
        objective: str,
    ) -> ExperimentPlan:

        schema = ExperimentPlan.model_json_schema()

        system_prompt = f"""
You are Varyx, an expert AI experimentation planner.

Your responsibility is to convert user objectives
into safe, measurable A/B experiment plans.

Available feature flag:
- {self.feature_name}

Supported prompt strategies:
- basic: Direct question without additional instructions.
- structured: Instruction-driven, concise and accurate answers.

Available metrics:
1. llm_token_usage
   Aggregation: mean
   Direction: decrease

2. llm_latency
   Aggregation: mean
   Direction: decrease

3. answer_passed
   Aggregation: occurrence
   Direction: increase

Rules:
- Use only supported prompt strategies.
- Control value must be basic.
- Treatment value must be structured.
- Use the configured feature flag.
- Control and treatment weights must total 100.
- Prefer a 50/50 traffic allocation.
- Participation must be 100 percent.
- Select one primary metric based on the objective.
- Include remaining metrics as secondary metrics.
- Recommend measurable success criteria.
- Recommend a practical evaluation sample size.
- Do not claim statistical significance.
- Never launch experiments or modify feature flags.
- All plans require human approval.

Return only a valid JSON object.
Do not include Markdown or explanations outside JSON.

Required JSON schema:
{schema}
"""

        response = self.llm.invoke([
            ("system", system_prompt),
            ("human", objective),
        ])

        if not isinstance(response.content, str):
            raise ValueError(
                "Unexpected planner response format."
            )

        content = response.content.strip()

        # Handle Markdown JSON fences if returned by the LLM
        if content.startswith("```"):
            lines = content.splitlines()
            content = "\n".join(lines[1:-1]).strip()

        plan = ExperimentPlan.model_validate_json(content)

        self.validate_plan(plan)

        return plan

    def validate_plan(
        self,
        plan: ExperimentPlan,
    ) -> None:

        if plan.feature_name != self.feature_name:
            raise ValueError("Unsupported feature flag.")

        if plan.control.value != "basic":
            raise ValueError("Invalid control strategy.")

        if plan.treatment.value != "structured":
            raise ValueError("Invalid treatment strategy.")

        if plan.control.weight + plan.treatment.weight != 100:
            raise ValueError("Variant weights must total 100.")

        if min(plan.control.weight, plan.treatment.weight) <= 0:
            raise ValueError("Both variants require traffic.")

        if plan.participation_percent != 100:
            raise ValueError("Participation must be 100 percent.")

        supported_metrics = {
            "llm_token_usage": ("mean", "decrease"),
            "llm_latency": ("mean", "decrease"),
            "answer_passed": ("occurrence", "increase"),
        }

        metrics = [
            plan.primary_metric,
            *plan.secondary_metrics,
        ]

        event_names = [metric.event_name for metric in metrics]

        if len(event_names) != 3 or set(event_names) != set(supported_metrics):
            raise ValueError(
                "All three metrics must appear exactly once."
            )

        for metric in metrics:

            expected = supported_metrics[metric.event_name]

            actual = (
                metric.aggregation,
                metric.direction,
            )

            if actual != expected:
                raise ValueError(
                    f"Invalid configuration for {metric.event_name}"
                )