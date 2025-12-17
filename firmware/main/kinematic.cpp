#include "Kinematics.h"
#include "config.h"
#include <math.h>

#define RAD_TO_DEG 57.2957795
#define DEG_TO_RAD 0.01745329

bool Kinematics::inverse(float x, float y, float z, float pitch_deg, JointAngles &out_joints) {
    out_joints.theta1 = atan2(y, x) * RAD_TO_DEG;
    float pitch_rad = pitch_deg * DEG_TO_RAD;
    float r_ee = sqrt(x*x + y*y);
    float r_wrist = r_ee - (L3_LENGTH * cos(pitch_rad));
    float z_wrist = (z - Z_BASE_OFFSET) - (L3_LENGTH * sin(pitch_rad));
    float dist_sq = r_wrist*r_wrist + z_wrist*z_wrist;
    float dist = sqrt(dist_sq);
    if (dist > (L1_LENGTH + L2_LENGTH) * 0.999) return false;
    float L1 = L1_LENGTH;
    float L2 = L2_LENGTH;
    float alpha = atan2(z_wrist, r_wrist);
    float cos_beta = (L1*L1 + dist_sq - L2*L2) / (2 * L1 * dist);
    if (cos_beta > 1.0) cos_beta = 1.0;
    if (cos_beta < -1.0) cos_beta = -1.0;
    float beta = acos(cos_beta);
    float theta2_rad = alpha + beta; 
    float cos_gamma = (L1*L1 + L2*L2 - dist_sq) / (2 * L1 * L2);
    if (cos_gamma > 1.0) cos_gamma = 1.0;
    if (cos_gamma < -1.0) cos_gamma = -1.0;
    float gamma = acos(cos_gamma); 
    float theta3_rad = theta2_rad - gamma; 
    float theta4_rad = pitch_rad - theta3_rad;
    out_joints.theta2 = theta2_rad * RAD_TO_DEG;
    out_joints.theta3 = theta3_rad * RAD_TO_DEG; 
    out_joints.theta4 = theta4_rad * RAD_TO_DEG; 
    return true;
}

long Kinematics::angleToSteps(float target_angle, float home_angle, float steps_per_deg) {
    return (long)((target_angle - home_angle) * steps_per_deg);
}