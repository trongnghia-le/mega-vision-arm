from ultralytics import YOLO
import cv2
import numpy as np
import time
from collections import deque
class YOLODetector:
    def __init__(self, model_path, conf_thres=0.45, imgsz=640):
        print(f"[INFO] Loading YOLO model: {model_path}")
        self.model = YOLO(model_path, task='detect') 
        self.conf_thres = conf_thres
        self.imgsz = imgsz
       
    def detect_raw(self, frame):
        """
        Trả về dữ liệu thô từ Model + ByteTrack (Mặc định).
        """
        results = self.model.track(
            frame, 
            imgsz=self.imgsz, 
            conf=self.conf_thres, 
            persist=True, 
            tracker="bytetrack.yaml", 
            verbose=False
        )
        
        detections = []
        annotated_frame = results[0].plot()

        if results[0].boxes.id is not None:
            boxes = results[0].boxes.xyxy.cpu().numpy()
            ids = results[0].boxes.id.cpu().numpy().astype(int)
            clss = results[0].boxes.cls.cpu().numpy().astype(int)
            confs = results[0].boxes.conf.cpu().numpy()
            names = results[0].names

            for box, obj_id, cls_id, conf in zip(boxes, ids, clss, confs):
                x1, y1, x2, y2 = map(int, box)
                cx = int((x1 + x2) / 2)
                cy = int((y1 + y2) / 2)
                
                detections.append({
                    "id": obj_id,
                    "class": names[cls_id],
                    "box": [x1, y1, x2, y2],
                    "center": (cx, cy),
                    "conf": conf
                })
                
        return detections, annotated_frame
class SmoothTracker:
    def __init__(self, target_id=None, max_missing_time=1.0):
        self.target_id = target_id
        self.history = deque(maxlen=5) 
        self.last_valid_pos = None     
        self.last_seen_time = 0        
        self.max_missing_time = max_missing_time 

    def update(self, detections):
        current_time = time.time()
        found = False
        current_obj = None

        # Logic tìm lại vật cũ
        if self.target_id is not None:
            for det in detections:
                if det['id'] == self.target_id:
                    current_obj = det
                    found = True
                    break
        
        # Logic chọn vật mới
        elif len(detections) > 0:
            current_obj = detections[0]
            self.target_id = current_obj['id']
            self.history.clear()
            found = True

        if found and current_obj:
            raw_cx, raw_cy = current_obj['center']
            self.history.append((raw_cx, raw_cy))
            self.last_seen_time = current_time
            
            # Smoothing
            avg = np.mean(self.history, axis=0)
            self.last_valid_pos = (int(avg[0]), int(avg[1]))
            return self.last_valid_pos, "tracking"
        
        else:
            # Ghost detection (Giữ tín hiệu khi mất tạm thời)
            if self.last_valid_pos is not None:
                elapsed = current_time - self.last_seen_time
                if elapsed < self.max_missing_time:
                    return self.last_valid_pos, "ghost"
                else:
                    self.target_id = None
                    self.history.clear()
                    return None, "lost"
            return None, "searching"