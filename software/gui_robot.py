import cv2
import serial
import time
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
from ultralytics import YOLO

SERIAL_PORT = 'COM9'  
BAUD_RATE = 115200
MODEL_PATH = r"C:\Users\ASUS\Desktop\arm-robot-controller\models\yolov8_v2\best_openvino_model" 

print("Dang load model YOLOv8...")
try:
    model = YOLO(MODEL_PATH) 
    print("Load model OK!")
except Exception as e:
    print(f"Loi load model: {e}")
    model = None

arduino = None
try:
    arduino = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    time.sleep(2)
    print(f"Ket noi Arduino OK tai {SERIAL_PORT}")
except Exception as e:
    print(f"Khong ket noi duoc Arduino: {e}")

class RobotQueueGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Robot Control - Tracking & FPS")
        self.root.geometry("1250x700")
        self.command_queue = []   # Chứa lệnh: [(name, order, row, col), ...]
        self.is_running = False   
        self.current_index = 0    
        self.detected_history = set() 
        self.prev_frame_time = 0
        self.new_frame_time = 0
        self.frm_left = tk.Frame(root, bg="black")
        self.frm_left.pack(side=tk.LEFT, padx=10, pady=10)       
        self.lbl_video = tk.Label(self.frm_left)
        self.lbl_video.pack()
        self.frm_right = tk.Frame(root, width=450)
        self.frm_right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        tk.Label(self.frm_right, text="VẬT THỂ ĐÃ QUÉT ĐƯỢC", font=("Arial", 11, "bold"), fg="blue").pack(pady=5)
        frm_list = tk.Frame(self.frm_right)
        frm_list.pack(fill=tk.X)
        scrollbar = tk.Scrollbar(frm_list)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)      
        self.list_detect = tk.Listbox(frm_list, height=8, font=("Arial", 10), yscrollcommand=scrollbar.set)
        self.list_detect.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.list_detect.yview)
        btn_reset_cam = tk.Button(self.frm_right, text="Xóa lịch sử quét", command=self.clear_detect_history, font=("Arial", 8))
        btn_reset_cam.pack(anchor='e')      
        tk.Label(self.frm_right, text="--------------------------------").pack(pady=5)
        tk.Label(self.frm_right, text="NHẬP CHUỖI LỆNH", font=("Arial", 11, "bold"), fg="red").pack(pady=5)
        frm_input = tk.Frame(self.frm_right)
        frm_input.pack(pady=5)
        
        #col 1
        tk.Label(frm_input, text="Tên SP:").grid(row=0, column=0, sticky="e")
        self.ent_name = tk.Entry(frm_input, width=15)
        self.ent_name.grid(row=0, column=1, padx=5)

        #col 2 
        tk.Label(frm_input, text="Order:").grid(row=0, column=2, sticky="e")
        self.ent_ord = tk.Entry(frm_input, width=5)
        self.ent_ord.insert(0, "1")
        self.ent_ord.grid(row=0, column=3, padx=5)

        #col 3
        tk.Label(frm_input, text="Row(1-3):").grid(row=0, column=4, sticky="e")
        self.ent_row = tk.Entry(frm_input, width=5)
        self.ent_row.grid(row=0, column=5, padx=5)

        #col 4
        tk.Label(frm_input, text="Col(0-3):").grid(row=0, column=6, sticky="e")
        self.ent_col = tk.Entry(frm_input, width=5)
        self.ent_col.grid(row=0, column=7, padx=5)

        #button 
        btn_add = tk.Button(self.frm_right, text="⬇ THÊM VÀO DANH SÁCH ⬇", command=self.add_to_queue, bg="#dddddd")
        btn_add.pack(fill=tk.X, pady=5)

        #waiting list
        self.list_queue = tk.Listbox(self.frm_right, height=8, font=("Consolas", 10), bg="#ffffe0")
        self.list_queue.pack(fill=tk.X, pady=5)

        #run button
        frm_btn = tk.Frame(self.frm_right)
        frm_btn.pack(fill=tk.X, pady=10)
        
        self.btn_run = tk.Button(frm_btn, text="▶ CHẠY TẤT CẢ", command=self.start_batch, bg="green", fg="white", font=("Arial", 10, "bold"), width=15)
        self.btn_run.pack(side=tk.LEFT, padx=5)

        self.btn_clear = tk.Button(frm_btn, text="XÓA HẾT", command=self.clear_queue, bg="red", fg="white", width=10)
        self.btn_clear.pack(side=tk.RIGHT, padx=5)

        # Log
        self.txt_log = tk.Text(self.frm_right, height=8, bg="#f0f0f0", font=("Consolas", 8))
        self.txt_log.pack(fill=tk.BOTH, pady=5)
        self.cap = cv2.VideoCapture(1, cv2.CAP_DSHOW) 
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.stop_thread = False
        self.serial_thread = threading.Thread(target=self.read_serial_loop)
        self.serial_thread.daemon = True
        self.serial_thread.start()
        self.update_camera()

    def update_camera(self):
        self.new_frame_time = time.time()
        fps = 0
        if self.prev_frame_time > 0:
            fps = 1 / (self.new_frame_time - self.prev_frame_time)
        self.prev_frame_time = self.new_frame_time

        fps_text = f"FPS: {int(fps)}"

        ret, frame = self.cap.read()
        if ret:
            annotated_frame = frame

            if model:
                results = model.track(frame, persist=True, verbose=False) 
                annotated_frame = results[0].plot()
                for r in results:
                    for c in r.boxes.cls:
                        name = model.names[int(c)]

                        if name not in self.detected_history:
                            self.detected_history.add(name)
                            t_str = time.strftime("%H:%M:%S")
                            self.list_detect.insert(tk.END, f"[{t_str}] {name}")
                            self.list_detect.see(tk.END)

            cv2.putText(annotated_frame, fps_text, (10, 30), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2, cv2.LINE_AA)
            
            img = Image.fromarray(cv2.cvtColor(annotated_frame, cv2.COLOR_BGR2RGBA))
            imgtk = ImageTk.PhotoImage(image=img)
            self.lbl_video.imgtk = imgtk
            self.lbl_video.configure(image=imgtk)

        self.root.after(30, self.update_camera)

    def clear_detect_history(self):
        self.detected_history.clear()
        self.list_detect.delete(0, tk.END)
        
    def add_to_queue(self):
        try:
            name_sp = self.ent_name.get()
            if name_sp == "": name_sp = "Unknown"

            o = int(self.ent_ord.get())
            r = int(self.ent_row.get())
            c = int(self.ent_col.get())
            
            self.command_queue.append((name_sp, o, r, c))
            
            display_text = f"{len(self.command_queue)}. [{name_sp}] -> Order {o} | R{r}-C{c}"
            self.list_queue.insert(tk.END, display_text)
            
            try:
                self.ent_ord.delete(0, tk.END)
                self.ent_ord.insert(0, str(o + 1))
            except:
                pass
            
        except ValueError:
            messagebox.showerror("Lỗi", "Vui lòng nhập số cho Order, Row, Col!")

    def clear_queue(self):
        self.command_queue = []
        self.list_queue.delete(0, tk.END)
        self.is_running = False
        self.log("Đã xóa danh sách chờ.")

    def start_batch(self):
        if not self.command_queue:
            messagebox.showwarning("Trống", "Danh sách chưa có lệnh nào!")
            return
        
        if not arduino or not arduino.is_open:
            messagebox.showerror("Lỗi", "Chưa kết nối Arduino!")
            return
            
        self.is_running = True
        self.current_index = 0
        self.log(">>> BẮT ĐẦU CHẠY DANH SÁCH...")
        
        self.send_current_command()

    def send_current_command(self):
        if self.current_index < len(self.command_queue):
            cmd = self.command_queue[self.current_index]
            name_sp, order, row, col = cmd
            
            cmd_str = f"{order},{row},{col}\n"
            try:
                arduino.write(cmd_str.encode())
                self.log(f"Dang chay: {name_sp} (R{row}, C{col})...")
            except Exception as e:
                self.log(f"Lỗi gửi Arduino: {e}")
                return

            self.list_queue.selection_clear(0, tk.END)
            self.list_queue.selection_set(self.current_index)
            self.list_queue.activate(self.current_index)
            
        else:
            self.is_running = False
            self.log(">>> ĐÃ HOÀN THÀNH TẤT CẢ!")
            messagebox.showinfo("Xong", "Đã chạy xong danh sách!")

    def read_serial_loop(self):
        while not self.stop_thread:
            if arduino and arduino.is_open and arduino.in_waiting:
                try:
                    line = arduino.readline().decode().strip()
                    if line:
                        if "DONE" in line and self.is_running:
                            self.log("-> Xong 1 vat. Doi 2s...")
                            time.sleep(1) 
                            self.current_index += 1
                            self.root.after(100, self.send_current_command)
                except Exception as e:
                    print(e)
            time.sleep(0.1)

    def log(self, s):
        self.txt_log.insert(tk.END, s + "\n")
        self.txt_log.see(tk.END)

    def on_close(self):
        self.stop_thread = True
        if self.cap.isOpened():
            self.cap.release()
        if arduino and arduino.is_open:
            arduino.close()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = RobotQueueGUI(root)
    root.protocol("WM_DELETE_WINDOW", app.on_close)
    root.mainloop()