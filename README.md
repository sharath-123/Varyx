# Varyx

**Agentic experimentation for LLM-powered applications.**

Varyx turns natural-language optimization objectives into structured, human-approved experiments. It uses Flagsmith for variant assignment and experiment exposure tracking, evaluates live LLM responses, and recommends next steps based on observed quality, latency and token consumption.

Built for **Toggle Wars: Flagsmith Experimentation Hackathon --- Track 02: AI Agents and Feature Flags**.

## Why Varyx?

Changing a prompt can improve token efficiency while introducing latency or quality regressions. Varyx brings experiment planning, execution and evidence-based review into one workspace, without giving an AI agent unrestricted authority to change production rollouts.

## Features

-   Natural-language experiment planning with structured hypotheses, metrics and success criteria.
-   LangGraph orchestration with human approval before execution and after recommendation.
-   Flagsmith runtime verification, identity-based variant assignment and exposure tracking.
-   Live LLM evaluation through an OpenAI-compatible router.
-   Automated correctness checks, token and latency measurements, and model distribution reporting.
-   Deterministic comparisons against experiment targets.
-   AI-generated findings, risks and recommended next steps.
-   Minimal React dashboard for reviewing plans, results and decisions.

## Architecture

``` mermaid
flowchart TD
    U[Human reviewer] --> UI[React workspace]
    UI <--> API[FastAPI]
    API <--> G[LangGraph workflow]
    G --> P[AI planner]
    P --> A{Plan approved?}
    A -->|No| R[Stop]
    A -->|Yes| V[Runtime verification]
    V <--> F[Flagsmith]
    V -->|Verified| E[Experiment executor]
    V -->|Failed| R
    E <--> F
    E <--> L[FreeLLMAPI router]
    E --> Q[Correctness evaluator]
    Q --> M[Metrics analyzer]
    E -. Exposure and metric events .-> F
    M --> D[AI decision agent]
    D --> H{Human recommendation review}
    H --> S[Record decision]
```

The workflow uses in-memory checkpoints. Accepting a recommendation records a decision; it does not mutate Flagsmith flags or automatically roll out a treatment.

## Flagsmith integration

