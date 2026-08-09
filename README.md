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
