#include "RobotArm.h"

// Constructor: Mapping pin từ config.h vào AccelStepper
// 1 = Driver Mode (STEP + DIR)
RobotArm::RobotArm() :
    sBase(1, X_STEP_PIN, X_DIR_PIN),
    sShoulder(1, Y_STEP_PIN, Y_DIR_PIN),
    sElbow(1, Z_STEP_PIN, Z_DIR_PIN),
    sWrist(1, E0_STEP_PIN, E0_DIR_PIN)
{
    is_homed = false; // Mặc định chưa homing
}

void RobotArm::init() {
    // 1. Cài đặt Driver (Enable pin)
    pinMode(ENABLE_PIN, OUTPUT);
    digitalWrite(ENABLE_PIN, LOW); // LOW thường là Bật Driver

    // 2. Cài đặt công tắc hành trình
    pinMode(X_MIN_PIN, INPUT_PULLUP);
    pinMode(Y_MIN_PIN, INPUT_PULLUP);
    pinMode(Z_MIN_PIN, INPUT_PULLUP);

    // 3. Cài đặt Servo Kẹp
    gripperServo.attach(GRIPPER_PIN);
    setGripper(false); // Mở kẹp lúc khởi động

    // 4. Cài đặt tốc độ & gia tốc tối đa (Lấy từ config.h)
    // Lưu ý: MultiStepper không dùng gia tốc khi chạy đồng bộ, 
    // nhưng ta vẫn set để dùng cho lúc Homing.
    sBase.setMaxSpeed(MAX_SPEED);     sBase.setAcceleration(MAX_ACCEL);
    sShoulder.setMaxSpeed(MAX_SPEED); sShoulder.setAcceleration(MAX_ACCEL);
    sElbow.setMaxSpeed(MAX_SPEED);    sElbow.setAcceleration(MAX_ACCEL);
    sWrist.setMaxSpeed(MAX_SPEED);    sWrist.setAcceleration(MAX_ACCEL);

    // 5. Thêm vào nhóm quản lý đồng bộ
    groupSteppers.addStepper(sBase);
    groupSteppers.addStepper(sShoulder);
    groupSteppers.addStepper(sElbow);
    groupSteppers.addStepper(sWrist);
}

// --- QUY TRÌNH HOMING CHUẨN CÔNG NGHIỆP ---
void RobotArm::home() {
    Serial.println("MSG:HOMING_START");

    // Tốc độ khi Homing (chậm để an toàn)
    // Dấu (-) nghĩa là quay ngược chiều kim đồng hồ để tìm công tắc
    float hSpeed = HOMING_SPEED; 

    // ---- BƯỚC 1: HOME TRỤC KHUỶU (Z) VÀ VAI (Y) TRƯỚC ----
    // Để nâng tay lên cao, tránh quệt xuống bàn khi quay đế
    
    // Homing Vai (Shoulder)
    // Chạy motor cho đến khi công tắc Y_MIN được nhấn (LOW hoặc HIGH tuỳ cách đấu)
    // Giả sử đấu kiểu kích âm (thường gặp): Chạm = LOW, Không chạm = HIGH
    // Nếu bạn dùng INPUT_PULLUP: Bình thường HIGH, chạm là LOW.
    
    // -> Logic: Chạy lùi đến khi chạm
    while (digitalRead(Y_MIN_PIN) == HIGH) { 
        sShoulder.setSpeed(hSpeed);
        sShoulder.runSpeed();
    }
    sShoulder.stop(); 
    // Lùi ra 1 chút (back-off) để nhả công tắc
    sShoulder.runToNewPosition(sShoulder.currentPosition() + 200); 
    // Gán giá trị góc chuẩn (Ví dụ: 90 độ)
    sShoulder.setCurrentPosition(HOME_ANGLE_SHOULDER * STEPS_PER_DEG_SHOULDER);

    // Homing Khuỷu (Elbow)
    while (digitalRead(Z_MIN_PIN) == HIGH) {
        sElbow.setSpeed(hSpeed);
        sElbow.runSpeed();
    }
    sElbow.stop();
    sElbow.runToNewPosition(sElbow.currentPosition() + 200);
    sElbow.setCurrentPosition(HOME_ANGLE_ELBOW * STEPS_PER_DEG_ELBOW);

    // ---- BƯỚC 2: HOME TRỤC ĐẾ (X) ----
    while (digitalRead(X_MIN_PIN) == HIGH) {
        sBase.setSpeed(hSpeed);
        sBase.runSpeed();
    }
    sBase.stop();
    sBase.runToNewPosition(sBase.currentPosition() + 200);
    sBase.setCurrentPosition(HOME_ANGLE_BASE * STEPS_PER_DEG_BASE);

    // ---- BƯỚC 3: TRỤC CỔ TAY (WRIST) ----
    // Thường không có công tắc, giả định vị trí hiện tại là 0 (thẳng)
    sWrist.setCurrentPosition(HOME_ANGLE_WRIST * STEPS_PER_DEG_WRIST);

    is_homed = true;
    Serial.println("MSG:HOMING_DONE");
    
    // Di chuyển đến vị trí nghỉ (Park Position)
    moveTo(150, 0, 150, 0); 
}

