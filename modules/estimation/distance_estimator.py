import logging

logger = logging.getLogger(__name__)

class DistanceEstimator:
    def __init__(self, config_manager=None):
        if config_manager and config_manager.get('camera'):
            self.resolution = config_manager.get('camera').get('resolution', [640, 480])
        else:
            self.resolution = [640, 480]
            
        self.frame_width = self.resolution[0]
        self.frame_height = self.resolution[1]
        
    def estimate(self, detection_results):
        """
        Calculates a heuristic distance based on bounding box height 
        and relative pos (left/center/right).
        """
        augmented = []
        for det in detection_results:
            box = det['box']
            x, y, w, h = box
            
            # Simple heuristic: bigger object = closer.
            height_ratio = h / self.frame_height
            if height_ratio > 0:
                distance_m = 1.0 / height_ratio 
            else:
                distance_m = -1.0
                
            cx = x + w / 2
            if cx < self.frame_width * 0.33:
                pos = "left"
            elif cx > self.frame_width * 0.66:
                pos = "right"
            else:
                pos = "center"
                
            det['distance'] = round(distance_m, 1)
            det['position'] = pos
            augmented.append(det)
        return augmented
