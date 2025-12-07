from fastapi import FastAPI
from backend.src.api.rag import router as rag_router

app = FastAPI()

app.include_router(rag_router, prefix="/rag", tags=["rag"])

@app.get("/")
async def read_main():
    return {"message": "Hello World"}
