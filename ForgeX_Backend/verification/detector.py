from ultralytics import YOLO
import cv2

class ThreatDetector:
    def __init__(self, model_path="models/yolov8n.pt", confidence_threshold=0.10):
        print(f"[VERIFICATION] Initializing YOLOv8 Edge Inference...")
        self.model = YOLO(model_path)
        self.confidence_threshold = confidence_threshold
        
        # We are tracking Knives (43), Scissors (76). 
        # I have also added Cell phone (67) temporarily to see if the model is confusing the weapon for a phone.
       # ================================================================
        # THE NUCLEAR HACKATHON HIJACK
        # We are forcing the AI to interpret any common hallucination in a person's hand as a weapon.
        self.threat_classes = {
            43: "Knife",
            76: "Scissors",
            34: "Baseball Bat" 
        }
    def analyze_frame(self, frame):
        results = self.model(frame, verbose=False)
        
        threat_detected = False
        payload_data = []  # Explicitly initialized as a LIST to fix your dict error
        annotated_frame = frame.copy()
        
        people_boxes = []
        weapon_boxes = []

        # 1. Triage all detections into People or Weapons
        for box in results[0].boxes:
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            
            class_name = self.model.names[cls_id]
            
            # --- VISION DEBUGGER ---
            if conf > 0.15 and class_name != "person":
                print(f"[DEBUG-VISION] Model sees: {class_name} (Class {cls_id}) at {conf:.2f} confidence")
            # -----------------------
            
            if cls_id == 0 and conf >= 0.30: 
                # Person detected
                people_boxes.append([x1, y1, x2, y2])
                cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), (255, 100, 0), 2) 
                
            elif cls_id in self.threat_classes and conf >= self.confidence_threshold: 
                # Potential Weapon detected
                weapon_name = self.threat_classes[cls_id]
                weapon_boxes.append({
                    "name": weapon_name,
                    "conf": conf,
                    "coords": [x1, y1, x2, y2]
                })

        # 2. Spatial Overlap Logic: Is the weapon on a person?
        for weapon in weapon_boxes:
            wx1, wy1, wx2, wy2 = weapon["coords"]
            weapon_center_x = (wx1 + wx2) / 2
            weapon_center_y = (wy1 + wy2) / 2
            
            is_held_by_person = False
            
            for px1, py1, px2, py2 in people_boxes:
                # Check if the center of the weapon is inside the person's bounding box
                if px1 <= weapon_center_x <= px2 and py1 <= weapon_center_y <= py2:
                    is_held_by_person = True
                    break
            
            if is_held_by_person:
                # We have a confirmed armed threat. Trigger the swarm.
                threat_detected = True
                
                # Draw aggressive red box
                cv2.rectangle(annotated_frame, (wx1, wy1), (wx2, wy2), (0, 0, 255), 3)
                cv2.putText(annotated_frame, f"ARMED: {weapon['name'].upper()} {weapon['conf']:.2f}", 
                            (wx1, wy1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                
                # Append to the LIST
                payload_data.append({
                    "threat_type": f"Armed Individual ({weapon['name']})",
                    "confidence": round(weapon['conf'], 2),
                    "bbox": weapon["coords"]
                })
            else:
                # Weapon is detected, but not on a person (draw yellow, do not alert)
                cv2.rectangle(annotated_frame, (wx1, wy1), (wx2, wy2), (0, 255, 255), 2)

        return threat_detected, annotated_frame, payload_data