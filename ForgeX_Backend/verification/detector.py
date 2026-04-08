from ultralytics import YOLO
import cv2

class ThreatDetector:
    def __init__(self, model_path="yolov8n.pt", confidence_threshold=0.70):
        # NOTE: Ultralytics will auto-download the base model the first time it runs.
        # After it downloads, move it into your models/ directory for offline use.
        print(f"[VERIFICATION] Initializing YOLOv8 Edge Inference...")
        self.model = YOLO(model_path)
        self.confidence_threshold = confidence_threshold
        
        # COCO Class 0 = Person. Update this list if using a custom weapon model.
        self.threat_classes = [0] 

    def analyze_frame(self, frame):
        """
        Runs edge inference on the 1fps frame.
        Returns: (threat_detected: bool, annotated_frame: array, payload_data: list)
        """
        # verbose=False stops YOLO from spamming your terminal every second
        results = self.model(frame, verbose=False)
        
        threat_detected = False
        payload_data = []
        annotated_frame = frame.copy()

        # Parse the bounding boxes
        for box in results[0].boxes:
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])

            # If it matches our threat class and beats the threshold
            if cls_id in self.threat_classes and conf >= self.confidence_threshold:
                threat_detected = True
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                
                payload_data.append({
                    "threat_type": "DETECTED_CLASS_" + str(cls_id),
                    "confidence": round(conf, 2),
                    "bbox": [x1, y1, x2, y2]
                })
                
                # Draw the aggressive red bounding box for your live demo UI
                cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
                cv2.putText(annotated_frame, f"THREAT CONF: {conf:.2f}", (x1, y1 - 10), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

        return threat_detected, annotated_frame, payload_data