bool RobotArm::moveTo(float x, float y, float z, float pitch) {
    if (!is_homed) {
        Serial.println("ERR:NOT_HOMED");
        return false;
    }

    JointAngles joints;
    // Gọi hàm tính toán ngược
    if (Kinematics::inverse(x, y, z, pitch, joints)) {
        
        long positions[4];

        // Chuyển ĐỘ -> BƯỚC
        // Lưu ý: Các góc theta1, theta2... là góc tuyệt đối so với mặt đất
        // AccelStepper quản lý vị trí tuyệt đối nên ta gán thẳng vào.
        
        positions[0] = angleToSteps(joints.theta1, STEPS_PER_DEG_BASE);
        positions[1] = angleToSteps(joints.theta2, STEPS_PER_DEG_SHOULDER);
        positions[2] = angleToSteps(joints.theta3, STEPS_PER_DEG_ELBOW);
        positions[3] = angleToSteps(joints.theta4, STEPS_PER_DEG_WRIST);

        // Debug: In ra số bước để kiểm tra
        /*
        Serial.print("STEPS:");
        Serial.print(positions[0]); Serial.print(",");
        Serial.print(positions[1]); Serial.print(",");
        Serial.print(positions[2]); Serial.print(",");
        Serial.println(positions[3]);
        */

        // Lệnh di chuyển đồng bộ (Set đích đến, chưa chạy ngay)
        groupSteppers.moveTo(positions);
        
        // Lưu toạ độ
        current_x = x; current_y = y; current_z = z; current_pitch = pitch;
        return true;
    } else {
        Serial.println("ERR:UNREACHABLE");
        return false;
    }
}

void RobotArm::update() {
    // Hàm này phải gọi liên tục, càng nhanh càng tốt
    // MultiStepper tính toán tốc độ từng trục để chúng đến đích cùng lúc
    groupSteppers.run();
}

void RobotArm::setGripper(bool close) {
    if (close) {
        gripperServo.write(GRIPPER_CLOSE_ANGLE); // Ví dụ 180 độ
    } else {
        gripperServo.write(GRIPPER_OPEN_ANGLE);  // Ví dụ 90 độ
    }
}

void RobotArm::setGripperAngle(int angle) {
    gripperServo.write(angle);
}

bool RobotArm::isRunning() {
    // Nếu vẫn còn quãng đường phải đi -> True
    return sBase.distanceToGo() != 0 || sShoulder.distanceToGo() != 0 || sElbow.distanceToGo() != 0;
}

void RobotArm::reportPosition() {
    Serial.print("POS:");
    Serial.print(current_x); Serial.print(",");
    Serial.print(current_y); Serial.print(",");
    Serial.print(current_z); Serial.print(",");
    Serial.println(current_pitch);
}

long RobotArm::angleToSteps(float angle, float steps_per_deg) {
    return (long)(angle * steps_per_deg);
}