# myCobot 280 M5Stack — pymycobot Examples

Python examples for controlling the arm over USB serial using the `pymycobot` library.

---

## Required: M5Stack Interface

**Before running any script, the M5Stack screen must be showing the connection interface:**

![M5Stack connection interface](../assets/req_interface.png)

The M5Stack must display **"Connect test / Atom: ok"** before you run any script. If you exit this screen while a script is running, commands will not reach the arm.

**How to get to this screen:**
1. Power on the arm
2. On the M5Stack, navigate to the Transponder screen (via the miniRobot firmware menu)
3. Confirm it shows **"Connect test / Atom: ok"**
4. Do not press any M5Stack buttons to exit this screen while a program is running

---

## Setup

```bash
pip install pymycobot --upgrade
# or
uv run <script>
```

**Serial port** — the arm appears as `/dev/ttyACM0` on this machine. Auto-detection is built into each script with that as the fallback.

**Linux permission** (one-time):
```bash
sudo usermod -aG dialout $USER && newgrp dialout
```

---

## Examples

| Script | Run | What it does |
|--------|-----|--------------|
| `00_get_positions.py` | `uv run pymycobot/examples/00_get_positions.py` | Print current angles, coords, encoders, servo health |
| `01_joint_control.py` | `uv run pymycobot/examples/01_joint_control.py` | Move through named joint positions |
| `02_coordinate_control.py` | `uv run pymycobot/examples/02_coordinate_control.py` | XYZ sweeps + end-effector rotation |
| `03_led_control.py` | `uv run pymycobot/examples/03_led_control.py` | Interactive LED color control from keyboard |
| `04_keyboard_control.py` | `uv run pymycobot/examples/04_keyboard_control.py` | Keyboard-driven position control (a/b/h/s) |
| `05_gripper_control.py` | `uv run pymycobot/examples/05_gripper_control.py` | Interactive gripper open/close/percentage |
| `06_pick_and_place.py` | `uv run pymycobot/examples/06_pick_and_place.py` | Full configurable pick-and-place loop |

---

## LED Color Scheme (scripts 04+)

| Color | Meaning |
|-------|---------|
| Green | Home position |
| Cyan | Position A |
| Purple | Position B |
| Orange | In motion |
| Red | Stopped |

---

## Notes

- `send_angles` / `send_coords` are non-blocking — the arm starts moving and the script continues immediately
- Use `sync_send_angles` if you need the script to wait until the arm arrives
- Speed range: 1–100
- Joint angles in degrees; coordinates in mm and degrees
- Serial port: `/dev/ttyACM0` (this machine) — update the `PORT` fallback in each script if yours differs

---

## UIFlow vs pymycobot Method Mapping

UIFlow uses `camelCase` method names; pymycobot uses `snake_case`. They are otherwise identical in behavior.

| UIFlow (MicroPython) | pymycobot (Python/USB) | Description |
|----------------------|------------------------|-------------|
| `mc.getAngles()` | `mc.get_angles()` | Read all joint angles |
| `mc.setAngles(angles, speed)` | `mc.send_angles(angles, speed)` | Move all joints |
| `mc.setAngle(id, angle, speed)` | `mc.send_angle(id, angle, speed)` | Move single joint |
| `mc.getCoords()` | `mc.get_coords()` | Read end-effector pose |
| `mc.setCoords(coords, speed, mode)` | `mc.send_coords(coords, speed, mode)` | Move to pose |
| `mc.setGripperState(state, speed)` | `mc.set_gripper_state(flag, speed, type)` | Open/close gripper |
| `mc.setGripperValue(val, speed)` | `mc.set_gripper_value(val, speed, type)` | Gripper position % |
| `mc.setColor(r, g, b)` | `mc.set_color(r, g, b)` | End-effector LED |
| `mc.releaseAllServos()` | `mc.release_all_servos()` | All servos go limp |
| `mc.powerOn()` | `mc.power_on()` | Enable servos |

---

## Resources

- pymycobot GitHub: https://github.com/elephantrobotics/pymycobot
- pymycobot API reference: https://github.com/elephantrobotics/pymycobot/blob/main/docs/MyCobot_280_en.md
- myStudio (firmware tool): https://github.com/elephantrobotics/myStudio
- Official docs: https://docs.elephantrobotics.com/docs/mycobot-m5-en/
