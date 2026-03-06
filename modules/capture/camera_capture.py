import cv2
import logging

logger = logging.getLogger(__name__)

class CameraCapture:
    def __init__(self, config_manager=None):
        self.camera_index = 0
        self.use_dshow = True
        if config_manager and config_manager.get('camera'):
            self.camera_index = config_manager.get('camera').get('index', 0)
            self.use_dshow = config_manager.get('camera').get('use_dshow', True)
            self.resolution = config_manager.get('camera').get('resolution', [640, 480])
            self.fps = config_manager.get('camera').get('fps', 30)
        else:
            self.resolution = [640, 480]
            self.fps = 30
            
        self.cap = None
        
    def start(self):
        logger.info(f"Starting camera index {self.camera_index} (DSHOW={self.use_dshow}) with resolution {self.resolution} at {self.fps} FPS")
        
        if self.use_dshow:
            self.cap = cv2.VideoCapture(self.camera_index, cv2.CAP_DSHOW)
        else:
            self.cap = cv2.VideoCapture(self.camera_index)
            
        if not self.cap.isOpened():
            logger.error(f"Failed to open camera index {self.camera_index}. Trying alternatives...")
            # Fallback to index 0/1 without DSHOW if it failed
            for fallback_idx in [0, 1, 2]:
                logger.info(f"Trying fallback camera index {fallback_idx}")
                self.cap = cv2.VideoCapture(fallback_idx)
                if self.cap.isOpened():
                    self.camera_index = fallback_idx
                    logger.info(f"Successfully opened fallback camera {fallback_idx}")
                    break
                    
        if not self.cap.isOpened():
            raise RuntimeError("Camera could not be opened on any standard index")
            
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.resolution[0])
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.resolution[1])
        self.cap.set(cv2.CAP_PROP_FPS, self.fps)
        
    def get_frame(self):
        if not self.cap or not self.cap.isOpened():
            return None
        ret, frame = self.cap.read()
        if not ret:
            logger.warning("Failed to grab frame")
            return None
        return frame
        
    def stop(self):
        if self.cap:
            self.cap.release()
            logger.info("Camera released")
