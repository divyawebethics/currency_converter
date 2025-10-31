from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from agent import create_graph_agent
from langchain.messages import HumanMessage
app = FastAPI()
agent = create_graph_agent()

app.add_middleware(
    CORSMiddleware,
    allow_origins = ["*"],
    allow_credentials = True,
    allow_methods = ["*"], 
    allow_headers =  ["*"]
)

class ChatRequest(BaseModel):
    history: list
    message: str

@app("/convert")
def convert_currency(request: ChatRequest):
    state = {"messages": [HumanMessage(content = msg["content"]) for msg in request.history] 
             + [HumanMessage(content = request.message)]}
    result = agent.invoke(state)
    reply =  result["messages"][-1].content
    return {"response":reply}


