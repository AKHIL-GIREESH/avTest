from typing import TypedDict

from langgraph.graph import END, StateGraph
from openai import OpenAI


class AgentState(TypedDict):
    input: str
    intent: str
    output: str


client = OpenAI(
    base_url="http://localhost:4000",
    api_key="sk-local",
)


def classify(state: AgentState) -> dict:
    """Classify user input as order_status or general."""
    response = client.chat.completions.create(
        model="local-llama",
        messages=[
            {
                "role": "system",
                "content": (
                    "Classify the user's message into exactly one intent: "
                    "'order_status' or 'general'. Reply with only the label."
                ),
            },
            {"role": "user", "content": state["input"]},
        ],
    )
    intent = (response.choices[0].message.content or "").strip().lower()
    return {"intent": intent}


def tool_call(state: AgentState) -> dict:
    """Return a mock order status when intent is order_status; otherwise leave output empty."""
    if "order_status" in state.get("intent", "").lower():
        return {"output": "Mock tool result: Order #1234 is out for delivery."}
    return {"output": ""}


def respond(state: AgentState) -> dict:
    """Call the model for general queries when output is still empty."""
    if state.get("output"):
        return {}

    response = client.chat.completions.create(
        model="local-llama",
        messages=[{"role": "user", "content": state["input"]}],
    )
    reply = response.choices[0].message.content or ""
    return {"output": reply}


def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node("classify", classify)
    graph.add_node("tool_call", tool_call)
    graph.add_node("respond", respond)

    graph.set_entry_point("classify")
    graph.add_edge("classify", "tool_call")
    graph.add_edge("tool_call", "respond")
    graph.add_edge("respond", END)

    return graph.compile()


if __name__ == "__main__":
    app = build_graph()
    result = app.invoke(
        {
            "input": "Where is my order #1234?",
            "intent": "",
            "output": "",
        }
    )
    print(result["output"])
