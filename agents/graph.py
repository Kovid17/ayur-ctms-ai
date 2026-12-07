from typing import TypedDict, Optional, Dict, Any
from langgraph.graph import StateGraph, END
from agents.compliance_agent import run_compliance_agent
from agents.mapping_agent import run_mapping_agent
from agents.safety_agent import run_safety_agent


# Shared memory (State) passed between agents
class TrialState(TypedDict):
    task_type: str               # "compliance" | "mapping" | "safety"
    input_text: str
    result: Optional[Dict[str, Any]]


def compliance_node(state: TrialState) -> dict:
    return {"result": run_compliance_agent(state["input_text"])}


def mapping_node(state: TrialState) -> dict:
    return {"result": run_mapping_agent(state["input_text"])}


def safety_node(state: TrialState) -> dict:
    return {"result": run_safety_agent(state["input_text"])}


def route_task(state: TrialState) -> str:
    return state["task_type"]


# Build the LangGraph workflow
builder = StateGraph(TrialState)
builder.add_node("compliance", compliance_node)
builder.add_node("mapping", mapping_node)
builder.add_node("safety", safety_node)

builder.set_conditional_entry_point(
    route_task,
    {
        "compliance": "compliance",
        "mapping": "mapping",
        "safety": "safety",
    },
)

builder.add_edge("compliance", END)
builder.add_edge("mapping", END)
builder.add_edge("safety", END)

trial_graph = builder.compile()