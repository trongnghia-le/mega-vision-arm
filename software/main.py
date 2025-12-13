# software/main.py

import cv2
import time
from utils.config_loader import CameraConfig
from utils.detector import YOLODetector

# --- CẤU HÌNH ---
MODEL_PATH = r"C:\Users\ASUS\Desktop\arm-robot-controller\models\best_openvino_model"
CONFIG_FILE = "camera_config.json"

def main():
    # 1. Load các module từ utils
    try:
        # Load thông số Camera (để sau này tính toán mm)
        cam_config = CameraConfig(CONFIG_FILE)
        mtx, dist = cam_config.get_calibration_data()
        
        # Load AI Detector
        detector = YOLODetector(MODEL_PATH, conf_thres=0.7)
        
    except Exception as e:
        print(f"Khởi tạo thất bại: {e}")
        return

    # 2. Mở Camera
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    prev_time = time.time()
    print("Hệ thống bắt đầu chạy...")

    while True:
        ret, frame = cap.read()
        if not ret: break

        # --- BƯỚC A: Xử lý hình ảnh (AI Detection) ---
        # Gọi hàm detect từ class vừa tạo
        detections, debug_frame = detector.detect(frame)
        
        # --- BƯỚC B: Xử lý logic Robot ---
        if detections:
            # Giả sử lấy vật thể có độ tin cậy cao nhất
            best_obj = detections[0] 
            cx, cy = best_obj["center"]
            label = best_obj["class"]
            
            # Vẽ tâm lên màn hình để dễ nhìn
            cv2.circle(debug_frame, (cx, cy), 5, (0, 0, 255), -1)
            text_coord = f"{label}: {cx}, {cy} px"
            cv2.putText(debug_frame, text_coord, (cx + 10, cy), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)
            
            # [TODO]: TẠI ĐÂY SẼ GỌI HÀM CHUYỂN ĐỔI PIXEL -> MM
            # real_x, real_y = pixel_to_world(cx, cy, mtx, ...)
            # send_to_arduino(real_x, real_y)

        # --- BƯỚC C: Hiển thị FPS ---
        curr_time = time.time()
        fps = 1 / (curr_time - prev_time)
        prev_time = curr_time
        cv2.putText(debug_frame, f"FPS: {fps:.1f}", (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        cv2.imshow("Robot Vision System", debug_frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()