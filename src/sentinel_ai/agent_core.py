from datetime import timedelta
from time import monotonic
from typing import Literal, Protocol, TypedDict
from uuid import UUID, uuid4

import httpx
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, ConfigDict, Field, model_validator

from sentinel_ai.detection import Assessment, detect
from sentinel_ai.events import SecurityEvent
from sentinel_ai.investigation import SearchRequest


class Scope(SearchRequest):
    @model_validator(mode="after")
    def bounded(self) -> "Scope":
        if self.end - self.start > timedelta(hours=24) or self.limit > 100:
            raise ValueError("Maximum scope: 24 hours and 100 events")
        return self


class Plan(BaseModel):
    model_config = ConfigDict(extra="forbid")
    action: Literal["search", "finish"]


class Gateway(Protocol):
    def plan(self, count: int, attempt: int, timeout: float) -> Plan: ...


class MockGateway:
    def plan(self, count: int, attempt: int, timeout: float) -> Plan:
        return Plan(action="search" if attempt == 0 else "finish")


class HTTPGateway:
    def __init__(self, provider: Literal["openai", "ollama"], model: str, key: str = "") -> None:
        self.provider = provider
        self.model = model
        self.key = key

    def plan(self, count: int, attempt: int, timeout: float) -> Plan:
        prompt = (
            'Return JSON only: {"action":"search"} or {"action":"finish"}. '
            f"Retrieved count: {count}; attempts: {attempt}. No other tools exist."
        )
        messages = [{"role": "user", "content": prompt}]
        with httpx.Client(timeout=timeout, trust_env=False) as client:
            if self.provider == "openai":
                response = client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={"Authorization": f"Bearer {self.key}"},
                    json={"model": self.model, "messages": messages, "max_tokens": 64},
                )
                response.raise_for_status()
                raw = response.json()["choices"][0]["message"]["content"]
            else:
                response = client.post(
                    "http://127.0.0.1:11434/api/chat",
                    json={
                        "model": self.model,
                        "messages": messages,
                        "stream": False,
                        "format": "json",
                        "options": {"num_predict": 64},
                    },
                )
                response.raise_for_status()
                raw = response.json()["message"]["content"]
        return Plan.model_validate_json(raw)


class Reader(Protocol):
    def search(self, request: SearchRequest) -> list[SecurityEvent]: ...


class Report(BaseModel):
    run_id: UUID = Field(default_factory=uuid4)
    scope: Scope
    assessment: Assessment
    evidence_ids: list[UUID]
    trace: list[str]
    status: Literal["complete", "inconclusive"]
    recommendation: str = "Human review only; no automated response."


class AgentState(TypedDict):
    events: list[SecurityEvent]
    attempts: int
    trace: list[str]
    action: Literal["search", "finish"]
    failed: bool


def investigate(scope: Scope, reader: Reader, gateway: Gateway) -> Report:
    deadline = monotonic() + 20
    tools = {"search": reader.search}

    def plan(state: AgentState) -> AgentState:
        state["trace"].append("triage:plan")
        remaining = deadline - monotonic()
        if state["failed"] or remaining <= 0 or state["attempts"] >= 2:
            state["action"] = "finish"
            return state
        try:
            state["action"] = gateway.plan(
                len(state["events"]), state["attempts"], min(remaining, 5)
            ).action
        except (ValueError, httpx.HTTPError, KeyError, IndexError, TypeError):
            state["failed"] = True
            state["action"] = "finish"
        return state

    def search(state: AgentState) -> AgentState:
        state["attempts"] += 1
        state["trace"].append("tool:search")
        try:
            events = tools["search"](scope)
            if len(events) > scope.limit or any(
                not scope.start <= e.timestamp <= scope.end for e in events
            ):
                raise ValueError("Scope violation")
            state["events"] = events
        except ValueError:
            state["failed"] = True
        return state

    def critic(state: AgentState) -> AgentState:
        state["trace"].append("critic:validate")
        if len({e.event_id for e in state["events"]}) != len(state["events"]):
            state["failed"] = True
        return state

    def route(state: AgentState) -> Literal["search", "finish"]:
        return "finish" if state["failed"] else state["action"]

    graph = StateGraph(AgentState)
    graph.add_node("plan", plan)
    graph.add_node("search", search)
    graph.add_node("critic", critic)
    graph.add_edge(START, "plan")
    graph.add_conditional_edges("plan", route, {"search": "search", "finish": END})
    graph.add_edge("search", "critic")
    graph.add_edge("critic", "plan")
    initial: AgentState = {
        "events": [],
        "attempts": 0,
        "trace": [],
        "action": "finish",
        "failed": False,
    }
    result = graph.compile().invoke(initial, {"recursion_limit": 12})
    events = result["events"]
    ids = {e.event_id for e in events}
    failed = result["failed"] or monotonic() > deadline
    assessment = Assessment(classification="inconclusive", findings=[])
    if not failed:
        assessment = detect(events)
        if any(not set(f.evidence_ids) <= ids for f in assessment.findings):
            assessment = Assessment(classification="inconclusive", findings=[])
    return Report(
        scope=scope,
        assessment=assessment,
        evidence_ids=sorted(ids),
        trace=result["trace"],
        status="inconclusive" if assessment.classification == "inconclusive" else "complete",
    )
