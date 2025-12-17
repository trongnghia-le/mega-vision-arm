# 🤖 Vision-Guided 4-DOF Robotic Arm

![Project Status](https://img.shields.io/badge/Status-Active-brightgreen)
![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Arduino](https://img.shields.io/badge/Firmware-C%2B%2B-00979D)
![YOLOv8](https://img.shields.io/badge/AI-YOLOv8-purple)

> **An intelligent vision-based pick-and-place robotic system capable of detecting objects, estimating real-world coordinates, and executing precise motions using Inverse Kinematics (IK).**

---

## 📖 Table of Contents
* [Demo](#-demo)
* [Overview](#-overview)
* [System Architecture](#-system-architecture)
* [Hardware Specifications](#-hardware-specifications)
* [Software Stack](#-software-stack)
* [Installation & Setup](#-installation--setup)
* [Configuration Guide](#-configuration-guide)
* [Usage](#-usage)
* [Project Structure](#-project-structure)
* [Safety Notes](#-safety-notes)
* [Contributing](#-contributing)

---
## 🔭 Overview

This project integrates **Computer Vision (YOLOv8)** with a custom-built **4-DOF robotic arm** to perform autonomous pick-and-place operations.

The system detects target objects, estimates their real-world 3D coordinates via camera calibration and hand–eye transformation, and computes joint commands using a custom inverse kinematics engine running on an Arduino-based controller.

## 🎥 Demo

[![Watch the video](https://img.youtube.com/vi/watch?v=eFbIRL3UvZc/maxresdefault.jpg)](https://youtube.com/shorts/dcI-ZtITQJc?feature=share)

### Key Features

* **Real-Time Object Detection** using a custom-trained YOLOv8 model
* **Custom Inverse Kinematics Engine** for 4-DOF (Base, Shoulder, Elbow, Wrist)
* **Data-Driven Configuration** via JSON (no firmware re-upload required)
* **Smooth Motion Planning** using `AccelStepper` and `MultiStepper`
* **Eye-in-Hand Calibration** support for accurate coordinate transformation

---

## ⚙ System Architecture

```mermaid
graph LR
    A[Camera Input] -->|Image| B[YOLOv8 Model]
    B -->|Pixel Coordinates| C[Vision Processor]
    C -->|Real-World Coordinates| D[Python Controller]
    D -->|Motion Commands| E[Arduino Firmware]
    E -->|Step/Dir Signals| F[Stepper Motors]
```

---

## 🛠 Hardware Specifications

| Component       | Description                                |
| --------------- | ------------------------------------------ |
| Controller      | Arduino Mega                               |
| Motor Driver    | TB6600                                     |
| Switch          | 6 x limit switch, swich 15A                |
| Motors          | 4 × NEMA 17 Stepper Motors                 |
| End-Effector    | 28BYJ-48 Stepper Motor + Driver ULN2003    |
| Camera          | USB Webcam / Intel RealSense (Eye-in-Hand) |
| Power Supply    | 24V 10A DC Adapter                         |

### CNC Shield V3 Pinout

| Axis         | Step Pin | Dir Pin | Limit Switch |
| ------------ | -------- | ------- | ------------ |
| Base (X)     | 2        | 5       | 9            |
| Shoulder (Y) | 3        | 6       | 10           |
| Elbow (Z)    | 4        | 7       | 11           |
| Wrist (A)    | 12       | 13      | N/A          |
| Gripper      | 11 (PWM) | N/A     | N/A          |

---

## 💻 Software Stack

### 1. Firmware (Arduino / C++)

Low-level real-time motion control with modular architecture.

**Libraries**

* AccelStepper
* MultiStepper
* Servo

**Modules**

* `Kinematics.h` – Inverse kinematics mathematics
* `RobotArm.cpp` – Motion planning and execution
* `Commander.cpp` – Serial command protocol
* `config.h` – Hardware configuration and limits

### 2. High-Level Controller (Python)

Responsible for perception, planning, and communication.

**Technologies**

* Ultralytics YOLOv8 – Object detection
* OpenCV – Image processing & calibration
* NumPy – Matrix and coordinate transformations
* PySerial – Arduino communication

---

## 🚀 Installation & Setup

### 1. Firmware Setup

1. Open `arduino_firmware/Main.ino` in Arduino IDE
2. Install required libraries: `AccelStepper`, `MultiStepper`
3. Configure motor parameters and pin mapping in `config.h`
4. Upload firmware to Arduino Uno

### 2. Python Environment

```bash
# Clone the repository
git clone https://github.com/yourusername/smart-robotic-arm.git

# Navigate to Python controller
cd python_brain

# Install dependencies
pip install -r requirements.txt
```

---

## 📝 Configuration Guide

This project follows a **data-driven configuration approach**. Most system parameters can be modified without recompiling firmware.

### 1. `robot_setting.json`

Defines hand–eye calibration and workspace safety limits.

```json
"hand_eye_transform": {
  "x": 45.0,
  "y": 0.0,
  "z": -35.0
}
```

### 2. `shelf_info.json`

Defines the environment layout and shelf geometry.

```json
"shelf_A": {
  "position_base": [300, 0, 0],
  "levels": {
    "level_1_height": 100.0
  }
}
```

---

## 🕹 Usage

1. **Connect Hardware**

   * Power the CNC shield and Arduino
   * Connect the camera to the host PC

2. **Run the Controller**

```bash
python main_controller.py
```

3. **Execution Flow**

   * System performs homing sequence
   * Camera scans for target objects
   * Pixel coordinates are transformed into real-world coordinates
   * Inverse kinematics computes joint commands
   * Robot executes the pick-and-place routine

---

## 📂 Project Structure

```plaintext
├── arduino_firmware/        # Microcontroller firmware
│   ├── Main.ino
│   ├── config.h
│   ├── Kinematics.h
│   ├── RobotArm.cpp
│   └── Commander.cpp
│
├── config_files/            # JSON configuration files
│   ├── camera_config.json
│   ├── robot_setting.json
│   └── shelf_info.json
│
├── python_brain/            # Vision and high-level logic
│   ├── models/
│   ├── robot_interface.py
│   └── main_controller.py
│
└── README.md
```

---

## ⚠️ Safety Notes

* Always keep a physical emergency power cutoff during testing
* Verify `safety_limits` in `robot_setting.json` before autonomous runs
* Perform initial tests at reduced speed

---

## 🤝 Contributing

Contributions are welcome.

For major changes, please open an issue first to discuss the proposed modification.
