def build_analysis_payload(data: dict) -> dict:

    return {
        "run_id": data["run_id"],

        "summary": data["summary"],

        "observations": [
            {
                "variant": result["variant"],
                "question_id": result["question_id"],
                "passed": result["passed"],
                "latency_ms": result["response"]["latency_ms"],
                "total_tokens": result["response"]["total_tokens"],
                "model": result["response"]["model"],
            }
            for result in data["results"]
        ],

        "execution_errors": len(
            data.get("errors", [])
        ),

        "limitations": [
            "Accuracy applies only to completed evaluations.",
            "Dynamic LLM model routing.",
            "Keyword-based correctness evaluation.",
            "Sample size may be insufficient for statistical significance.",
            "Historical Flagsmith exposures may include failed evaluations.",
        ],
    }