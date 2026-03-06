import time
import logging
import sys
from logging_utils.logger import setup_logger
from modules.config.config_manager import ConfigManager
from modules.capture.camera_capture import CameraCapture
from modules.detection.object_detector import ObjectDetector
from modules.estimation.distance_estimator import DistanceEstimator
from modules.alerts.tts_engine import TTSEngine
from modules.alerts.alert_manager import AlertManager
from modules.power.power_monitor import PowerMonitor
from core.pipeline import Pipeline

def main():
    logger = setup_logger(__name__, "logs")
    logger.info("Initializing EdgeVision Aid...")
    
    # 1. Load config
    config = ConfigManager()
    
    # 2. Initialize Perception modules
    capture = CameraCapture(config)
    detector = ObjectDetector(r"modules/detection/models/yolov8n.onnx", config)
    estimator = DistanceEstimator(config)
    
    # 3. Initialize Notification modules
    tts = TTSEngine(config)
    alert_manager = AlertManager(tts, config)
    power_monitor = PowerMonitor(tts, config)
    
    # Start background components
    tts.start()
    power_monitor.start()
    
    # 4. Initialize and start Pipeline
    pipeline = Pipeline(capture, detector, estimator, alert_manager, power_monitor, config)
    pipeline.start()
    
    try:
        logger.info("EdgeVision Aid is running. Press Ctrl+C to stop.")
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Shutdown requested by user.")
    finally:
        pipeline.stop()
        power_monitor.stop()
        tts.stop()
        logger.info("Shutdown complete.")

if __name__ == "__main__":
    main()
