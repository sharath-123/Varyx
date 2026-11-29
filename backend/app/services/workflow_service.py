from uuid import uuid4
from threading import RLock

from langchain_core.runnables import RunnableConfig
from langgraph.types import Command

from app.agents.graph import experiment_graph
from app.schemas.workflow import WorkflowResponse


class WorkflowNotFoundError(Exception):
    pass


class WorkflowConflictError(Exception):
    pass


class WorkflowService:

    def __init__(self):

        self.graph = experiment_graph
        self.lock = RLock()

    def _config(self, thread_id: str) -> RunnableConfig:

        return {
            "configurable": {
                "thread_id": thread_id,
            }
        }

    def _response(
        self,
        thread_id: str,
        state: dict,
    ) -> WorkflowResponse:

        results = state.get("experiment_results") or {}

        return WorkflowResponse(
            thread_id=thread_id,
            status=state.get("status", "unknown"),
            plan=state.get("plan"),
            verification=state.get("verification"),
            summary=results.get("summary"),
            decision=state.get("decision"),
            approved=state.get("approved"),
            decision_approved=state.get("decision_approved"),
            error=state.get("error"),
        )

    def _get_state(self, thread_id: str):

        snapshot = self.graph.get_state(
            self._config(thread_id)
        )

        if not snapshot.values:
            raise WorkflowNotFoundError(
                "Workflow not found."
            )

        return snapshot

    def create(self, objective: str) -> WorkflowResponse:

        thread_id = uuid4().hex

        with self.lock:

            result = self.graph.invoke(
                {"objective": objective},
                config=self._config(thread_id),
            )

        return self._response(thread_id, result)

    def get(self, thread_id: str) -> WorkflowResponse:

        snapshot = self._get_state(thread_id)

        return self._response(
            thread_id,
            snapshot.values,
        )

    def approve(
        self,
        thread_id: str,
        approved: bool,
        execution_budget: int,
        configuration_verified: bool,
    ) -> WorkflowResponse:

        with self.lock:

            snapshot = self._get_state(thread_id)

            if (
                snapshot.values.get("status")
                != "awaiting_approval"
                or "approval" not in snapshot.next
            ):
                raise WorkflowConflictError(
                    "Workflow is not awaiting plan approval."
                )

            if approved and not configuration_verified:
                raise ValueError(
                    "Confirm the experiment configuration."
                )

            result = self.graph.invoke(
                Command(
                    resume={
                        "approved": approved,
                        "execution_budget": execution_budget,
                        "configuration_verified": (
                            configuration_verified
                        ),
                    }
                ),
                config=self._config(thread_id),
            )

        return self._response(thread_id, result)

    def approve_decision(
        self,
        thread_id: str,
        approved: bool,
    ) -> WorkflowResponse:

        with self.lock:

            snapshot = self._get_state(thread_id)

            if (
                snapshot.values.get("status")
                != "awaiting_decision_approval"
                or "decision_approval" not in snapshot.next
            ):
                raise WorkflowConflictError(
                    "Workflow is not awaiting decision approval."
                )

            result = self.graph.invoke(
                Command(
                    resume={"approved": approved}
                ),
                config=self._config(thread_id),
            )

        return self._response(thread_id, result)


workflow_service = WorkflowService()