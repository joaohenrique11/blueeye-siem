from contextlib import asynccontextmanager

from fastapi import FastAPI
from pydantic import BaseModel

from app.db import init_db, insert_event, list_events
from app.parser import parse_line

@asynccontextmanager
async def lifespan(app):
    init_db()
    yield

app = FastAPI(title="blueeye-siem", lifespan=lifespan)

class RawLog(BaseModel):
    host: str
    message: str

@app.post("/ingest")
def ingest(log: RawLog):
    event = parse_line(log.message, log.host)
    if event is None:
        return {"status": "ignored"}
    insert_event(event)
    return {"status": "ok"}

@app.get("/events")
def events(limit: int = 50):
    return list_events(limit)