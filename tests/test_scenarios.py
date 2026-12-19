from importlib import import_module

import pytest
from langchain_core.messages import HumanMessage
from langchain_core.runnables import RunnableConfig

from app.models import OrderIntent


@pytest.fixture(autouse=True)
def offline_graph(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    module = import_module("app.graph")
    orders = {
        "I want 5 burgers": ("burger", 5),
        "no, give me 2 pasta instead": ("pasta", 2),
        "2 pizzas": ("pizza", 2),
        "5 burgers": ("burger", 5),
        "no, give me 1 dosa": ("dosa", 1),
    }

    def extract_order(state):
        message = next(msg.content for msg in reversed(state["messages"]) if isinstance(msg, HumanMessage))
        if message not in orders:
            return OrderIntent(intent="unrelated")
        dish, quantity = orders[message]
        return OrderIntent(intent="new_order", dish_name=dish, quantity=quantity)

    monkeypatch.setattr(module, "extract_order", extract_order)
    monkeypatch.setattr(module, "say", lambda instruction, _state: instruction)

def run_simulation(user_inputs: list[str], cook_outcomes: list[bool] | None = None, serve_outcomes: list[bool] | None = None):
    module = import_module("app.graph")
    graph = module.builder.compile()
    inputs = list(user_inputs)

    def fake_input(prompt: str) -> str:
        return inputs.pop(0) if inputs else "bye"

    config: RunnableConfig = {
        "configurable": {
            "input_fn": fake_input,
            "cook_outcomes": list(cook_outcomes or []),
            "serve_outcomes": list(serve_outcomes or [])
        },
        "recursion_limit": 100
    }
    
    final_state = None
    for final in graph.stream(module.initial_state(), config=config, stream_mode="values"):
        final_state = final

    return final_state

def test_tc1():
    """TC1: unrelated -> partial -> reject & reorder -> unavailable => END (order retries)"""
    s = run_simulation(["what is the weather today?", "I want 5 burgers", "no, give me 2 pasta instead"])
    assert s["order_retries"] == 0
    assert s["final_result"] == "NOT COMPLETED: order attempts exhausted"

def test_tc2():
    """TC2: available -> cook fail, cook ok -> serve fail -> cook ok -> serve ok => SUCCESS"""
    s = run_simulation(["2 pizzas"], cook_outcomes=[False, True, True], serve_outcomes=[False, True])
    assert s["final_result"] == "COMPLETED"
    assert s["cook_retries"] == 0 
    assert s["serve_retries"] == 1

def test_tc3():
    """TC3: partial -> reject -> available -> cook fail, ok -> serve fail -> cook ok -> serve fail => FAIL (cook exhausted)"""
    s = run_simulation(["5 burgers", "no, give me 1 dosa"], cook_outcomes=[False, True, True], serve_outcomes=[False, False])
    assert s["final_result"] == "NOT COMPLETED: serve failed and cook retries exhausted"
    assert s["cook_retries"] == 0
