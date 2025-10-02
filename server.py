from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel
import uvicorn

app = FastAPI()

# Define the request model
class ChatRequest(BaseModel):
    username: str
    questions: str

# Chatbot POST endpoint
@app.post("/chatbot")
async def chatbot(request: ChatRequest, authorization: str = Header(None)):
    # Simple token check
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    token = authorization.split(" ")[1]
    # For testing, just echo back what the user sent
    return {
        "username": request.username,
        "questions": request.questions,
        "reply": f"Hello {request.username}, your question was received!"
    }

# Run server on port 5001
if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=5043)
