"""
pymycobot — Pick and Place Sequence
myCobot 280 M5Stack

A complete pick-and-place loop:
  1. Move to position above pick zone
  2. Lower onto object
  3. Grip
  4. Lift
  5. Move to place zone
  6. Lower
  7. Release
  8. Return home
  9. Repeat

Adjust positions to match your physical setup.
All positions: [J1, J2, J3, J4, J5, J6] degrees.

Usage:
    uv run uiflow_example/examples/05_pick_and_place.py
"""

from pymycobot import MyCobot280, utils
import time

# ── Connection ────────────────────────────────────────────────────────────────

PORT = utils.detect_port_of_basic()
if PORT is None:
    PORT = "/dev/ttyACM0"
print(f"Connecting on {PORT}...")
mc = MyCobot280(PORT, 115200)
time.sleep(0.5)

# ── Configuration ─────────────────────────────────────────────────────────────

MOVE_SPEED    = 35
GRIPPER_SPEED = 60
CYCLES        = 3

HOME            = [0,    0,    0,   0,  0, 0]
ABOVE_PICK      = [0,  -45,  -30, -15,  0, 0]
AT_PICK         = [0,  -35,  -50, -20,  0, 0]
ABOVE_PICK_LIFT = [0,  -60,  -20, -10,  0, 0]
ABOVE_PLACE     = [90, -45,  -30, -15,  0, 0]
AT_PLACE        = [90, -35,  -50, -20,  0, 0]

# ── Helpers ───────────────────────────────────────────────────────────────────

def move(angles, speed=MOVE_SPEED, wait=2.5):
    mc.send_angles(angles, speed)
    time.sleep(wait)

def step(label):
    print(f"  {label}")

# ── Safety: home and open gripper before starting ─────────────────────────────

print("Homing...")
mc.set_color(255, 165, 0)
mc.set_gripper_state(0, GRIPPER_SPEED)
move(HOME, wait=3)
mc.set_color(0, 255, 0)
print("Ready.\n")

# ── Main loop ─────────────────────────────────────────────────────────────────

for cycle in range(1, CYCLES + 1):
    print(f"Cycle {cycle}/{CYCLES}")

    step("Approach pick zone")
    mc.set_color(0, 100, 255)
    move(ABOVE_PICK)

    step("Open gripper + lower to object")
    mc.set_gripper_state(0, GRIPPER_SPEED)
    time.sleep(0.5)
    move(AT_PICK, wait=2)

    step("Grip")
    mc.set_color(255, 0, 0)
    mc.set_gripper_state(1, GRIPPER_SPEED)
    time.sleep(1.5)

    step("Lift")
    mc.set_color(255, 100, 0)
    move(ABOVE_PICK_LIFT, wait=2)

    step("Swing to place zone")
    move(ABOVE_PLACE)

    step("Lower to place")
    move(AT_PLACE, wait=2)

    step("Release")
    mc.set_color(0, 255, 0)
    mc.set_gripper_state(0, GRIPPER_SPEED)
    time.sleep(1.5)

    step("Lift from place zone")
    move(ABOVE_PLACE, wait=1.5)

    step("Return home")
    mc.set_color(255, 165, 0)
    move(HOME, wait=3)
    mc.set_color(0, 255, 0)
    print(f"  Cycle {cycle} done.\n")

print(f"Complete — {CYCLES} cycles.")
