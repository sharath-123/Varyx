from app.services.llm_service import get_llm_service
from app.services.prompt_builder import (
    PromptBuilder,
    PromptStrategy,
)


service = get_llm_service()

question = "What is the capital of India?"

for strategy in PromptStrategy:

    prompt = PromptBuilder.build(
        question=question,
        strategy=strategy,
    )

    response = service.generate(prompt)

    print(f"\n--- {strategy.value.upper()} ---")

    print("Prompt:", prompt)
    print("Answer:", response.content)
    print("Model:", response.model)
    print("Latency:", response.latency_ms, "ms")
    print("Input tokens:", response.input_tokens)
    print("Output tokens:", response.output_tokens)
    print("Total tokens:", response.total_tokens)