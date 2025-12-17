#ifndef ROBOTARM_H
#define ROBOTARM_H

#include <Arduino.h>
#include <AccelStepper.h>
#include <MultiStepper.h>
#include <Servo.h>       // Thư viện điều khiển kẹp
#include "Kinematics.h"
#include "config.h"

class RobotArm {
private:
    // Khai báo 4 động cơ bước
    AccelStepper sBase;     // Trục Đế (X)
    AccelStepper sShoulder; // Trục Vai (Y)
    AccelStepper sElbow;    // Trục Khuỷu (Z)
    AccelStepper sWrist;    // Trục Cổ tay (E0/A)

    // Đối tượng điều phối chuyển động đồng bộ
    MultiStepper groupSteppers;

    // Đối tượng Kẹp (Servo)
    Servo gripperServo;

    // Lưu trạng thái hiện tại
    float current_x, current_y, current_z, current_pitch;
    bool is_homed; // Biến cờ kiểm tra đã về Home chưa

    // Hàm phụ trợ: Chuyển đổi Độ -> Bước
    long angleToSteps(float angle, float steps_per_deg);

public:
    RobotArm();
    
    // 1. Khởi tạo: Cài đặt Pin, Tốc độ, Servo
    void init();

    // 2. Về gốc (Homing): Quy trình quan trọng nhất
    void home();

    // 3. Di chuyển đến toạ độ (x,y,z) và góc kẹp (pitch)
    // Trả về true nếu đi được, false nếu không với tới
    bool moveTo(float x, float y, float z, float pitch);

    // 4. Điều khiển kẹp: true = Kẹp vào, false = Nhả ra
    void setGripper(bool close);
    // Hoặc điều khiển độ mở tuỳ ý (0-180 độ servo)
    void setGripperAngle(int angle);

    // 5. Hàm cập nhật vòng lặp (đặt trong loop)
    void update();
    
    // 6. Kiểm tra xem robot có đang chạy không
    bool isRunning();

    // 7. Báo cáo vị trí về Serial (cho Python đọc)
    void reportPosition();
};

#endif