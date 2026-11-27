import time
from uuid import uuid4

from app.services.event_tracking import (
    get_event_tracking_service,
)
from app.services.llm_service import get_llm_service
from app.services.prompt_builder import (
    PromptBuilder,
    PromptStrategy,
)
from app.services.evaluator import AnswerEvaluator


tracker = get_event_tracking_service()
llm = get_llm_service()
evaluator = AnswerEvaluator()

identity = f"varyx_live_{uuid4().hex}"

question = "What is the capital of India?"
expected_answers = ["New Delhi"]

# 1. Resolve variant and automatically record exposure
flag = tracker.get_experiment_flag(
    feature_name="prompt_strategy",
    identity=identity,
)

strategy = PromptStrategy(flag.variant)

print("\n--- Live Experiment Exposure ---")
print("Identity:", identity)
print("Enabled:", flag.enabled)
print("Variant:", flag.variant)
print("Experiment ID:", flag.experiment.id)
print("Enrolled:", flag.experiment.in_experiment)

# 2. Generate prompt
prompt = PromptBuilder.build(
    question,
    strategy,
)

# 3. Execute LLM
response = llm.generate(prompt)

# 4. Evaluate response
passed, score = evaluator.evaluate(
    response.content,
    expected_answers,
)

# 5. Submit experiment metrics
tracker.track_evaluation(
    identity=identity,
    variant=strategy.value,
    passed=passed,
    latency_ms=response.latency_ms,
    total_tokens=response.total_tokens,
    experiment_id=str(flag.experiment.id),
    model=response.model,
)

print("\n--- Evaluation Result ---")
print("Question:", question)
print("Response:", response.content)
print("Passed:", passed)
print("Score:", score)
print("Model:", response.model)
print("Latency:", response.latency_ms, "ms")
print("Total tokens:", response.total_tokens)

# 6. Allow background event processing
time.sleep(10)

print("\nExperiment events submitted.")
print("Check Flagsmith for ingestion.")