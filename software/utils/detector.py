from ultralytics import YOLO
import cv2
import numpy as np

class YOLODetector:
    def __init__(self, model_path, conf_thres=0.7, imgsz=640):
        print(f"[INFO] Loading YOLO model from: {model_path}")
        try:
            # Task='detect' là bắt buộc cho OpenVINO/ONNX trong các bản mới
            self.model = YOLO(model_path, task='detect') 
            self.conf_thres = conf_thres
            self.imgsz = imgsz
        except Exception as e:
            print(f"[ERROR] Cannot load model: {e}")
            raise

    def detect(self, frame):
        results = self.model.predict(
            frame, 
            imgsz=self.imgsz, 
            conf=self.conf_thres, 
            verbose=False,
            stream=False
        )
        
        # Lấy frame đã vẽ sẵn bounding box (để debug hiển thị)
        annotated_frame = results[0].plot()
        
        # Trích xuất dữ liệu thô để Robot sử dụng (Quan trọng!)
        detections = []
        for box in results[0].boxes:
            # Lấy tọa độ hộp (x1, y1, x2, y2)
            x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
            conf = float(box.conf[0])
            cls_id = int(box.cls[0])
            class_name = results[0].names[cls_id]
            
            # TÍNH TÂM VẬT THỂ (Robot cần cái này để gắp)
            cx = int((x1 + x2) / 2)
            cy = int((y1 + y2) / 2)
            
            detections.append({
                "class": class_name,
                "confidence": conf,
                "box": [x1, y1, x2, y2],
                "center": (cx, cy) # Trả về tâm (u, v)
            })
            
        return detections, annotated_frame