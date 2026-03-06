import pyttsx3
import threading
import queue
import logging
import time

logger = logging.getLogger(__name__)

class TTSEngine:
    def __init__(self, config_manager=None):
        if config_manager and config_manager.get('alerts'):
            self.rate = config_manager.get('alerts').get('tts_rate', 150)
            self.volume = config_manager.get('alerts').get('tts_volume', 1.0)
        else:
            self.rate = 150
            self.volume = 1.0
            
        self.message_queue = queue.Queue()
        self.running = False
        self.thread = None
        
    def _worker(self):
        try:
            # Initialize SAPI5 engine in thread
            engine = pyttsx3.init()
            engine.setProperty('rate', self.rate)
            engine.setProperty('volume', self.volume)
        except Exception as e:
            logger.error(f"Failed to initialize TTS Engine: {e}")
            return
            
        while self.running:
            try:
                msg = self.message_queue.get(timeout=0.1)
                logger.debug(f"TTS Speaking: {msg}")
                engine.say(msg)
                engine.runAndWait()
            except queue.Empty:
                pass
            except Exception as e:
                logger.error(f"TTS Engine error during speech: {e}")
                time.sleep(1)
                
    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self._worker, daemon=True)
        self.thread.start()
        logger.info("TTS Engine started")
        
    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=2.0)
        logger.info("TTS Engine stopped")
        
    def say(self, message):
        """Non-blocking call to add a message to the TTS queue."""
        if self.running:
            self.message_queue.put(message)
