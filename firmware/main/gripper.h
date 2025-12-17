#ifndef GRIPPER_H
#define GRIPPER_H

#include <Arduino.h>
#include <Servo.h>
#include "config.h"

class Gripper {
private:
    Servo _servo;
    int _currentAngle;
    bool _isGripping; // Trạng thái đang kẹp hay đang nhả

public:
    Gripper();

    // Khởi tạo: Gắn chân Pin và về trạng thái mở mặc định
    void init();

    // Mở kẹp (Nhả vật)
    void open();

    // Đóng kẹp (Gắp vật)
    void close();

    // Điều khiển góc mở tùy ý (0 - 180 độ)
    // Hữu ích khi gắp vật to/nhỏ khác nhau hoặc muốn kẹp nhẹ
    void setAngle(int angle);

    // Tắt động cơ Servo (để tiết kiệm điện hoặc tránh tiếng ù ù khi giữ lâu)
    // LƯU Ý: Chỉ dùng khi kẹp có cơ cấu tự hãm, nếu không vật sẽ rơi!
    void detach();
    
    // Bật lại động cơ
    void attach();

    // Kiểm tra trạng thái
    bool isGripping();
};

#endif