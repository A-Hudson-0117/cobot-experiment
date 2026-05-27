# myStudio

Firmware flashing, calibration, and development guide tool for the myCobot 280 M5Stack.

**Download:** https://www.elephantrobotics.com/en/downloads/

---

## What myStudio Does

myStudio is the main utility for getting the arm ready to use. It covers:
- Flashing firmware to both the M5Stack Basic (base) and Atom (end effector)
- First-time joint calibration
- Built-in documentation for all supported development languages

**Always run myStudio before writing any code on a new or updated arm.**

---

## First-Time Self-Check — Startup Posture

Before powering on or running any program, verify the arm is in the correct physical posture:

![First-time self-check and startup postures](screenshots/mystudio_guide.png)

- **Correct:** arm in a naturally upright position, joints near zero
- **Incorrect:** arm folded, inverted, or with joints near their limits at power-on

Powering on with joints at extreme angles can cause sudden unexpected movement as servos snap to calibrated zero.

---

## Firmware Setup (required before first use)

| Board | Firmware to flash | Notes |
|-------|-------------------|-------|
| **M5Stack Basic** (base) | `miniRobot` | Select **Transponder** function after flashing |
| **Atom** (end effector, inside wrist) | `atomMain` | Flash to latest version |

After flashing miniRobot on the Basic and selecting Transponder, the M5Stack screen will show the connection interface. This must remain on screen for USB-based control to work — see `../myblockly/README.md`.

---

## Development Guide (Chapter 6)

myStudio includes a full software development guide covering all supported languages and frameworks:

![myStudio development guide](screenshots/mystudio_dev_guide.png)

| Language / Framework | Notes |
|---------------------|-------|
| **Python** | Primary SDK — `pymycobot` library |
| **ROS / ROS 2** | Full motion planning stack with MoveIt + RViz |
| **C++** | Included in mycobot_ros; also standalone |
| **C#** | Windows/.NET applications |
| **JavaScript** | Web-based control |

All development docs and downloads also at: https://www.elephantrobotics.com/en/downloads/

---

## Resources

- Download myStudio: https://www.elephantrobotics.com/en/downloads/
- myStudio GitHub: https://github.com/elephantrobotics/myStudio
- Official docs: https://docs.elephantrobotics.com/docs/mycobot-m5-en/
