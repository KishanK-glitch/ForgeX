import sys
import os
import asyncio
import cv2
import time
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
import socketio
import uvicorn

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 1. IMPORT YOUR AI BRAIN AND SWARM
from verification.detector import ThreatDetector
from triage.agent import swarm_app # We are finally importing the LangGraph brain

app = FastAPI(title="Sentinel-X Core API")

# Allow Ananya's frontend to talk to this server without CORS blocking it
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Allow the frontend to download threat snapshots
app.mount("/assets/snapshots", StaticFiles(directory="assets/snapshots"), name="snapshots")
sio = socketio.AsyncServer(async_mode='asgi', cors_allowed_origins='*')
socket_app = socketio.ASGIApp(sio, app)

# =====================================================================
# TECH LEAD DECISION REQUIRED HERE:
# If you are using Path A (Scissors/Knife): Keep "models/yolov8n.pt"
# If you are using Path B (Roboflow Guns): Change to "models/threat_weapons.pt"
# =====================================================================
detector = ThreatDetector(model_path="models/yolov8n.pt", confidence_threshold=0.60)

# Global state
latest_payload = None
last_snapshot_time = 0

def process_alert(payload):
    """Triggers the LangGraph Swarm logic when a threat is detected"""
    print("\n[PIPELINE] Code Red. Routing telemetry to LangGraph Swarm...")
    
    # Format data for the Swarm's memory state
    initial_state = {
        "detections": payload["detections"],
        "severity_score": 0,
        "requires_dispatch": False,
        "status_message": ""
    }
    
    # Execute the LangGraph workflow
    result = swarm_app.invoke(initial_state)
    print(f"[SWARM OUTCOME] {result['status_message']}\n")


# ---------------------------------------------------------
# PIPE 1: HTTP MJPEG Video Stream + AI Inference
# ---------------------------------------------------------
async def generate_video_stream():
    global latest_payload, last_snapshot_time
    
    # NOTE: You are currently hardcoded to a video file. 
    # Change to cv2.VideoCapture(0) if you want to use your laptop webcam for the live demo.
    cap = cv2.VideoCapture("assets/demo_fight_720p.mp4")
    
    frame_delay = 1.0 / 5.0 # Throttle to 5 FPS
    
    while cap.isOpened():
        start_time = time.time()
        
        ret, frame = cap.read()
        if not ret:
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0) # Loop video
            continue
            
        # Pass the frame to YOLO
        threat_detected, annotated_frame, payload_data = detector.analyze_frame(frame)
        current_time = time.time()

        if threat_detected:
            snapshot_url = None
            
            # COOLDOWN LOGIC: Only save a picture if 5 seconds have passed
            if current_time - last_snapshot_time > 5.0:
                snapshot_filename = f"assets/snapshots/threat_{int(current_time)}.jpg"
                cv2.imwrite(snapshot_filename, annotated_frame)
                print(f"[EVIDENCE] Snapshot saved: {snapshot_filename}")
                last_snapshot_time = current_time
                snapshot_url = f"/{snapshot_filename}"
            
            latest_payload = {
                "timestamp": current_time,
                "node_id": "CAM_01",
                "threat_active": True,
                "snapshot_url": snapshot_url, 
                "detections": payload_data,
                "langgraph_status": "Evaluating..." 
            }
            
            # THE SWARM IS NOW ACTIVE. It will evaluate the threat and call Twilio if necessary.
            process_alert(latest_payload) 
            
        else:
            latest_payload = None # Clear ghost data

        # Convert the annotated frame to JPEG for the web stream
        _, buffer = cv2.imencode('.jpg', annotated_frame)
        frame_bytes = buffer.tobytes()
        
        # Yield to the HTTP endpoint
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        
        # Enforce the 5 FPS limit
        elapsed = time.time() - start_time
        sleep_time = max(0, frame_delay - elapsed)
        await asyncio.sleep(sleep_time)

@app.get("/video_feed")
async def video_feed():
    """The raw video pipe for the UI background"""
    return StreamingResponse(generate_video_stream(), media_type="multipart/x-mixed-replace; boundary=frame")


# ---------------------------------------------------------
# PIPE 2: Socket.IO Metadata Stream
# ---------------------------------------------------------
@sio.on('connect')
async def connect(sid, environ):
    print(f"\n[SYSTEM] FRONTEND CONNECTED! Target SID: {sid}")

@sio.on('disconnect')
async def disconnect(sid):
    print(f"\n[SYSTEM] Frontend Disconnected: {sid}")

async def emit_metadata_loop():
    """Background task to push YOLO bounding boxes to Ananya's canvas"""
    global latest_payload
    while True:
        if latest_payload:
            await sio.emit('yolo_data', latest_payload)
        await asyncio.sleep(0.2)


# ---------------------------------------------------------
# Server Startup
# ---------------------------------------------------------
@app.on_event("startup")
async def startup_event():
    print("[SYSTEM] Booting AI Pipeline and Telemetry Loop...")
    asyncio.create_task(emit_metadata_loop())

if __name__ == "__main__":
    print("[SYSTEM] Starting Sentinel-X Swarm Server on Port 8000...")
    uvicorn.run(socket_app, host="0.0.0.0", port=8000)