# 🤖 Vision-Guided 4-DOF Robotic Arm

![Project Status](https://img.shields.io/badge/Status-Active-brightgreen)
![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Arduino](https://img.shields.io/badge/Firmware-C%2B%2B-00979D)
![YOLOv8](https://img.shields.io/badge/AI-YOLOv8-purple)

> **An intelligent, vision-based pick-and-place robotic system capable of detecting objects, calculating real-world coordinates, and executing precise movements using Inverse Kinematics.**

---

## 📖 Table of Contents
- [Overview](#-overview)
- [System Architecture](#-system-architecture)
- [Hardware Specs](#-hardware-specs)
- [Software Stack](#-software-stack)
- [Installation & Setup](#-installation--setup)
- [Configuration Guide](#-configuration-guide)
- [Usage](#-usage)
- [Project Structure](#-project-structure)

---

## 🔭 Overview
This project integrates Computer Vision (YOLOv8) with a custom-built 4-DOF robotic arm. The system is designed to identify specific objects on a shelf, calculate their 3D spatial coordinates, and autonomously retrieve them.

**Key Features:**
* **Object Detection:** Real-time detection using custom-trained YOLOv8 model.
* **Inverse Kinematics:** Custom C++ engine for precise 4-axis control (Base, Shoulder, Elbow, Wrist).
* **Configurable Environment:** Fully data-driven architecture using JSON files for shelf geometry and robot settings.
* **Smooth Motion:** Synchronized multi-stepper control using `AccelStepper` and `MultiStepper`.
* **Hand-Eye Calibration:** Support for Eye-in-Hand coordinate transformation.

---

## ⚙ System Architecture

```mermaid
graph LR
    A[Camera Input] -->|Image| B(YOLOv8 Model)
    B -->|Pixel Coords| C(Vision Processor)
    C -->|Real World Coords| D[Python Controller]
    D -->|G-Code/Commands| E[Arduino Firmware]
    E -->|Step/Dir Signals| F[Stepper Motors]
🛠 Hardware SpecsComponentDescriptionControllerArduino Uno R3ShieldCNC Shield V3DriversA4988 / DRV8825Motors4x NEMA 17 Stepper MotorsEnd-EffectorSG90/MG996R Servo GripperCameraWebcam / Intel RealSense (Mounted Eye-in-Hand)Power Supply12V 5A DC AdapterPinout Configuration (CNC Shield V3)AxisStep PinDir PinLimit SwitchBase (X)259Shoulder (Y)3610Elbow (Z)4711Wrist (A)1213N/AGripper11 (PWM)N/AN/A💻 Software Stack1. Firmware (Arduino)Modular C++ architecture ensuring low latency and high reliability.Libraries: AccelStepper, Servo, MultiStepper.Modules:Kinematics.h: Mathematical engine for Inverse Kinematics.Commander.cpp: Serial command parser.RobotArm.cpp: Motion control logic.2. Brain (Python)Ultralytics YOLOv8: For robust object detection.OpenCV: Image processing and calibration.Pyserial: Communication with the microcontroller.Numpy: Matrix transformations.🚀 Installation & Setup1. Firmware SetupOpen arduino_firmware/Main.ino in Arduino IDE.Install required library: AccelStepper.Configure your specific motor parameters in config.h (See Calibration section).Upload to Arduino Uno.2. Python EnvironmentBash# Clone the repository
git clone [https://github.com/yourusername/smart-robotic-arm.git](https://github.com/yourusername/smart-robotic-arm.git)

# Navigate to python folder
cd python_brain

# Install dependencies
pip install -r requirements.txt
📝 Configuration GuideThis project uses a Data-Driven Approach. You don't need to re-upload code to change settings.1. robot_setting.jsonDefines the physical relationship between the camera and the gripper (Hand-Eye Calibration) and safety limits.JSON"hand_eye_transform": {
  "x": 45.0,  // Camera offset relative to gripper center
  "y": 0.0,
  "z": -35.0
}
2. shelf_info.jsonDefines the environment map.JSON"shelf_A": {
  "position_base": [300, 0, 0],
  "levels": {
    "level_1_height": 100.0
  }
}
🕹 UsageConnect Hardware: Plug in the Arduino and Power Supply.Run Controller:Bashpython main_controller.py
Command Flow:The system initializes and performs HOMING.Camera scans for objects.Upon detection, coordinates are transformed.Robot executes the pick-and-place routine.📂 Project StructurePlaintext├── arduino_firmware/       # C++ Code for Microcontroller
│   ├── Main.ino            # Entry point
│   ├── config.h            # Hardware pinout & settings
│   ├── Kinematics.h        # Inverse Kinematics Math
│   ├── RobotArm.cpp        # Motion Logic
│   └── Commander.cpp       # Serial Protocol Handler
│
├── config_files/           # JSON Configuration
│   ├── camera_config.json  # Intrinsic Matrix
│   ├── robot_setting.json  # Hand-Eye & Safety
│   └── shelf_info.json     # Environment Map
│
├── python_brain/           # Computer Vision & Logic
│   ├── models/             # YOLO Weights (.pt)
│   ├── robot_interface.py  # Serial Wrapper
│   └── main_controller.py  # Main Script
│
└── README.md
⚠️ Safety NotesAlways keep your hand on the power switch during initial tests.Ensure safety_limits in robot_setting.json matches your physical workspace to avoid collisions.🤝 ContributingPull requests are welcome. For major changes, please open an issue first to discuss what you would like to change.