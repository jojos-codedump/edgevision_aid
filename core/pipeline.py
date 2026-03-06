import time
import logging
import threading
import cv2

logger = logging.getLogger(__name__)

class Pipeline:
    def __init__(self, capture, detector, estimator, alert_manager, power_monitor, config_manager=None):
        self.capture = capture
        self.detector = detector
        self.estimator = estimator
        self.alert_manager = alert_manager
        self.power_monitor = power_monitor
        self.running = False
        self.thread = None
        
    def _worker(self):
        logger.info("Starting CV Pipeline worker")
        try:
            self.capture.start()
        except Exception as e:
            logger.error(f"Failed to start camera capture: {e}")
            return
        
        while self.running:
            frame = self.capture.get_frame()
            if frame is None:
                time.sleep(0.01)
                continue
                
            # 1. Detect
            detections = self.detector.detect(frame)
            
            # 2. Estimate Distance
            if detections:
                detections = self.estimator.estimate(detections)
                
            # 3. Alert
            if detections:
                self.alert_manager.process_detections(detections)
                
            # 4. Visualization & GUI
            for det in detections:
                x, y, w, h = det['box']
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                
                dist = det.get('distance', -1.0)
                pos = det.get('position', 'unknown')
                class_id = det.get('class_id', 'obj')
                
                label = f"ID:{class_id} {pos} {dist}m"
                cv2.putText(frame, label, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                
            cv2.imshow("EdgeVision Aid (Press 'q' to quit)", frame)
            
            # 1ms delay to process GUI events
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                logger.info("Quit requested via GUI")
                break
            
            time.sleep(0.01)
            
        cv2.destroyAllWindows()
        self.capture.stop()
        logger.info("CV Pipeline worker stopped")
        
    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self._worker, daemon=True)
        self.thread.start()
        
    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=2.0)
