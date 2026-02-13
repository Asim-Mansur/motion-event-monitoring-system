# Real-Time Motion Event Monitoring System

A real-time camera-based motion detection system built using OpenCV, integrated with a FastAPI backend for event ingestion and querying. The system includes rate limiting, fault tolerance, persistence, and ML-based person detection to reduce false positives.

## Features
- Real-time motion detection using frame differencing
- Preprocessing with grayscale + Gaussian blur for noise reduction
- FPS measurement and performance optimizations (frame skipping)
- ML-based person detection (OpenCV HOG + SVM) to reduce false positives
- FastAPI backend with REST endpoints
- Rate-limited event reporting (cooldown)
- File-based persistence (events survive backend restart)
- Fault tolerant: camera continues even if backend is down

## Tech Stack
- Python 3.11
- OpenCV
- FastAPI + Uvicorn
- Requests

## Project Structure
final/
├── motion_detect.py
├── server.py
├── README.md
├── requirements.txt
└── .gitignore


## How to Run

### 1) Install dependencies
```bash
pip install -r requirements.txt
2) Start backend (FastAPI server)
uvicorn server:app --reload
3) Start camera system
python motion_detect.py
Press q to quit.

API Endpoints
GET / → server status

GET /events → list of stored events

POST /event?pixels=<int> → add an event

Notes
ML inference is only triggered when motion crosses the threshold to maintain real-time performance.

Event reporting is rate-limited to prevent backend flooding.

