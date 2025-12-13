import json
import numpy as np
import os

class CameraConfig:
    def __init__(self, filename="camera_config.json"):
        # 1. Lấy đường dẫn của file code hiện tại (utils/config_loader.py)
        current_dir = os.path.dirname(os.path.abspath(__file__))
        
        # 2. Đi ngược ra folder cha ('software') rồi vào folder 'config'
        # Cấu trúc: software/utils/../config/filename
        project_root = os.path.dirname(current_dir) # Lùi lại 1 cấp
        config_path = os.path.join(project_root, "config", filename)
        
        self.mtx = None
        self.dist = None
        
        print(f"[DEBUG] Đang tìm file config tại: {config_path}")
        
        if not os.path.exists(config_path):
            raise FileNotFoundError(f"Lỗi: Không tìm thấy file {filename} trong thư mục 'config'!")
            
        self._load_config(config_path)

    def _load_config(self, path):
        with open(path, 'r') as f:
            data = json.load(f)
        
        self.mtx = np.array(data["camera_matrix"], dtype=np.float32)
        self.dist = np.array(data["dist_coeffs"], dtype=np.float32)
        print(f"[OK] Đã load cấu hình Camera (RMS: {data['metadata']['rms_error']})")

    def get_calibration_data(self):
        return self.mtx, self.dist