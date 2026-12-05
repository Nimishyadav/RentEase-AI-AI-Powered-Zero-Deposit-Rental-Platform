"""FastAPI app entrypoint."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import init_database
from .routers.api import router

app = FastAPI(title="RentEase AI API", version="1.0.0", description="Educational rental simulation. No real payments or guarantees.")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
app.include_router(router)

@app.on_event("startup")
def init_db():
    init_database()

@app.get("/")
def root(): return {"name": "RentEase AI", "docs": "/docs", "notice": "Educational simulation only. No real money is collected."}
