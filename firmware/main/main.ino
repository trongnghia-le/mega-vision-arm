#include "config.h"
#include "RobotArm.h"
#include "Commander.h"

RobotArm myRobot;

Commander commander(myRobot);

void setup() {
    myRobot.init();
    commander.init();
}

void loop() {
    commander.update();
    myRobot.update();
}