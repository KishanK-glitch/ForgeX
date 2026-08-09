# ForgeX: Real-Time CCTV Weapon Detection

An intelligent computer vision pipeline designed to ingest live RTSP camera streams and detect weapons in real-time. Built to bypass the latency of cloud inference, this system runs locally utilizing OpenCV's Deep Neural Network (DNN) module, ensuring rapid threat detection for edge-deployed security systems.

## ⚙️ Core Architecture

* **Stream Ingestion:** Handles continuous RTSP video feeds from IP cameras, utilizing efficient frame buffering to prevent memory overflow and stream desynchronization.
* **Inference Engine:** Leverages a fine-tuned object detection model (e.g., YOLO/ResNet) loaded entirely through `cv2.dnn` for high-speed CPU/Edge processing.
* **Alert Logic:** Implements confidence thresholding and frame-persistence checks to minimize false positives before triggering a detection event.

## 🛠️ Tech Stack
* **Language:** Python 3.10+
* **Computer Vision:** OpenCV (`cv2`)
* **Model Architecture:** [Insert your specific model here, e.g., YOLOv8 / MobileNet SSD]
* **Stream Protocol:** RTSP / HTTP Video Streams

## 🚀 Installation & Setup

### 1. Clone the Repository
```bash
git clone [https://github.com/KishanK-glitch/ForgeX.git](https://github.com/KishanK-glitch/ForgeX.git)
cd ForgeX
2. Create a Virtual Environment
Bash
python -m venv venv
source venv/bin/activate  # On Windows use: venv\Scripts\activate
3. Install Dependencies
Bash
pip install -r requirements.txt
4. Model Weights
Note: Due to GitHub file size limits, the model weights are not included in this repository.

Download the pre-trained weights from [Insert Link to your Google Drive / HuggingFace / Model Source].

Place the .weights and .cfg (or .onnx) files in the /models directory.

🖥️ Usage
Run the main detection script, passing your RTSP stream URL or a local video file as an argument.

Bash
# Run with a live CCTV RTSP stream
python main.py --source "rtsp://username:password@camera_ip:port/stream"

# Run with a local test video
python main.py --source "data/test_footage.mp4"

⚠️ Challenges & Optimizations
Frame Dropping: Processing every single frame of a 30fps 1080p stream causes severe pipeline lag. Optimized the system to process every nth frame while maintaining visual tracking to ensure real-time performance without hardware bottlenecking.
