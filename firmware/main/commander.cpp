#include "Commander.h"

Commander::Commander(RobotArm& arm) : robot(arm) {
    inputBuffer.reserve(64); 
}

void Commander::init() {
    Serial.begin(SERIAL_BAUDRATE);
    while (!Serial) { ; }

    Serial.println("SYSTEM:READY"); 

void Commander::update() {
    while (Serial.available()) {
        char c = (char)Serial.read();
        
        if (c == '\n' || c == '\r') {
            if (inputBuffer.length() > 0) {
                parseCommand(inputBuffer);
                inputBuffer = "";
            }
        } else {
            inputBuffer += c;
        }
    }
}

void Commander::parseCommand(String cmd) {
    cmd.trim(); 
    cmd.toUpperCase();
    if (cmd == "HOME") {
        robot.home();
        Serial.println("OK:HOMED");
    }
    else if (cmd == "OPEN") {
        robot.setGripper(false);
        Serial.println("OK:OPENED");
    }
    else if (cmd == "GRIP") {
        robot.setGripper(true);
        Serial.println("OK:GRIPPED");
    }
    else if (cmd == "POS") {
        robot.reportPosition();
    }
    else if (cmd.startsWith("MOV")) {
        int firstSpace = cmd.indexOf(' ');
        if (firstSpace == -1) return; 
        String params = cmd.substring(firstSpace + 1);
        int p1 = params.indexOf(' ');
        float x = params.substring(0, p1).toFloat();
        params = params.substring(p1 + 1);
        int p2 = params.indexOf(' ');
        float y = params.substring(0, p2).toFloat();
        params = params.substring(p2 + 1);
        int p3 = params.indexOf(' ');
        float z = params.substring(0, p3).toFloat();
        float pitch = params.substring(p3 + 1).toFloat();
        bool success = robot.moveTo(x, y, z, pitch);
        
        if (success) {
            Serial.println("OK:MOVING");
        } else {
            Serial.println("ERR:UNREACHABLE"); 
        }
    }
    else {
        Serial.print("ERR:UNKNOWN_CMD:");
        Serial.println(cmd);
    }
}