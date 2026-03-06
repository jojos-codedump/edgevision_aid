import time
import logging

logger = logging.getLogger(__name__)

class AlertManager:
    def __init__(self, tts_engine, config_manager=None):
        self.tts = tts_engine
        
        if config_manager and config_manager.get('alerts'):
            self.cooldown = config_manager.get('alerts').get('cooldown_seconds', 5.0)
        else:
            self.cooldown = 5.0
            
        self.class_names = {
            0: "person",
            1: "bicycle",
            2: "car",
            3: "motorcycle",
            5: "bus",
            7: "truck",
            9: "traffic light",
            10: "fire hydrant",
            11: "stop sign",
        }
            
        self.last_alert_times = {}
        
    def process_detections(self, detections):
        for det in detections:
            class_id = det['class_id']
            distance = det.get('distance', -1.0)
            position = det.get('position', 'ahead')
            
            now = time.time()
            last_time = self.last_alert_times.get(class_id, 0.0)
            
            if (now - last_time) > self.cooldown:
                self.last_alert_times[class_id] = now
                
                name = self.class_names.get(class_id, f"object {class_id}")
                dist_str = f"at {distance} meters" if distance > 0 else "detected"
                
                phrase = f"{name} {position} {dist_str}"
                logger.info(f"Issuing alert: {phrase}")
                self.tts.say(phrase)
