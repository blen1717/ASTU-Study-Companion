from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from backend.agent import ask_agent
from backend import math_tools

app = FastAPI(title="ASTU Study Companion API")
DATA_DIR = Path("data")


class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"


@app.get("/")
def home():
    return {"message": "ASTU Study Companion API is running. Open /docs to try it."}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat")
async def chat(req: ChatRequest):
    return await ask_agent(req.message, req.session_id)


@app.get("/files/{filename}")
def get_file(filename: str):
    path = DATA_DIR / Path(filename).name  # .name blocks tricks like ../../
    if not path.is_file():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(path, filename=path.name)

@app.get("/lab")
def lab(dist: str, a: float, b: float = 0.0):
    if dist not in ("binomial", "poisson", "normal"):
        raise HTTPException(status_code=400, detail="Unknown distribution")
    xs, ys, summary = math_tools.distribution_points(dist, a, b)
    return {"x": xs, "y": ys, "summary": summary}