from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from backend.agent.chat_agent import create_chat_agent
from langchain.schema import HumanMessage

app = FastAPI()
agent = create_chat_agent()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str
    history: list

@app.post("/chat")
def chat(request: ChatRequest):
    """Handles user chat messages."""
    state = {"messages": [HumanMessage(content=msg["content"]) for msg in request.history] + [HumanMessage(content=request.message)]}
    result = agent.invoke(state)
    reply = result["messages"][-1].content
    return {"response": reply}
