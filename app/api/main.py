
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from app.main import handle_message


# Create FastAPI application
app = FastAPI(
    title="Restaurant AI Assistant",
    description="AI-powered Restaurant Chatbot API",
    version="1.0.0"
)


# Chat request model
class ChatRequest(BaseModel):
    message: str = Field(min_length=1)
    session_id: str | None = None


# Home route - Open chatbot website
@app.get("/")
def home():
    html_file = (
        Path(__file__).resolve().parents[1]
        / "static"
        / "index.html"
    )

    if not html_file.exists():
        raise HTTPException(
            status_code=404,
            detail="Chatbot website file not found."
        )

    return FileResponse(html_file)


# Health check route
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "Restaurant AI Assistant API is running!"
    }


# Chat route - Connect with existing AI assistant
@app.post("/chat")
def chat(request: ChatRequest):

    message = request.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )

    session_id = request.session_id or str(uuid4())

    try:
        response = handle_message(
            message,
            session_id
        )

        return {
            "session_id": session_id,
            "response": response
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Something went wrong while processing your message."
        )
