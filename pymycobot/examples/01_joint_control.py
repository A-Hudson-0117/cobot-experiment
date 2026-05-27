"""
pymycobot — Joint Control
myCobot 280 M5Stack

Moves the arm through a sequence of named joint positions over USB serial.

Joint numbering: 1=base, 2=shoulder, 3=elbow, 4=wrist_pitch, 5=wrist_roll, 6=end
Angle range: J1 ±168°, J2 ±135°, J3 ±150°, J4 ±145°, J5 ±155°, J6 ±180°
Speed: 1–100

Usage:
    pip install pymycobot --upgrade
    python 01_joint_control.py

Set PORT below to your serial port:
    Linux:   /dev/ttyUSB0  or  /dev/ttyACM0
    Windows: COM3  (check Device Manager)
"""

from pymycobot import MyCobot280, utils
import time

# ── Connection ────────────────────────────────────────────────────────────────

PORT = utils.detect_port_of_basic()    # auto-detect
if PORT is None:
    PORT = "/dev/ttyACM0"              # fallback — change if needed
    # raise RuntimeError("Could not auto-detect serial port. Set PORT manually.")                                                                                                                                                               
print(f"Using port: {PORT}")

print(f"Connecting on {PORT}...")
mc = MyCobot280(PORT, 115200)
time.sleep(0.5)

# ── Configuration ─────────────────────────────────────────────────────────────

SPEED = 20
PAUSE = 2.5  # seconds to wait for arm to reach position

# Named positions as [J1, J2, J3, J4, J5, J6]
HOME        = [0,    0,   0,   0, 0, 0]
RAISED      = [0,  -45,   0, -45, 0, 0]
REACH_RIGHT = [90,  -30, -60,   0, 0, 0]
REACH_LEFT  = [-90, -30, -60,   0, 0, 0]
REACH_FRONT = [0,   -60, -30, -30, 0, 0]

positions = [HOME, RAISED, REACH_RIGHT, HOME, REACH_LEFT, HOME, REACH_FRONT, HOME]
labels    = ["Home", "Raised", "Right", "Home", "Left", "Home", "Front", "Home"]

# ── Run sequence ──────────────────────────────────────────────────────────────

for pos, label in zip(positions, labels):
    print(f"Moving to: {label}")
    mc.send_angles(pos, SPEED)
    time.sleep(PAUSE)

print("Sequence complete.")
