#ifndef KINEMATICS_H
#define KINEMATICS_H

#include <Arduino.h>

struct JointAngles {
    float theta1; // Base
    float theta2; // Shoulder
    float theta3; // Elbow
    float theta4; // Wrist Pitch
};

class Kinematics {
public:
    static bool inverse(float x, float y, float z, float pitch_angle_deg, JointAngles &out_joints);
    static long angleToSteps(float target_angle, float home_angle, float steps_per_deg);
};

#endif