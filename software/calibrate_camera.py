import numpy as np
import cv2
import cv2.aruco as aruco
import sys

SQUARES_X = 5     
SQUARES_Y = 7     
SQUARE_LENGTH = 0.035
MARKER_LENGTH = 0.021 

ARUCO_DICT_TYPE = aruco.DICT_6X6_250 

def calibrate_camera_robust():
    dictionary = aruco.getPredefinedDictionary(ARUCO_DICT_TYPE)
    try:
        board = aruco.CharucoBoard((SQUARES_X, SQUARES_Y), SQUARE_LENGTH, MARKER_LENGTH, dictionary)
        detector = aruco.CharucoDetector(board)
    except AttributeError:
        board = aruco.CharucoBoard_create(SQUARES_X, SQUARES_Y, SQUARE_LENGTH, MARKER_LENGTH, dictionary)
        detector = None 

    cap = cv2.VideoCapture(0) 
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    print("2. Nhấn 'c' để chụp mẫu (Cần > 15 mẫu).")
    print("3. Nhấn 'k' để bắt đầu tính toán.")
    print("4. Nhấn 'q' để thoát.")

    all_charuco_corners = [] 
    all_obj_points = []     
    
    while True:
        ret, frame = cap.read()
        if not ret: break
        
        frame_copy = frame.copy()
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        if detector: 
            charuco_corners, charuco_ids, _, _ = detector.detectBoard(frame)
        else:
            corners, ids, _ = aruco.detectMarkers(gray, dictionary)
            if len(corners) > 0:
                _, charuco_corners, charuco_ids = aruco.interpolateCornersCharuco(corners, ids, gray, board)
            else:
                charuco_corners = None

        if charuco_corners is not None and len(charuco_corners) > 0:
            aruco.drawDetectedCornersCharuco(frame_copy, charuco_corners, charuco_ids, (0, 255, 0))
            cv2.putText(frame_copy, f"Mau: {len(all_charuco_corners)}", (20, 40), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

        cv2.imshow('Calibration Step', frame_copy)
        key = cv2.waitKey(1) & 0xFF

        if key == ord('c'):
            if charuco_corners is not None and len(charuco_corners) > 6:
                print(f"-> Đã lấy mẫu thứ {len(all_charuco_corners) + 1}")
                all_charuco_corners.append(charuco_corners)
                board_corners = board.getChessboardCorners() 
                obj_pts = board_corners[charuco_ids[:, 0]]
                all_obj_points.append(obj_pts)
                
            else:
                print("(!) Hình ảnh không rõ, cần ít nhất 6 góc.")
        elif key == ord('k'):
            if len(all_charuco_corners) < 15:
                print("(!) Chưa đủ mẫu! Hãy chụp ít nhất 15 tấm.")
                continue
            print("\nĐang tính toán bằng cv2.calibrateCamera chuẩn...")
            try:
                img_size = frame.shape[:2][::-1]
                ret, mtx, dist, rvecs, tvecs = cv2.calibrateCamera(
                    all_obj_points, all_charuco_corners, img_size, None, None
                )
                print("\n" + "="*40)
                print(f"KẾT QUẢ CALIBRATION (Sai số RMS: {ret:.4f})")
                print("="*40)
                print("1. CAMERA MATRIX (mtx):")
                print(np.array_repr(mtx))
                print("\n2. DISTORTION COEFFS (dist):")
                print(np.array_repr(dist))
                print("="*40 + "\n")

                break
                
            except Exception as e:
                print("Lỗi tính toán:", e)
                import traceback
                traceback.print_exc()

        elif key == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    calibrate_camera_robust()