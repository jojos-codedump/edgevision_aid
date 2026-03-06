# EdgeVision Aid

EdgeVision Aid is a computer vision-guided accessibility tool designed for blind or visually impaired users. It runs fully offline on an edge device (or locally on a Windows PC) using a standard webcam and speakers/headset, providing spoken guidance about the user's surroundings.

## Overview
The system captures raw video frames via the webcam, processes them through an offline object detection model (ONNX format), estimates the monocular distance to detected objects, and announces alerts using text-to-speech (TTS).

## Setup (Windows)

1. **Python Environment**
   Ensure Python 3.9+ is installed. Create and activate a virtual environment:
   ```cmd
   python -m venv venv
   venv\Scripts\activate
   ```

2. **Dependencies**
   Install the required Python packages:
   ```cmd
   pip install -r requirements.txt
   ```

3. **ONNX Model**
   You must place your target `.onnx` model (e.g., a YOLOv8n export) into the following directory:
   `modules/detection/models/`
   
   Update `config.yaml` as necessary so `target_classes` match your model's classification indices.

## Configuration
Application parameters (camera resolution, FPS, TTS speed/volume, detection thresholds, log rotation settings) are managed via `config.yaml`.

## Usage
Run the main script to start the vision pipeline:
```cmd
python main.py
```
Press `q` on the debug window (if displayed natively by OpenCV) to quit, or interrupt the terminal (Ctrl+C).
