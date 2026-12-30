from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


from backend.routes import router


app = FastAPI(
    title = "YouTube RAG Chatbot API",
    description="Ask question about Youtube videos",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(router)

@app.get("/")
def home():
    return {
        "message": "Welcome to YouTube RAG Chatbot API"
    }