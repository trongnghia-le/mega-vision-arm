from ultralytics import YOLO
import cv2
import time
import os

MODEL_DIR = r"C:\Users\ASUS\Downloads\best_openvino_model"
IMGSZ = 640       
CONF_THRES = 0.7  
try:
    print(f"Đang tải mô hình OpenVINO từ: {MODEL_DIR}")
 
    model = YOLO(MODEL_DIR, task='detect') 
except Exception as e:
    print(f"LỖI TẢI OPEN VINO. Vui lòng kiểm tra lại đường dẫn và cài đặt thư viện. Lỗi: {e}")
    exit()

cap = cv2.VideoCapture(0) 
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

prev_time = time.time()

print(f"Bắt đầu nhận diện ở IMGSZ={IMGSZ}...")

while True:
    ret, frame = cap.read()
    if not ret:
        print("Không thể đọc khung hình từ Camera.")
        break
    results = model.predict(
        frame, 
        imgsz=IMGSZ, 
        conf=CONF_THRES, 
        # device='cpu' # Mặc định là CPU, không cần thêm nếu chỉ có CPU
        verbose=False, 
        stream=False 
    )
    annotated_frame = results[0].plot()

    curr_time = time.time()
    fps = 1 / (curr_time - prev_time)
    prev_time = curr_time
    info_text = f"FPS: {fps:.1f} | Model: Nano | IMGSZ: {IMGSZ}"
    cv2.putText(annotated_frame, info_text, (20, 30), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    cv2.imshow("YOLOv8 Nano OpenVINO (CPU Optimized)", annotated_frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
cap.release()
cv2.destroyAllWindows()