import requests 
from langchain.agents import create_agent
from langchain.tools import tool 
from langchain_google_genai import ChatGoogleGenerativeAI
from typing_extensions import TypedDict, Annotated
from langchain.messages import AnyMessage, SystemMessage, ToolMessage, HumanMessage
from langgraph.graph import StateGraph, START, END 
from serpapi import GoogleSearch
from typing import Literal 
import operator

## Here are the api keys and the urls 
NEWS_API = "pub_4a68cda2e2c94650a027a5fa9075a149"

CURR_API_URL = "https://v6.exchangerate-api.com/v6/389d801f514c672c373e287d/latest/"
GEMINI_API_KEY = "AIzaSyBzagHv-3wrUucawFh2oj843YqI-hibLOU"


## let's first define the utility functions 
def search_currency_news(query: str):
    params = {
    "engine": "google_news",   
    "q": query,  
    "hl": "en",                
    "api_key": NEWS_API
    }
    search = GoogleSearch(params)  
    return  search.get_dict()

data = search_currency_news("what's the current rate for GBP to JPY/")
# def extract_new_data(results: dict):


## let's define the tools to bind with the model

@tool("currency_converter")
def currency_converter(amount: float, from_currency: str, to_currency: str):
    """Get currency convertor data from the api"""
    try:
        response = requests.get(f"{CURR_API_URL}/{from_currency}")
        data = response.json()
        return data["conversion_rates"][to_currency]
    except Exception as e:
        return "Error fetching conversion rates" 

@tool("get_exchange_rate")
def get_exchange_rate(from_currency: str, to_currency: str):
    """Get current exchange rate between two currencies"""
    try:
        response = requests.get(f"{CURR_API_URL/{from_currency}}").json()
        data = response.json()
        rate = data["rates"].get(to_currency)
        if rate:
            return f"1 {from_currency} = {rate:.3f} {to_currency}"
        return "Unable to fetch exchange rates"
    except Exception as e:
        return str(e)

@tool("get_currency_news")
def get_currency_news(currency: str):
    """Explain why the currency rate is rising or dropping"""
    return search_currency_news()

## let's define the model now 

model = ChatGoogleGenerativeAI(
    model = "gemini-2.5-flash",
    temperature = 0.1,
    google_api_key = GEMINI_API_KEY
)

## let's bind the model with the tools 
tools = [currency_converter, get_exchange_rate, get_currency_news]
print(tools)
tools_by_name = {tool.name: tool for tool in tools}
model_with_tools = model.bind_tools(tools)


class MessageState(TypedDict):
    messages: Annotated[list[AnyMessage], operator.add]

def llm_calls(state:dict):
    """LLM decides whether to call a tool or not"""
    return {
        "messages": [
            model_with_tools.invoke(
                [
                    SystemMessage(
                        content = "You are a helpful currency converter assistant"
                    )
                ]
                + state["messages"]
            )
        ]
    }


def tool_node(state: dict):
    result = []
    for tool_call in state["messages"][-1].tool_calls:
        tool = tools_by_name[tool_call["name"]]
        observation = tool.invoke(tool_call["args"])
        result.append(ToolMessage(content = observation, tool_call_id = tool_call["id"]))
    return {"messages": result}


def should_continue(state: MessageState) -> Literal["tool_node"]:
    """Decide if we should continue the loop or stop based   upon whether the LLM made a tool call"""
    messages = state["messages"]
    last_message = messages[-1]
    if last_message.tool_calls:
        return "tool_node"
    return END

def create_graph_agent():
    agent_builder = StateGraph(MessageState)
    agent_builder.add_node("llm_calls", llm_calls)
    agent_builder.add_node("tool_node", tool_node)
    agent_builder.add_edge(START, "llm_calls")
    agent_builder.add_conditional_edges(
        "llm_calls", 
        should_continue,
        ["tool_node", END]
    )
    agent_builder.add_edge("tool_node", "llm_calls")
    return agent_builder.compile()


agent = create_graph_agent()
messages = [HumanMessage(content = "Convert 250 USD to EUR")]
messages = [HumanMessage(content = "what's the current rate for GBP to JPY?")]
messages = [HumanMessage(content = "Alert me when USD to INR crosses 86")]
messages = [HumanMessage(content = "why's INR falling today?")]


messages = agent.invoke({"messages":messages})

for m in messages["messages"]:
    m.pretty_print()