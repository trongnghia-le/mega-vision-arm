#ifndef CONFIG_H
#define CONFIG_H

#include <Arduino.h>
#define ENABLE_PIN 8  
#define X_STEP_PIN 2
#define X_DIR_PIN  5
#define X_MIN_PIN  9  
#define Y_STEP_PIN 3
#define Y_DIR_PIN  6
#define Y_MIN_PIN  10   
#define Z_STEP_PIN 4
#define Z_DIR_PIN  7
#define Z_MIN_PIN  11   
#define E0_STEP_PIN 12    
#define E0_DIR_PIN  13    
#define GRIPPER_PIN 11 
#define BASE_HEIGHT 100.0 
#define L1_LENGTH   140.0  
#define L2_LENGTH   160.0 
#define L3_LENGTH   60.0  
#define STEPS_PER_DEG_BASE     44.44   
#define STEPS_PER_DEG_SHOULDER 44.44 
#define STEPS_PER_DEG_ELBOW    44.44  
#define STEPS_PER_DEG_WRIST    11.20 
#define HOME_ANGLE_BASE      0.0   
#define HOME_ANGLE_SHOULDER  90.0   
#define HOME_ANGLE_ELBOW     0.0    
#define HOME_ANGLE_WRIST     0.0    
#define HOMING_SPEED        -300.0 
#define MAX_SPEED 1500.0    
#define MAX_ACCEL 800.0    
#define GRIPPER_OPEN_ANGLE  90   
#define GRIPPER_CLOSE_ANGLE 160 
#define SERIAL_BAUDRATE 115200

#endif