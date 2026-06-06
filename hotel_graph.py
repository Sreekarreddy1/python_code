from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langchain_core.tools import tool
import requests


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
        return "book"

    return "suggest"


def book_node(state):

    hotel = state["hotel_data"]

    state["answer"] = (
        f"""
Luxury Suite available at {hotel['hotel_name']}

City: {state['city']}

Price: ₹{hotel['price']}
"""
    )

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
builder.add_node("book", book_node)
builder.add_node("suggest", suggest_node)

builder.add_edge(START, "question")
builder.add_edge("question", "memory")
builder.add_edge("memory", "hotel")

builder.add_conditional_edges(
    "hotel",
    check_availability,
    {
        "book": "book",
        "suggest": "suggest"
    }
)

builder.add_edge("book", END)
builder.add_edge("suggest", END)

graph = builder.compile()

result = graph.invoke({})

print(result["answer"])