#ifndef COMMANDER_H
#define COMMANDER_H

#include <Arduino.h>
#include "RobotArm.h"

class Commander {
private:
    RobotArm& robot;    
    String inputBuffer; 
    void parseCommand(String cmd);

public:
    Commander(RobotArm& arm);
    void init();
    void update();
};

#endif