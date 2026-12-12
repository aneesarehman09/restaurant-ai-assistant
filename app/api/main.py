
from uuid import uuid4

from fastapi import FastAPI
from pydantic import BaseModel

from app.main import handle_message


app = FastAPI(
    title="Restaurant AI Assistant API",
    description="API for Restaurant AI Assistant",
    version="1.0.0"
)


class ChatRequest(BaseModel):
    message: str
    session_id: str | None = None


@app.get("/")
def home():
    return {
        "message": "Restaurant AI Assistant API is running!"
    }


@app.post("/chat")
def chat(request: ChatRequest):

    session_id = request.session_id or str(uuid4())

    response = handle_message(
        request.message,
        session_id=session_id
    )

    return {
        "session_id": session_id,
        "user_message": request.message,
        "assistant_response": response
    }
