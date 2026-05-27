# myCobot 280 M5Stack — Complete Control Reference

**Hardware:** 6-DOF desktop collaborative arm, M5Stack ESP32 core, dual screen  
**Reach:** 280mm | **Payload:** 250g | **Weight:** 850g  
**Baud rate (serial):** 115200  
**Serial port:** `/dev/ttyUSB0` (Linux) · `/dev/ttyACM0` (Linux alt) · `COM3` (Windows)

---

## Jump To Section

| Level | Topic |
|-------|-------|
| [Before You Start](#before-you-start--firmware-first) | Firmware update, calibration, serial permissions |
| [Level 1 — Easy](#level-1--easy-no-code-middle-school) | myBlockly, UIFlow, Drag Teaching |
| [Level 2 — Simple](#level-2--simple-python-high-school) | Python SDK, basic moves, gripper, LED, IO, WiFi |
| [Level 3 — Advanced](#level-3--advanced-college--graduate) | ROS, kinematics, JOG, encoders, servos, coordinate frames |
| [Appendix A — Joint Ranges](#appendix-a--joint-ranges) | Angle limits for all 6 joints |
| [Appendix B — Workspace Limits](#appendix-b--workspace-limits) | XYZ + rotation reachability |
| [Appendix C — Error Codes](#appendix-c--error-codes) | All error codes from `get_error_information()` |
| [Appendix D — All Control Methods](#appendix-d--all-control-methods-comparison) | Side-by-side comparison |

---

## Before You Start — Firmware First

**Always update firmware before writing any code.** Mismatched firmware between the M5Stack base and the Atom end-effector causes silent failures, wrong movements, and connection drops.

> **Tool:** [myStudio](https://docs.elephantrobotics.com/docs/mycobot-m5-en/) — Elephant Robotics' firmware and calibration utility

1. Download and open **myStudio**
2. Connect the arm via USB-C to your PC
3. Flash the latest firmware to both the **Basic** (M5Stack base) and the **Atom** (end effector board inside the wrist)
4. Run zero-point calibration once — this sets the electrical zero for each servo encoder

**Serial port permissions (Linux):**
```bash
sudo chmod 666 /dev/ttyUSB0
# or permanently (requires logout):
sudo usermod -aG dialout $USER && newgrp dialout
```

---

## Level 1 — Easy (No-Code, Middle School)

No programming required. Control the arm visually or by physically guiding it.

---

### myBlockly — Visual Block Programming

> **Download:** Bundled inside [myStudio](https://github.com/elephantrobotics/myStudio)

Downloaded as part of myStudio and runs on your PC. Connect the arm via USB-C, open myBlockly, and drag motion blocks onto a canvas — no typing required. The interface shows the arm's live joint angles and coordinates as you build sequences, so you can see what each block does before running it.

**What you can do:**
- Move joints with angle blocks or sliders
- Build sequences: pick up object → move → release
- Control the LED light on the end-effector
- Open and close the gripper
- Run the drag-record workflow to capture a taught path

**Best for:** First contact with the arm, understanding what it can do, building simple pick-and-place sequences without writing code.

---

### UIFlow — MicroPython Visual Interface

> **Access:** Via WiFi in a browser — no install needed on the PC after initial M5Stack setup

Runs directly on the M5Stack (no PC needed after setup). Access via WiFi in a browser. The M5Stack hosts a small web IDE; you build programs using a hybrid of visual blocks and MicroPython snippets, and they execute on the ESP32 chip inside the arm's base — completely standalone, with no USB cable and no computer required at runtime.

**What you can do:**
- Program the arm standalone (no USB cable at runtime)
- Combine arm motion with M5Stack's built-in buttons, screen, and speaker
- Mix visual blocks with short MicroPython code snippets
- Deploy a program that runs on power-up with no host PC

**Best for:** Standalone projects, demos that run without a laptop, or combining arm motion with the M5Stack's onboard hardware.

---

### Drag Teaching (Physical Guidance)

> **In myBlockly:** Use the drag record block sequence built into the UI

Put the arm in free-drag mode and the servos go limp — you can grab any part of the arm and move it by hand. The arm records encoder positions and speeds along the path. When you play it back, the arm replays the exact motion you demonstrated.

**In myBlockly:** Use the "drag record" block sequence.

**In Python** (when ready for Level 2):
```python
mc.set_free_mode(1)               # servos go limp — safe to grab and move
mc.drag_start_record()
input("Move the arm, press Enter to stop...")
mc.drag_end_record()
mc.set_free_mode(0)               # re-enable torque
data = mc.drag_get_record_data()  # [[encoders],[speeds]] per joint
```

| Method | Description |
|--------|-------------|
| `set_free_mode(1/0)` | Enable/disable physical drag mode |
| `drag_start_record()` | Start recording the path |
| `drag_end_record()` | Stop recording |
| `drag_get_record_data()` | Retrieve recorded `[[encoders],[speeds]]` per joint |
| `drag_get_record_len()` | Number of recorded points |
| `drag_clear_record_data()` | Erase the recording |

**Best for:** Teaching repetitive motions (assembly, sorting) without programming the path manually.

---

## Level 2 — Simple (Python, High School)

> **Library:** [pymycobot on GitHub](https://github.com/elephantrobotics/pymycobot) · [Full API reference](https://github.com/elephantrobotics/pymycobot/blob/main/docs/MyCobot_280_en.md)  
> **Community:** [Python joint control thread](https://community.m5stack.com/topic/4299/control-the-joint-on-mycobot-280-in-python)

Write Python scripts on your PC to control the arm over a USB-C serial connection. The `pymycobot` library handles all the serial framing — you call plain Python methods and it sends the right bytes to the M5Stack base, which forwards commands to the Atom end-effector. Response time is fast enough for most automation tasks.

---

### Install

```bash
pip install pymycobot --upgrade
```

---

### Connect

```python
from pymycobot import MyCobot280, utils

# Find your port automatically
print(utils.get_port_list())           # list all available serial ports
print(utils.detect_port_of_basic())    # auto-detect the M5 port

# Connect
mc = MyCobot280("/dev/ttyUSB0", 115200)   # Linux
mc = MyCobot280("COM3", 115200)           # Windows
```

---

### Moving the Arm — Joints

The arm has 6 joints numbered 1–6 from base to wrist. You command each joint by target angle in degrees and a speed (1–100, where 100 is fastest). The arm moves all commanded joints simultaneously and tries to arrive at the same time.

```python
mc.send_angles([0, 0, 0, 0, 0, 0], 50)        # move all joints to 0° (home)
mc.send_angle(1, 90, 30)                        # move joint 1 to 90° at speed 30
mc.sync_send_angles([0, -30, 0, 0, 0, 0], 40)  # blocking: script waits until done
angles = mc.get_angles()                        # read current joint angles
```

| Method | Parameters | Returns | Description |
|--------|-----------|---------|-------------|
| `get_angles()` | — | list[6 float] | Current angles of all 6 joints |
| `send_angle(id, degree, speed)` | id(1–6), degree, speed | 1 | Move single joint |
| `send_angles(angles, speed)` | list[6], speed(1–100) | 1 | Move all joints simultaneously |
| `sync_send_angles(angles, speed, timeout)` | list[6], speed, timeout=15s | 1 | Blocking move — waits until reached |

---

### Moving the Arm — Coordinates

Instead of specifying joint angles, you tell the arm where you want the end-effector to be in 3D space using `[x, y, z, rx, ry, rz]` — position in mm and rotation in degrees. The arm solves the joint angles internally (inverse kinematics). Mode `0` = joint-interpolated (faster, curved path). Mode `1` = linear straight-line path through space.

```python
mc.send_coords([150, 0, 200, 0, 0, 0], 50, 1)  # move end-effector to XYZ in a straight line
mc.send_coord(3, 150, 40)                        # move Z axis only, leave others unchanged
coords = mc.get_coords()                         # read current end-effector position
```

| Method | Parameters | Returns | Description |
|--------|-----------|---------|-------------|
| `get_coords()` | — | list[6 float] | Current pose [x,y,z,rx,ry,rz] |
| `send_coord(id, coord, speed)` | id(1–6), value, speed | 1 | Move single axis |
| `send_coords(coords, speed, mode)` | list[6], speed, mode(0/1) | 1 | Move to pose |
| `sync_send_coords(coords, speed, mode, timeout)` | list[6], speed, mode, timeout=15s | 1 | Blocking move |

---

### Stop / Pause / Resume

```python
mc.stop()      # stop all motion immediately
mc.pause()     # pause mid-move (can resume)
mc.resume()    # continue after pause
mc.is_moving() # 1=moving, 0=still, -1=disconnected
```

| Method | Returns | Description |
|--------|---------|-------------|
| `pause()` | 1/0/-1 | Pause current motion |
| `resume()` | 1 | Resume paused motion |
| `stop()` | 1/0/-1 | Stop all motion |
| `is_paused()` | 1/0/-1 | Check pause state |
| `is_moving()` | 1/0/-1 | Check if arm is moving |
| `is_in_position(data, flag)` | 1/0/-1 | Verify position; flag: 0=joints, 1=coords |

---

### Gripper Control

A gripper attaches to the end-effector's tool port and is controlled through the same serial connection. Position is expressed as a percentage (0=fully closed, 100=fully open). Four gripper types are supported via the `type` parameter.

> **Gripper types:** `1`=adaptive, `2`=nimble 5-finger, `3`=parallel, `4`=flexible

```python
mc.set_gripper_state(1, 50, 1)    # close adaptive gripper at speed 50
mc.set_gripper_state(0, 50, 1)    # open
mc.set_gripper_value(50, 30, 1)   # half-open at speed 30
print(mc.get_gripper_value())      # 0=closed, 100=fully open
```

| Method | Parameters | Returns | Description |
|--------|-----------|---------|-------------|
| `set_gripper_state(flag, speed, type)` | flag(0=open/1=close/254=release), speed, type | 1 | Open/close gripper |
| `set_gripper_value(value, speed, type)` | value(0–100), speed, type | 1 | Set opening percentage |
| `get_gripper_value()` | — | int 0–100 | Current position |
| `is_gripper_moving()` | — | 0/1/-1 | Motion state |
| `set_gripper_calibration()` | — | 1 | Zero the gripper position |
| `init_gripper()` | — | 1 | Initialize gripper |
| `gripper_stop()` | — | 1 | Stop gripper motion |
| `set_HTS_gripper_torque(torque)` | 150–980 | 1/0 | Gripping force |
| `set_gripper_protect_current(current)` | 1–500 | 1 | Overload protection threshold |

---

### LED Light (End Effector)

The Atom board has an RGB LED visible on the wrist. Useful for status indicators, signaling task completion, or error states during a sequence.

```python
mc.set_color(255, 0, 0)     # red — e.g. error / moving
mc.set_color(0, 255, 0)     # green — e.g. idle / done
mc.set_color(0, 0, 255)     # blue — e.g. waiting
mc.set_color(0, 0, 0)       # off
```

---

### IO Pins (End Effector — Atom Board)

The Atom board exposes GPIO pins at the wrist, close to the tool. Use these to trigger external actuators (solenoids, relays) or read sensors (limit switches, photoelectrics) that are mounted near the end-effector.

```python
mc.set_pin_mode(5, 1)          # configure pin 5 as output
mc.set_digital_output(5, 1)    # set pin 5 HIGH
mc.get_digital_input(5)        # read pin 5 state (0 or 1)
mc.set_pwm_output(5, 50, 128)  # 50Hz PWM at 50% duty on pin 5
```

| Method | Parameters | Returns | Description |
|--------|-----------|---------|-------------|
| `set_pin_mode(pin, mode)` | pin, mode(0=in/1=out/2=pullup) | 1 | Configure pin direction |
| `set_digital_output(pin, signal)` | pin, 0/1 | 1 | Set pin HIGH/LOW |
| `get_digital_input(pin)` | pin | 0/1 | Read pin state |
| `set_pwm_output(channel, freq, duty)` | channel, freq, duty(0–256) | 1 | PWM output; 128=50% duty |

### IO Pins (Base — M5Stack)

The M5Stack base also has IO pins, useful for integrating sensors or signals near the robot's mounting point rather than at the wrist.

| Method | Parameters | Returns | Description |
|--------|-----------|---------|-------------|
| `set_basic_output(pin, signal)` | pin, 0/1 | None | Set base output pin |
| `get_basic_input(pin)` | pin | 0/1 | Read base input pin |

---

### Power & Connection State

```python
mc.power_on()
mc.power_off()
mc.is_power_on()              # 1=on, 0=off, -1=unknown
mc.is_controller_connected()  # 1=Atom connected, 0=not, -1=unknown
```

---

### WiFi / TCP Control

The M5Stack has built-in WiFi. Once configured, the arm acts as a TCP server and you connect to it over the network — no USB cable needed. All the same pymycobot methods work identically over the socket connection.

```python
# Step 1: configure WiFi credentials once over USB serial
mc.set_ssid_pwd("MyNetwork", "MyPassword")
mc.set_server_port(9000)

# Step 2: from now on, connect wirelessly
from pymycobot import MyCobot280Socket
mc = MyCobot280Socket("192.168.1.x", 9000)
# all the same methods work over the network
```

| Method | Parameters | Returns | Description |
|--------|-----------|---------|-------------|
| `set_ssid_pwd(ssid, pwd)` | str, str | 1 | Set WiFi credentials |
| `get_ssid_pwd()` | — | (str, str) | Read stored credentials |
| `set_server_port(port)` | int | 1 | Set TCP server port |

---

## Level 3 — Advanced (College / Graduate)

Deep control: motion planning, simulation, firmware-level access, full servo diagnostics, and custom coordinate frames.

---

### ROS / ROS 2 Integration

> **Package:** [elephantrobotics/mycobot_ros](https://github.com/elephantrobotics/mycobot_ros)

ROS wraps the arm in a full robotics middleware stack running on your PC. A ROS driver node opens the serial connection and bridges it to the ROS topic/service system. Other nodes — your code, MoveIt, keyboard teleop — communicate with the arm without touching the hardware directly. The URDF model lets RViz and Gazebo render the arm in 3D, and MoveIt adds collision-aware path planning.

**Requirements:** Ubuntu 20.04, ROS Noetic (or ROS 2 Humble on Ubuntu 22.04)

```bash
# Local setup
cd ~/catkin_ws/src
git clone https://github.com/elephantrobotics/mycobot_ros.git
pip install pymycobot --user
cd ~/catkin_ws && catkin_make
source devel/setup.bash

# Serial port permissions
sudo chmod 777 /dev/ttyUSB0
```

**Docker (no local ROS install needed):**
```bash
docker-compose build ros-noetic
xhost +local:root
docker-compose up ros-noetic
```

**Capabilities:**
- URDF model — exact arm geometry for simulation and collision checking
- RViz visualization — see the real arm's live pose in 3D
- MoveIt — collision-aware motion planning and path execution
- Slider control via `joint_state_publisher_gui`
- Gazebo simulation — virtual arm mirrors real hardware movements
- Keyboard teleoperation node

---

### Kinematics

Forward kinematics answers: *"given these joint angles, where is the end-effector in space?"* Inverse kinematics answers the reverse: *"to reach this position in space, what angles do each joint need to be?"* The arm's onboard solver handles IK — you pass in the target pose and current joint state, and it returns the required joint angles (or fails if the target is unreachable).

```python
# Forward: joint angles → Cartesian pose
coords = mc.angles_to_coords([0, -30, 0, 0, 0, 0])

# Inverse: target pose + current state → joint angles
angles = mc.solve_inv_kinematics(
    [150, 0, 200, 0, 0, 0],   # target [x,y,z,rx,ry,rz]
    mc.get_angles()            # current joint angles (needed as starting guess)
)
```

| Method | Parameters | Returns | Description |
|--------|-----------|---------|-------------|
| `angles_to_coords(angles)` | list[6 float] | list[6 float] | Forward kinematics |
| `solve_inv_kinematics(target, current_angles)` | list[6], list[6] | list[6 float] | Inverse kinematics |

---

### JOG Mode

JOG mode streams continuous motion — the arm keeps moving in a direction until you call `stop()`. Unlike `send_angle()` which moves to a target, JOG has no target: it just moves. Useful for building manual control interfaces like keyboard or joystick teleoperation where the user holds a key and the arm moves continuously.

| Method | Parameters | Returns | Description |
|--------|-----------|---------|-------------|
| `jog_angle(joint_id, direction, speed)` | id(1–6), dir(0=neg/1=pos), speed | 1 | Jog single joint continuously |
| `jog_coord(coord_id, direction, speed)` | id(1–6), dir(0/1), speed | 1 | Jog a Cartesian axis |
| `jog_rpy(end_dir, direction, speed)` | dir(1–3), dir(0/1), speed | 1 | Rotate end-effector around a fixed axis |
| `jog_increment_angle(joint_id, inc, speed)` | id(1–6), inc(float), speed | 1 | Step joint by a fixed angle delta |
| `jog_increment_coord(id, inc, speed)` | id(1–6), inc(float), speed | 1 | Step a Cartesian axis by a fixed delta |

---

### Encoder / Raw Position Control

Each servo has a 12-bit absolute encoder (0–4096 counts) that tracks position within the joint's physical range. Encoder control bypasses the degree-based angle API and works directly in raw counts — useful for reproducible high-precision positioning, or when you need to avoid floating-point angle conversion.

| Method | Parameters | Returns | Description |
|--------|-----------|---------|-------------|
| `get_encoder(joint_id)` | id(1–6) | int | Read joint encoder value |
| `get_encoders()` | — | list[6 int] | All joint encoders |
| `set_encoder(joint_id, encoder, speed)` | id(1–6), enc(0–4096), speed | 1 | Move joint to encoder count |
| `set_encoders(encoders, speed)` | list[6], speed | 1 | Move all joints to encoder counts |

---

### Servo Motor Control (Low-Level)

Normally you won't need this — the angle and coordinate APIs handle everything. Use it for: re-zeroing a joint after disassembly (`set_servo_calibration`), releasing torque so a joint can be moved by hand (`release_servo`), reading or writing internal servo registers for custom PID tuning, or triggering an emergency buffered stop.

```python
mc.set_servo_calibration(1)    # set current position of joint 1 as its zero point
mc.release_servo(1)            # disable torque on joint 1 — it goes limp
mc.focus_servo(1)              # re-enable torque on joint 1
mc.joint_brake(1)              # emergency stop with deceleration buffer
```

| Method | Parameters | Returns | Description |
|--------|-----------|---------|-------------|
| `is_servo_enable(servo_id)` | id(1–6) | 1/0/-1 | Joint connection state |
| `is_all_servo_enable()` | — | 1/0/-1 | All joints state |
| `set_servo_calibration(servo_id)` | id(1–6) | 1 | Set current position as zero |
| `release_servo(servo_id)` | id(1–6) | 1/0/-1 | Disable joint torque |
| `focus_servo(servo_id)` | id(1–6) | 1/0/-1 | Enable joint torque |
| `release_all_servos()` | — | 1 | Disable all torque |
| `focus_all_servos()` | — | 1 | Enable all torque |
| `set_servo_data(servo_id, data_id, value, mode)` | id, data_id, val(0–4096), mode(0/1) | 1 | Write servo register; mode: 0=1 byte, 1=2 byte |
| `get_servo_data(servo_id, data_id, mode)` | id, data_id, mode(0/1) | int | Read servo register |
| `joint_brake(joint_id)` | id(1–6) | 1 | Emergency stop with buffer |

---

### Servo Health Monitoring

Poll servo health during long-running tasks or after unexpected stops. Temperatures above ~70°C indicate thermal stress and the joint may shut down. Voltages outside 10–24V suggest a power supply issue. The status array gives a full picture per joint — any value of `1` means a fault on that axis.

```python
temps  = mc.get_servo_temps()      # [°C per joint]
volts  = mc.get_servo_voltages()   # [V per joint], normal range < 24V
status = mc.get_servo_status()     # [[volt,sensor,temp,current,angle,overload] per joint]
# all status fields: 0=ok, 1=fault
```

| Method | Returns | Description |
|--------|---------|-------------|
| `get_servo_speeds()` | list | Joint velocities (steps/s) |
| `get_servo_voltages()` | list | Joint voltages |
| `get_servo_temps()` | list | Joint temperatures (°C) |
| `get_servo_status()` | list[6][6] | `[voltage, sensor, temp, current, angle, overload]` per joint |

---

### Joint Limits (Custom Constraints)

The arm ships with factory angle limits (see Appendix A). You can tighten them to create a software-defined safe zone — for example, restricting all joints to operate only within the upper hemisphere above a table. These limits are enforced by the controller firmware, not just the Python library, so they apply regardless of how commands are sent.

```python
mc.set_joint_min(1, -90)         # restrict joint 1: minimum -90°
mc.set_joint_max(1, 90)          # restrict joint 1: maximum +90°
print(mc.get_joint_min_angle(1))
print(mc.get_joint_max_angle(1))
```

| Method | Parameters | Returns | Description |
|--------|-----------|---------|-------------|
| `get_joint_min_angle(joint_id)` | id(1–6) | float | Current minimum limit |
| `get_joint_max_angle(joint_id)` | id(1–6) | float | Current maximum limit |
| `set_joint_min(id, angle)` | id(1–6), angle | 1 | Set custom minimum |
| `set_joint_max(id, angle)` | id(1–6), angle | 1 | Set custom maximum |

---

### Coordinate System Configuration

By default, coordinates are measured from the arm's base (world frame) to the center of the mounting flange (flange frame). If you attach a tool (gripper, camera), define a tool frame offset so coordinates refer to the tip of the tool instead of the flange. A world frame lets you shift the origin if the arm is mounted at an offset within a larger workcell.

| Method | Parameters | Returns | Description |
|--------|-----------|---------|-------------|
| `set_tool_reference(coords)` | list[6] | 1 | Define tool frame offset from flange [x,y,z,rx,ry,rz] |
| `get_tool_reference()` | — | list[6 float] | Current tool frame |
| `set_world_reference(coords)` | list[6] | 1 | Define world frame origin |
| `get_world_reference()` | — | list[6 float] | Current world frame |
| `set_reference_frame(type)` | 0=base / 1=tool | 1 | Which frame coordinates are expressed in |
| `get_reference_frame()` | — | list[6 float] | Active frame |
| `set_movement_type(type)` | 0=moveJ / 1=moveL | 1 | Default path interpolation |
| `get_movement_type()` | — | 0/1 | Current interpolation style |
| `set_end_type(end)` | 0=flange / 1=tool | 1 | What the end-effector point refers to |
| `get_end_type()` | — | 0/1 | Current end frame |

---

### Execution Mode & Queue Control

Controls how the arm handles incoming commands when multiple arrive quickly. In queue mode, commands execute in order — good for smooth multi-step sequences. In refresh mode, each new command immediately cancels and replaces the current one — essential for real-time tracking (e.g. following a camera target) where stale queued commands cause lag.

| Method | Parameters | Returns | Description |
|--------|-----------|---------|-------------|
| `set_fresh_mode(mode)` | 1=latest-first / 0=queue | 1 | Command execution order |
| `get_fresh_mode()` | — | 0/1 | Current mode |
| `set_vision_mode(mode)` | 0/1 | 1 | High-frequency refresh for vision tracking |
| `clear_queue()` | — | 1 | Flush all buffered commands |
| `check_async_or_sync()` | — | 1=sync / 0=async | Whether calls block or return immediately |

---

### System Status & Diagnostics

Check firmware version at the start of a session — mismatched versions between the Basic and Atom boards cause subtle, hard-to-reproduce bugs. `read_next_error()` returns a per-joint fault array; poll it periodically during long tasks to detect connection drops or servo faults before they cause an unexpected stop.

```python
print(mc.get_system_version())
print(mc.get_error_information())    # see Appendix C for code meanings
mc.clear_error_information()
errors = mc.read_next_error()        # list of 6: 0=ok, 1=disconnect, 2=unstable, 3=fault
```

| Method | Returns | Description |
|--------|---------|-------------|
| `get_system_version()` | str | Atom firmware version |
| `get_basic_version()` | float | M5 base firmware version |
| `get_modify_version()` | int | Correction version |
| `get_error_information()` | int 0–34 | Error code (see Appendix C) |
| `clear_error_information()` | None | Reset error state |
| `get_reboot_count()` | int | Number of restarts since power-on |
| `read_next_error()` | list[6] | Per-joint: 0=normal, 1=disconnect, 2=unstable, 3=fault |

---

### Sensors & Transparency Mode

The ToF (Time-of-Flight) distance sensor can be attached to the end-effector to measure distance to objects in front of the tool — useful for detecting when the arm is close to a target without making contact. Transparent transmission mode passes raw serial bytes through the arm to a device attached at the end-effector's serial port, enabling custom serial accessories.

| Method | Parameters | Returns | Description |
|--------|-----------|---------|-------------|
| `get_tof_distance()` | — | int (mm) | ToF distance sensor reading |
| `set_transponder_mode(mode)` | 0/1 | 1 | Enable/disable serial passthrough |
| `get_transponder_mode()` | — | 0/1 | Current passthrough mode |

---

### Arduino / ESP32 Firmware (Standalone)

> **IDE:** Arduino IDE with [M5Stack board support](https://docs.m5stack.com/en/arduino/arduino_ide)

Flash custom firmware directly to the M5Stack ESP32 for fully standalone operation — no PC, no USB cable, no Python. The ESP32 runs your code on power-up and communicates with the Atom end-effector using the same serial byte protocol that pymycobot uses, so you can replicate any API command at the byte level. This is the path for hard real-time control loops, custom sensor fusion, or deploying the arm in a product.

**Use when:**
- The arm needs to run autonomously without a host PC
- You need microsecond-level timing that Python's serial overhead can't provide
- You want to integrate directly with M5Stack's buttons, screen, IMU, or other modules
- You're building a final product, not a prototype

---

### Other Language SDKs

> **Docs for all:** [Official Development Guide](https://docs.elephantrobotics.com/docs/mycobot-m5-en/)

All three mirror the pymycobot API — the same method names and parameters, just in the target language. Useful when integrating the arm into an existing application written in one of these languages, or when you need tighter performance than Python allows.

| Language | Connection | Notes |
|----------|------------|-------|
| **C++** | USB serial | Included as nodes in `mycobot_ros`; also standalone library |
| **C#** | USB serial / TCP | Windows and .NET applications |
| **JavaScript** | USB serial / TCP | Web-based dashboards and browser control panels |

---

## Appendix A — Joint Ranges

| Joint | Min | Max | Notes |
|-------|-----|-----|-------|
| J1 | -168° | +168° | Base rotation |
| J2 | -135° | +135° | Shoulder |
| J3 | -150° | +150° | Elbow |
| J4 | -145° | +145° | Wrist pitch |
| J5 | -155° | +155° | Wrist roll (some units ±160°) |
| J6 | -180° | +180° | End rotation |

---

## Appendix B — Workspace Limits

| Axis | Range |
|------|-------|
| X | -281.45 to +281.45 mm |
| Y | -281.45 to +281.45 mm |
| Z | -70 to +412.67 mm |
| RX | -180° to +180° |
| RY | -180° to +180° |
| RZ | -180° to +180° |

---

## Appendix C — Error Codes

Returned by `get_error_information()`:

| Code | Meaning |
|------|---------|
| 0 | No error |
| 1–6 | Joint 1–6 beyond angle limit |
| 16 | Collision detected (joints 1–3) |
| 17 | Collision detected (joints 4–6) |
| 18 | Collision detected (end effector) |
| 19 | Collision detected (all) |
| 32 | Inverse kinematics failed — no solution exists |
| 33 | Linear motion planning failed |
| 34 | Linear motion planning failed — joint limit hit |

---

## Appendix D — All Control Methods Comparison

| Method | Level | Language | Connection | Best For |
|--------|-------|----------|------------|----------|
| **myBlockly** | Easy | Visual blocks | USB | Learning, sequencing without code |
| **UIFlow** | Easy | MicroPython visual | WiFi | Standalone M5Stack projects |
| **Drag Teaching** | Easy | Physical | — | Recording motion paths by demonstration |
| **pymycobot** | Simple | Python | USB / WiFi | Scripting, automation, rapid prototyping |
| **myCobot_ros** | Advanced | C++/Python | USB | Motion planning, simulation, multi-robot |
| **C++ SDK** | Advanced | C++ | USB | Embedded, performance-critical applications |
| **C# SDK** | Advanced | C# | USB / TCP | Windows/.NET applications |
| **JavaScript** | Advanced | JS | USB / TCP | Web-based control panels |
| **Arduino / ESP32** | Advanced | C/C++ | Direct on chip | Standalone firmware, real-time control |

---

## References

All links used throughout this document.

### Elephant Robotics — Official

| Resource | URL |
|----------|-----|
| Official Docs — myCobot 280 M5Stack (EN) | https://docs.elephantrobotics.com/docs/mycobot-m5-en/ |
| myStudio — firmware & calibration tool | https://github.com/elephantrobotics/myStudio |
| Elephant Robotics website | https://www.elephantrobotics.com/en/mycobot-en/ |
| Support email | support@elephantrobotics.com |

### Python SDK

| Resource | URL |
|----------|-----|
| pymycobot — GitHub | https://github.com/elephantrobotics/pymycobot |
| pymycobot — PyPI | https://pypi.org/project/pymycobot/ |
| pymycobot — MyCobot 280 API reference (EN) | https://github.com/elephantrobotics/pymycobot/blob/main/docs/MyCobot_280_en.md |
| pymycobot — All API docs index | https://github.com/elephantrobotics/pymycobot/blob/main/docs/README.md |

### ROS

| Resource | URL |
|----------|-----|
| mycobot_ros — ROS 1 & ROS 2 package | https://github.com/elephantrobotics/mycobot_ros |

### Arduino / M5Stack

| Resource | URL |
|----------|-----|
| Arduino IDE + M5Stack board support | https://docs.m5stack.com/en/arduino/arduino_ide |
| M5Stack Community — Elephant Robotics | https://community.m5stack.com/user/elephantrobotics |
| Python joint control thread (M5Stack Community) | https://community.m5stack.com/topic/4299/control-the-joint-on-mycobot-280-in-python |

### Product Pages

| Resource | URL |
|----------|-----|
| myCobot 280 — shop | https://shop.elephantrobotics.com/collections/mycobot-280 |
| myCobot 280 — Robots Guide overview | https://robotsguide.com/robots/mycobot |
| myCobot 280 — Amazon listing | https://www.amazon.com/dp/B0C2CXTP52 |
