from typing import TypedDict
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END
from langchain_core.tools import tool
import requests

load_dotenv()

llm = ChatOpenAI(
    model="gpt-4o-mini"
)


class HotelState(TypedDict):
    question: str
    city: str
    hotel_data: dict
    answer: str


@tool
def check_hotel():
    """Get hotel details"""

    response = requests.get(
        "http://127.0.0.1:8000/hotel"
    )

    return response.json()


def question_node(state):

    state["question"] = (
        "Is a luxury room available?"
    )

    return state


def memory_node(state):

    state["city"] = "Hyderabad"

    return state


def hotel_node(state):

    hotel_data = check_hotel.invoke({})

    state["hotel_data"] = hotel_data

    return state


def check_availability(state):

    if state["hotel_data"]["available"]:
        return "llm"

    return "suggest"


def llm_node(state):

    response = llm.invoke(
        f"""
        User Question:
        {state['question']}

        City:
        {state['city']}

        Hotel Data:
        {state['hotel_data']}

        Create a friendly answer.
        """
    )

    state["answer"] = response.content

    return state


def suggest_node(state):

    state["answer"] = (
        f"""
No rooms available in {state['city']}
"""
    )

    return state


builder = StateGraph(HotelState)

builder.add_node("question", question_node)
builder.add_node("memory", memory_node)
builder.add_node("hotel", hotel_node)
builder.add_node("llm", llm_node)
builder.add_node("suggest", suggest_node)

builder.add_edge(START, "question")
builder.add_edge("question", "memory")
builder.add_edge("memory", "hotel")

builder.add_conditional_edges(
    "hotel",
    check_availability,
    {
        "llm": "llm",
        "suggest": "suggest"
    }
)

builder.add_edge("llm", END)
builder.add_edge("suggest", END)

graph = builder.compile()

result = graph.invoke({})

print(result["answer"])