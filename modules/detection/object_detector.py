import cv2
import numpy as np
import onnxruntime as ort
import logging

logger = logging.getLogger(__name__)

class ObjectDetector:
    def __init__(self, model_path, config_manager=None):
        logger.info(f"Initializing ObjectDetector with model {model_path}")
        self.session = ort.InferenceSession(model_path, providers=['CPUExecutionProvider'])
        
        # Get model info
        self.input_name = self.session.get_inputs()[0].name
        input_shape = self.session.get_inputs()[0].shape
        self.input_height = input_shape[2] if isinstance(input_shape[2], int) else 640
        self.input_width = input_shape[3] if isinstance(input_shape[3], int) else 640
        
        self.output_name = self.session.get_outputs()[0].name
        
        if config_manager and config_manager.get('detection'):
            self.conf_thres = config_manager.get('detection').get('confidence_threshold', 0.5)
            self.nms_thres = config_manager.get('detection').get('nms_threshold', 0.4)
            self.target_classes = config_manager.get('detection').get('target_classes', [])
        else:
            self.conf_thres = 0.5
            self.nms_thres = 0.4
            self.target_classes = []
            
    def detect(self, frame):
        # Preprocess
        original_h, original_w = frame.shape[:2]
        
        # Resize to ONNX model input dimensions
        image = cv2.resize(frame, (self.input_width, self.input_height))
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Normalize
        image = image.astype(np.float32) / 255.0
        
        # Change format from HWC to CHW
        image = np.transpose(image, (2, 0, 1))
        
        # Add batch dimension -> BCHW
        image = np.expand_dims(image, axis=0)
        
        # Inference
        outputs = self.session.run([self.output_name], {self.input_name: image})
        # YOLOv8 ONNX output shape is generally [1, 84, 8400]
        predictions = np.squeeze(outputs[0])
        predictions = predictions.T # Now [8400, 84]
        
        boxes = []
        scores = []
        class_ids = []
        
        x_factor = original_w / self.input_width
        y_factor = original_h / self.input_height
        
        for row in predictions:
            classes_scores = row[4:]
            max_score = np.max(classes_scores)
            class_id = np.argmax(classes_scores)
            
            # Use specific target classes if defined
            if self.target_classes and class_id not in self.target_classes:
                continue
                
            if max_score > self.conf_thres:
                cx, cy, w, h = row[0], row[1], row[2], row[3]
                left = int((cx - w / 2) * x_factor)
                top = int((cy - h / 2) * y_factor)
                width = int(w * x_factor)
                height = int(h * y_factor)
                
                boxes.append([left, top, width, height])
                scores.append(float(max_score))
                class_ids.append(int(class_id))
                
        # Apply NMS
        indices = cv2.dnn.NMSBoxes(boxes, scores, self.conf_thres, self.nms_thres)
        
        results = []
        if len(indices) > 0:
            for i in indices.flatten():
                results.append({
                    'box': boxes[i],
                    'score': scores[i],
                    'class_id': class_ids[i]
                })
                
        return results
