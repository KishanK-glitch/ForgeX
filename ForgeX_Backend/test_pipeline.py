import cv2
import time
from ingestion.rtsp_capture import VideoIngestor
from verification.detector import ThreatDetector

# Configuration
VIDEO_FILE = "assets/demo_fight_720p.mp4" # Make sure your actual video is named this!

def run_edge_test():
    print("[SYSTEM] Booting Code Gijutsu Edge Node Test...")

    # 1. Initialize Ingestion (1 fps limit)
    ingestor = VideoIngestor(source_path=VIDEO_FILE, target_fps=1)
    ingestor.start()

    # 2. Initialize Verification (YOLOv8)
    detector = ThreatDetector(model_path="models/yolov8n.pt", confidence_threshold=0.60)

    print("[SYSTEM] Pipeline active. Press 'q' to quit.")

    try:
        while True:
            # Grab the throttled frame from the queue
            frame = ingestor.read()
            
            if frame is not None:
                # Run the frame through YOLO
                threat_detected, annotated_frame, payload = detector.analyze_frame(frame)
                
                # Show the output locally for the test
                cv2.imshow("Code Gijutsu - Edge Verification Test", annotated_frame)
                
                if threat_detected:
                    print(f"\n[ALERT] Target Acquired!")
                    print(f"Payload generated: {payload}")
            
            # Allow OpenCV to render the window and check for the 'q' quit key
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    except KeyboardInterrupt:
        print("[SYSTEM] Test aborted by user.")
    finally:
        ingestor.stop()
        cv2.destroyAllWindows()
        print("[SYSTEM] Node shut down.")

if __name__ == "__main__":
    run_edge_test()