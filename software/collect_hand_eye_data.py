import cv2
import cv2.aruco as aruco
import numpy as np
import json
from utils.config_loader import CameraConfig
from utils.robot_serial import RobotController

# --- CẤU HÌNH ---
ARUCO_DICT_TYPE = aruco.DICT_6X6_250
SQUARE_LENGTH = 0.035 
MARKER_LENGTH = 0.021 

def collect_data():
    # 1. Load Config Camera
    cam_conf = CameraConfig()
    mtx, dist = cam_conf.get_calibration_data()
    
    # 2. Kết nối Robot
    robot = RobotController(port="COM3") # Sửa lại cổng COM

    # 3. Setup Aruco
    dictionary = aruco.getPredefinedDictionary(ARUCO_DICT_TYPE)
    board = aruco.CharucoBoard((5, 7), SQUARE_LENGTH, MARKER_LENGTH, dictionary)
    detector = aruco.CharucoDetector(board)

    cap = cv2.VideoCapture(0)
    
    # Lưu dữ liệu
    robot_poses = []   # Vị trí tay máy (từ Arduino)
    camera_poses = []  # Vị trí tấm bảng (từ Camera)

    print("=== HƯỚNG DẪN ===")
    print("1. Dùng phần mềm gửi G-code hoặc tay cầm để di chuyển robot.")
    print("2. Đảm bảo Camera nhìn thấy rõ bảng ChArUco.")
    print("3. Nhấn 's' để lưu mẫu hiện tại.")
    print("4. Nhấn 'q' để kết thúc và lưu file.")

    while True:
        ret, frame = cap.read()
        if not ret: break
        
        frame_copy = frame.copy()
        
        # Detect Pose của Bảng
        charuco_corners, charuco_ids, _, _ = detector.detectBoard(frame)
        
        valid_pose = False
        rvec, tvec = None, None

        if charuco_corners is not None and len(charuco_corners) > 0:
            aruco.drawDetectedCornersCharuco(frame_copy, charuco_corners, charuco_ids)
            # Tính Pose (Vị trí bảng so với Cam)
            valid, rvec, tvec = aruco.estimatePoseCharucoBoard(
                charuco_corners, charuco_ids, board, mtx, dist, None, None
            )
            if valid:
                cv2.drawFrameAxes(frame_copy, mtx, dist, rvec, tvec, 0.1)
                valid_pose = True

        cv2.putText(frame_copy, f"Mau da luu: {len(robot_poses)}", (10, 30), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        
        cv2.imshow("Hand-Eye Data Collection", frame_copy)
        key = cv2.waitKey(1) & 0xFF

        if key == ord('s'):
            if valid_pose:
                # 1. Hỏi Arduino vị trí hiện tại
                # LƯU Ý: Bạn phải nhập tay hoặc parse đúng chuỗi trả về từ Arduino
                # Ở đây mình giả lập nhập tay để bạn dễ hình dung trước
                print("\nNhập tọa độ Robot hiện tại (nhìn trên màn hình điều khiển):")
                rx = float(input("X: "))
                ry = float(input("Y: "))
                rz = float(input("Z: "))
                # Nếu robot có xoay gripper (trục A/G) thì nhập thêm
                
                # Lưu Rvec, Tvec của Camera
                camera_poses.append({"rvec": rvec.tolist(), "tvec": tvec.tolist()})
                
                # Lưu Pose Robot (Quy đổi ra Rotation Matrix và Translation Vector sau này)
                robot_poses.append([rx, ry, rz]) 
                print("-> Đã lưu mẫu!")
            else:
                print("(!) Không nhìn thấy bảng ChArUco!")

        elif key == ord('q'):
            # Lưu ra file JSON để bước sau tính toán
            with open("config/hand_eye_data.json", "w") as f:
                json.dump({"robot": robot_poses, "camera": camera_poses}, f)
            print("Đã lưu dữ liệu vào config/hand_eye_data.json")
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    collect_data()