Varyx operates against an existing, manually configured Flagsmith experiment. The demonstrated configuration is `prompt_strategy_v2` (experiment #1463), with `basic` as control and `structured` as treatment, configured for a 50:50 allocation.

Before execution, Varyx checks the feature definition, environment enablement, enrollment, consistent experiment ID and presence of both strategies using sampled identities. Verification does not record experiment exposures. Exact allocation and metric definitions are manually confirmed by the reviewer.

During live execution, the Flagsmith SDK retrieves the experiment flag and records eligible exposures. Varyx queues custom metric events with identity and experiment metadata:

  -------------------------------------------------------------------------------------------
  Event                   Meaning                                     Aggregation
  ----------------------- ------------------------------------------- -----------------------
  `llm_token_usage`       Total tokens per response, when available   Mean

  `llm_latency`           LLM request latency in milliseconds         Mean

  `answer_passed`         Response passed the correctness evaluator   Occurrence

  `answer_failed`         Response failed the correctness evaluator   Diagnostic event
  -------------------------------------------------------------------------------------------

The local results dashboard uses measured evaluation results, not warehouse queries. Event delivery and warehouse ingestion should be independently checked in Flagsmith.

## Demonstration results

The following values were observed in a live frontend-driven run of experiment #1463 with a budget of 10 evaluations. All completed responses used `qwen/qwen3.8-27b`.

  Metric                    Basic (control)   Structured (treatment)           Observed change
  ----------------------- ----------------- ------------------------ -------------------------
  Completed evaluations                   3                        7                  10 total
  Average tokens                     239.00                    89.43          62.58% reduction
  Average latency                 597.51 ms                218.84 ms          63.37% reduction
  Answer correctness                   100%                     100%   0 percentage-point drop

All 10 evaluations completed without execution errors. All three numerical targets were met in this run. The decision agent nevertheless recommended **continue experiment**, with low confidence, because the sample was small and unevenly distributed.

These are descriptive results from one exploratory run, not proof of statistical significance or guaranteed production savings. Earlier runs exhibited different latency and token outcomes. The proposed 500-evaluation sample is not a statistically powered estimate.

## Technology stack

  Layer             Technologies
  ----------------- -----------------------------------------------------
  Frontend          React, TypeScript, Vite, Tailwind CSS, Lucide React
  Backend           Python, FastAPI, Pydantic, uv
  Agent workflow    LangGraph, LangChain
  Experimentation   Flagsmith Python SDK and CLI
  LLM integration   FreeLLMAPI, OpenAI-compatible API
  Evaluation        Custom keyword-based evaluator
  Visualization     CSS-based comparison charts

## Getting started

### Prerequisites

-   Python compatible with `backend/pyproject.toml` and the `uv` package manager.
-   Node.js compatible with the project's Vite version and npm.
-   A Flagsmith project, environment SDK key, and authenticated Flagsmith CLI with project access.
-   An OpenAI-compatible LLM endpoint; the demonstrated setup uses a locally running FreeLLMAPI router.

### 1. Clone the repository

``` bash
git clone https://github.com/sharath-123/Varyx.git
cd Varyx
```

### 2. Configure the backend

``` bash
cd backend
uv sync
```

Create `backend/.env` with your own values:

``` dotenv
FLAGSMITH_ENVIRONMENT_KEY=your_environment_sdk_key
FLAGSMITH_PROJECT_ID=your_numeric_project_id
EXPERIMENT_FEATURE_NAME=prompt_strategy_v2
LLM_API_KEY=your_router_api_key
LLM_BASE_URL=http://127.0.0.1:31415/v1
LLM_MODEL=auto
LLM_TEMPERATURE=0.0
```

Authenticate the Flagsmith CLI using `flagsmith login` (use `uv run flagsmith login` if installed in the project environment). Ensure it can read the configured project. Never commit credentials.

In Flagsmith, create and enable a multivariate feature matching `EXPERIMENT_FEATURE_NAME`, with values `basic` and `structured`. Configure an active experiment with 50:50 allocation, full participation, and the metric events listed above. Confirm the actual configuration before approving execution.

Start your LLM router, then start the backend:

``` bash
uv run uvicorn app.main:app --reload
```

API documentation: http://127.0.0.1:8000/docs

### 3. Start the frontend

In a separate terminal, from the repository root:

``` bash
cd frontend
npm install
```

Create `frontend/.env`:

``` dotenv
VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1
```

``` bash
npm run dev
```

Open http://localhost:5173. To check the production build, run `npm run build`.

## Using Varyx

1.  Enter an objective, such as: *Reduce LLM token consumption by at least 20 percent without compromising answer correctness.*
2.  Generate and review the experiment plan.
3.  Confirm the Flagsmith allocation, participation and metrics manually.
4.  Choose an execution budget and approve the plan.
5.  Wait for runtime verification, live evaluation and analysis.
6.  Inspect variant comparisons, success criteria and model distribution.
7.  Accept or reject the AI recommendation.

The execution request is synchronous and may take several minutes. Keep the backend and LLM router running throughout the workflow.

## API reference

Base path: `/api/v1`

  --------------------------------------------------------------------------------------------
  Method                  Endpoint                         Purpose
  ----------------------- -------------------------------- -----------------------------------
  POST                    `/agents/plan`                   Generate an experiment plan

  GET                     `/agents/{thread_id}`            Retrieve workflow state

  POST                    `/agents/{thread_id}/approve`    Approve or reject a plan

  POST                    `/agents/{thread_id}/decision`   Accept or reject a recommendation
  --------------------------------------------------------------------------------------------

Example plan request:

``` json
{"objective":"Reduce LLM token consumption by at least 20 percent without compromising answer correctness."}
```

Example execution approval (only after manually checking configuration):

``` json
{"approved":true,"execution_budget":10,"configuration_verified":true}
```

Example recommendation approval:

``` json
{"approved":true}
```

## Project structure

``` text
Varyx/
├── backend/
│   ├── app/
│   │   ├── agents/       # Planner, decision agent and LangGraph workflow
│   │   ├── api/          # FastAPI routes
│   │   ├── core/         # Configuration
│   │   ├── schemas/      # Pydantic models
│   │   ├── services/     # Flagsmith, LLM, evaluation and execution
│   │   └── main.py
│   ├── data/            # Evaluation dataset and local run results
│   ├── pyproject.toml
│   └── uv.lock
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   ├── hooks/
│   │   ├── pages/
│   │   └── types/
│   └── package.json
└── README.md
```

## Current limitations and future work

-   Experiment provisioning and rollout changes are manual; Varyx does not automatically mutate Flagsmith configuration.
-   Exact traffic allocation and metric definitions are not verified through the Admin API.
-   SDK event tracking is integrated, but warehouse ingestion has not been independently documented here.
-   Workflow checkpoints are in memory and are lost when the backend restarts.
-   The evaluator uses keyword matching, which may miss semantic errors and contradictions.
-   Small, unbalanced samples and dynamic model routing limit causal interpretation. Historical exposures can also affect cumulative Flagsmith analytics.
-   The current local MVP has no application authentication or production job queue.

Future improvements include persistent checkpoints, asynchronous execution, richer evaluators, balanced evaluation datasets, statistical analysis and verified warehouse-backed reporting.

------------------------------------------------------------------------

Built for Toggle Wars with Flagsmith. Designed to make AI experimentation measurable, reviewable and human-controlled.
