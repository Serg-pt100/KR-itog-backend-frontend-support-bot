from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.api.routes import auth, chat
from app.core.middleware import LoggingMiddleware

app = FastAPI(
    title="Учебный чат-бот поддержки",
    description="API для учебного чат-бота (Python, Java, C++, Rust) с авторизацией и историей сессий.",
    version="1.0.0",
)

app.add_middleware(LoggingMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(chat.router)

app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
