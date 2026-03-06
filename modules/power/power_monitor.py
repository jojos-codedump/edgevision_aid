import psutil
import time
import threading
import logging

logger = logging.getLogger(__name__)

class PowerMonitor:
    def __init__(self, tts_engine, config_manager=None):
        self.tts = tts_engine
        if config_manager and config_manager.get('power'):
            self.warning_threshold = config_manager.get('power').get('warning_threshold_pct', 15.0)
        else:
            self.warning_threshold = 15.0
            
        self.running = False
        self.thread = None
        self.has_warned = False
        
    def _worker(self):
        while self.running:
            battery = psutil.sensors_battery()
            if battery:
                pct = battery.percent
                is_plugged = battery.power_plugged
                
                if not is_plugged and pct <= self.warning_threshold and not self.has_warned:
                    logger.warning(f"Battery low: {pct}%")
                    self.tts.say(f"Warning: Battery level is critical at {int(pct)} percent.")
                    self.has_warned = True
                    
                if is_plugged and self.has_warned:
                    self.has_warned = False
                    
            time.sleep(30)
            
    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self._worker, daemon=True)
        self.thread.start()
        logger.info("Power Monitor started")
        
    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=2.0)
        logger.info("Power Monitor stopped")
