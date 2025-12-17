#include "Gripper.h"

Gripper::Gripper() {
    _currentAngle = GRIPPER_OPEN_ANGLE;
    _isGripping = false;
}

void Gripper::init() {
    // Gắn servo vào chân đã định nghĩa trong config.h
    _servo.attach(GRIPPER_PIN);
    
    // Mặc định mở ra khi khởi động
    open(); 
}

void Gripper::open() {
    // Gửi lệnh góc mở
    _servo.write(GRIPPER_OPEN_ANGLE);
    _currentAngle = GRIPPER_OPEN_ANGLE;
    _isGripping = false;
    
    // Delay nhỏ để servo kịp chạy (tùy chọn, robot arm sẽ quản lý delay chính)
    // delay(300); 
}

void Gripper::close() {
    // Gửi lệnh góc đóng
    _servo.write(GRIPPER_CLOSE_ANGLE);
    _currentAngle = GRIPPER_CLOSE_ANGLE;
    _isGripping = true;
}

void Gripper::setAngle(int angle) {
    // Giới hạn góc an toàn cho Servo (thường từ 0 đến 180)
    if (angle < 0) angle = 0;
    if (angle > 180) angle = 180;

    _servo.write(angle);
    _currentAngle = angle;
}

void Gripper::detach() {
    _servo.detach();
}

void Gripper::attach() {
    if (!_servo.attached()) {
        _servo.attach(GRIPPER_PIN);
        // Khi attach lại, servo thường giật về 90 độ, 
        // nên ta write lại góc hiện tại ngay lập tức
        _servo.write(_currentAngle);
    }
}

bool Gripper::isGripping() {
    return _isGripping;
}