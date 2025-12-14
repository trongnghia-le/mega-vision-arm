import json
import numpy as np
import os

class CameraConfig:
    def __init__(self, filename="camera_config.json"):
        self.mtx = None
        self.dist = None
        current_file_path = os.path.abspath(__file__)
        current_dir = os.path.dirname(current_file_path) 
        software_dir = os.path.dirname(current_dir)   
        project_root = os.path.dirname(software_dir)     
        possible_paths = [
            os.path.join(project_root, "config", filename),
            os.path.join(software_dir, "config", filename),
            filename
        ]
        self.config_path = None
        
        for path in possible_paths:
            if os.path.exists(path):
                self.config_path = path
                break
        
        if self.config_path is None:
            print(f"[LỖI] Không tìm thấy {filename}. Đã tìm tại:")
            for p in possible_paths: print(f" - {p}")
            raise FileNotFoundError("Vui lòng kiểm tra lại vị trí file config.")

        print(f"[INFO] Load Config tại: {self.config_path}")
        self._load_config(self.config_path)

    def _load_config(self, path):
        with open(path, 'r') as f:
            data = json.load(f)
        self.mtx = np.array(data["camera_matrix"], dtype=np.float32)
        self.dist = np.array(data["dist_coeffs"], dtype=np.float32)

    def get_calibration_data(self):
        return self.mtx, self.dist