import serial
import time

class RobotController:
    def __init__(self, port="COM3", baudrate=115200):
        # Thay COM3 bằng cổng thực tế của bạn
        try:
            self.ser = serial.Serial(port, baudrate, timeout=1)
            time.sleep(2) # Đợi Arduino reset
            print(f"[INFO] Đã kết nối Robot tại {port}")
        except Exception as e:
            print(f"[ERROR] Không kết nối được Arduino: {e}")
            self.ser = None

    def send_gcode(self, gcode):
        if self.ser and self.ser.is_open:
            msg = gcode.strip() + "\n"
            self.ser.write(msg.encode())
            print(f"-> Gửi: {msg.strip()}")
            
            # Đợi phản hồi 'ok' từ Arduino (nếu code Arduino của bạn có in ra)
            # while True:
            #     line = self.ser.readline().decode().strip()
            #     if line == "ok" or "done" in line: break

    def get_current_pose(self):
        """
        Hàm này gửi lệnh (ví dụ M114) để hỏi Arduino vị trí hiện tại.
        Bạn cần sửa code Arduino để khi nhận M114 thì in ra: X:100 Y:20 Z:50...
        """
        self.send_gcode("M114") 
        time.sleep(0.1)
        response = self.ser.readline().decode().strip()
        print(f"<- Nhận: {response}")
        # Bạn cần viết hàm tách chuỗi (parser) để lấy ra số X, Y, Z, Angle ở đây
        # return x, y, z, angle
        return response # Tạm thời trả về chuỗi thô

    def close(self):
        if self.ser:
            self.ser.close()