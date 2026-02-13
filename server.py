import json
import os
from fastapi import FastAPI
from datetime import datetime

app = FastAPI()

motion_events = []
EVENTS_FILE = "events.json"
if os.path.exists(EVENTS_FILE):
    with open(EVENTS_FILE, "r") as f:
        motion_events = json.load(f)
else:
    motion_events = []

@app.get("/")
def root():
    return {"status": "Motion server running"}

@app.get("/events")
def get_events():
    return motion_events

@app.post("/event")
def add_event(pixels: int):
    event = {
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "pixels": pixels
    }
    motion_events.append(event)

    with open(EVENTS_FILE, "w") as f:
        json.dump(motion_events, f, indent=2)

        return {"message": "Event added", "event": event}
