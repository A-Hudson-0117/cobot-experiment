# myCobot 280 M5Stack — Project Index

6-DOF desktop collaborative arm controlled over USB serial or directly on-device.

---

## Sections

| Folder / File | What it covers |
|---------------|----------------|
| [`mycobot_280_m5stack_reference.md`](mycobot_280_m5stack_reference.md) | Complete control reference — firmware, APIs, ROS, appendices |
| [`mystudio/`](mystudio/README.md) | Firmware flashing and calibration with myStudio |
| [`myblockly/`](myblockly/README.md) | Visual block programming with myBlockly |
| [`pymycobot/`](pymycobot/README.md) | Python examples using the pymycobot library over USB |

---

## Quick Start

1. **Flash firmware** — open myStudio, flash `miniRobot` to the M5Stack Basic and `atomMain` to the Atom. See [`mystudio/`](mystudio/README.md).
2. **Set Transponder mode** — on the M5Stack, navigate to the Transponder screen. It must stay visible for all USB control.
3. **Install Python deps** — `pip install pymycobot --upgrade` (or `uv sync`)
4. **Run an example** — `uv run pymycobot/examples/00_get_positions.py`

---

## Required: M5Stack Interface

**All USB control — Python scripts and myBlockly — requires the M5Stack to show this screen:**

![M5Stack connection interface](assets/req_interface.png)

The screen must display **"Connect test / Atom: ok"** before running anything. If you exit this screen while a program is running, commands will not reach the arm.

---

## Serial Port

| OS | Port |
|----|------|
| Linux | `/dev/ttyACM0` |
| Windows | `COM3` (varies) |

**Linux permission (one-time):**
```bash
sudo usermod -aG dialout $USER && newgrp dialout
```

---

## Hardware

| Spec | Value |
|------|-------|
| DOF | 6 |
| Reach | 280 mm |
| Payload | 250 g |
| Weight | 850 g |
| Baud rate | 115200 |
| Controller | M5Stack ESP32 Basic |
| End effector | Atom (ESP32) |
