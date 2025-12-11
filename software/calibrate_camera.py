import numpy as np
import cv2
import json
import sys
from pathlib import Path

# PATH CONFIGURATION (NORMALIZED)
# Get the absolute path of the current script file
FILE_PATH = Path(__file__).resolve()

# Get the directory containing this script (usually the 'software' folder)
SOFTWARE_DIR = FILE_PATH.parent

# Define the absolute path where the configuration file will be saved
CONFIG_FILE_PATH = SOFTWARE_DIR / "camera_config.json"

# CAMERA CONFIGURATION
# 1. Number of inner corners (intersections) on the chessboard
# NOTE: Count these carefully (rows, columns)
CHECKERBOARD = (9, 6) 

# 2. Actual physical size of one square (in mm)
# NOTE: Measure precisely using a caliper
SQUARE_SIZE = 24.0 

# Termination criteria for the corner sub-pixel algorithm
criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)

# Prepare 3D object points (real-world coordinates) like (0,0,0), (1,0,0), (2,0,0) ...
objp = np.zeros((CHECKERBOARD[0] * CHECKERBOARD[1], 3), np.float32)
objp[:, :2] = np.mgrid[0:CHECKERBOARD[0], 0:CHECKERBOARD[1]].T.reshape(-1, 2)
objp = objp * SQUARE_SIZE  # Scale by actual square size

# Arrays to store object points and image points from all the images
objpoints = [] # 3D points in real world space
imgpoints = [] # 2D points in image plane

# Open Camera (CAP_DSHOW is often used on Windows for faster initialization)
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW) 
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640) 
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

print(f"--- RUNNING AT: {SOFTWARE_DIR} ---")
print("1. Place the chessboard in front of the camera.")
print("2. Press 'S' to capture (Need about 15-20 images).")
print("3. Press 'Q' to finish and start calculation.")

count = 0

while True:
    ret, frame = cap.read()
    if not ret: 
        print("Error: Cannot read from Camera!")
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Find the chess board corners
    ret_corners, corners = cv2.findChessboardCorners(gray, CHECKERBOARD, None)
    display_frame = frame.copy()

    # If found, add object points, image points (after refining them)
    if ret_corners:
        cv2.drawChessboardCorners(display_frame, CHECKERBOARD, corners, ret_corners)
        cv2.putText(display_frame, "Ready to Capture (Press S)", (20, 40), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    else:
        cv2.putText(display_frame, "Show Chessboard...", (20, 40), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

    cv2.putText(display_frame, f"Captured: {count}", (20, 80), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

    cv2.imshow('Camera Calibration', display_frame)
    key = cv2.waitKey(1) & 0xFF

    # Capture logic
    if key == ord('s') and ret_corners:
        # Refine corner locations to sub-pixel accuracy
        corners2 = cv2.cornerSubPix(gray, corners, (11, 11), (-1, -1), criteria)
        objpoints.append(objp)
        imgpoints.append(corners2)
        count += 1
        print(f" >> Captured image #{count}")
    
    elif key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

# --- CALCULATION AND SAVING ---
if count > 10:
    print("\nCalculating... (Please wait)")
    # Calibrate camera
    ret, mtx, dist, rvecs, tvecs = cv2.calibrateCamera(objpoints, imgpoints, gray.shape[::-1], None, None)

    print("\n--- RESULTS ---")
    print(f"Reprojection Error: {ret}")
    
    # Prepare data for JSON saving
    data = {
        "camera_matrix": mtx.tolist(),
        "dist_coeff": dist.tolist(),
        "error": ret,
        "square_size": SQUARE_SIZE, # Saved for future reference
        "img_size": (640, 480)
    }
    
    # Save to JSON using the absolute path defined earlier
    with open(CONFIG_FILE_PATH, "w") as f:
        json.dump(data, f, indent=4) # indent=4 makes the file human-readable
    
    print(f"\n[SUCCESS] Configuration saved at:\n{CONFIG_FILE_PATH}")
else:
    print("\n[FAILED] Too few images (<10). Please run again.")