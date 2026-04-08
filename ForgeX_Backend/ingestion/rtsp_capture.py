import cv2
import time
import queue
import threading

class VideoIngestor:
    def __init__(self, source_path, target_fps=1):
        self.source_path = source_path
        self.target_fps = target_fps
        self.frame_queue = queue.Queue(maxsize=5) # Small buffer to drop old frames
        self.stopped = False

    def start(self):
        """Starts the thread to read frames from the video source."""
        print(f"[INGESTION] Connecting to stream: {self.source_path}")
        t = threading.Thread(target=self._update, args=())
        t.daemon = True
        t.start()
        return self

    def _update(self):
        cap = cv2.VideoCapture(self.source_path)
        if not cap.isOpened():
            print("[ERROR] Could not open video source.")
            self.stop()
            return

        frame_delay = 1.0 / self.target_fps
        last_read_time = time.time()

        while not self.stopped:
            ret, frame = cap.read()
            if not ret:
                print("[INGESTION] End of stream. Looping for demo purposes...")
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0) # Loop the video for the demo
                continue

            current_time = time.time()
            if (current_time - last_read_time) >= frame_delay:
                # If queue is full, drop the oldest frame to keep feed real-time
                if self.frame_queue.full():
                    try:
                        self.frame_queue.get_nowait()
                    except queue.Empty:
                        pass
                
                self.frame_queue.put(frame)
                last_read_time = current_time

        cap.release()

    def read(self):
        """Returns the latest sampled frame."""
        try:
            return self.frame_queue.get(timeout=1)
        except queue.Empty:
            return None

    def stop(self):
        self.stopped = True