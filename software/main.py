import cv2
import numpy as np
import time
import sys
import os

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)

sys.path.append(CURRENT_DIR)

from utils.config_loader import CameraConfig
from utils.detector import YOLODetector, SmoothTracker

MODEL_REL_PATH = os.path.join(PROJECT_ROOT, "models", "yolov8_v2", "best_openvino_model")

FIXED_Z_HEIGHT = 300.0 

def pixel_to_world(u, v, z, mtx):
    fx, fy = mtx[0, 0], mtx[1, 1]
    cx, cy = mtx[0, 2], mtx[1, 2]
    x_mm = (u - cx) * z / fx
    y_mm = (v - cy) * z / fy
    return x_mm, y_mm

def main():
    print("=== STARTING ROBOT VISION SYSTEM ===")
    if not os.path.exists(MODEL_REL_PATH):
        print(f"[LỖI] Không tìm thấy folder model tại: {MODEL_REL_PATH}")
        print("Hãy kiểm tra lại tên folder trong main.py")
        return
    try:
        cam_conf = CameraConfig()
        mtx, dist = cam_conf.get_calibration_data()
    except Exception as e:
        print(f"[LỖI CRITICAL] {e}")
        return

    try:
        detector = YOLODetector(model_path=MODEL_REL_PATH, conf_thres=0.45)
        tracker = SmoothTracker(max_missing_time=1.0)
        print("[OK] Model & Tracker Loaded.")
    except Exception as e:
        print(f"[LỖI CRITICAL] Không load được Model: {e}")
        return

    cap = cv2.VideoCapture(0)
    cap.set(3, 1280)
    cap.set(4, 720)
    
    if not cap.isOpened():
        print("[LỖI] Không mở được Camera.")
        return

    print("-> System Ready. Press 'q' to exit.")

    while True:
        ret, frame = cap.read()
        if not ret: break
        h, w = frame.shape[:2]
        new_camera_mtx, roi = cv2.getOptimalNewCameraMatrix(mtx, dist, (w,h), 1, (w,h))
        process_frame = frame 
        raw_detections, debug_frame = detector.detect_raw(process_frame)
        target_pos, status = tracker.update(raw_detections)
        if target_pos is not None:
            px, py = target_pos
            real_x, real_y = pixel_to_world(px, py, FIXED_Z_HEIGHT, mtx)
            color = (0, 255, 0) if status == "tracking" else (0, 255, 255)
            st_text = "LOCKED" if status == "tracking" else "GHOST"
            cv2.circle(debug_frame, (px, py), 8, color, -1)
            cv2.putText(debug_frame, st_text, (px+10, py), 0, 0.6, color, 2)
            cv2.putText(debug_frame, f"X{real_x:.1f} Y{real_y:.1f} mm", (20, 50), 0, 1, (0, 255, 0), 2)
        else:
            cv2.putText(debug_frame, "SEARCHING...", (20, 50), 0, 1, (0, 0, 255), 2)
        show_frame = cv2.resize(debug_frame, (960, 540))
        cv2.imshow("Robot Vision", show_frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()