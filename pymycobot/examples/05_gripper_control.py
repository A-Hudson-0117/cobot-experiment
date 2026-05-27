"""
pymycobot — Gripper Control
myCobot 280 M5Stack

Interactively control the gripper from the keyboard.
Assumes an adaptive gripper (type 1) is attached.

Commands:
  o         → open fully
  c         → close fully
  0–100     → set opening percentage  (e.g. 50 = half open)
  +         → open 10%
  -         → close 10%
  t         → print current gripper value
  q         → quit

Usage:
    uv run uiflow_example/examples/04_gripper_control.py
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

GRIPPER_SPEED = 50
GRIPPER_TYPE  = 1       # 1=adaptive, 2=nimble 5-finger, 3=parallel, 4=flexible
STEP          = 10      # % change per +/- press

# ── Helpers ───────────────────────────────────────────────────────────────────

current_value = 100     # track position locally for +/- stepping

def open_gripper():
    global current_value
    mc.set_gripper_state(0, GRIPPER_SPEED, GRIPPER_TYPE)
    current_value = 100
    print("  Gripper → open (100%)")

def close_gripper():
    global current_value
    mc.set_gripper_state(1, GRIPPER_SPEED, GRIPPER_TYPE)
    current_value = 0
    print("  Gripper → closed (0%)")

def set_value(val):
    global current_value
    val = max(0, min(100, val))
    mc.set_gripper_value(val, GRIPPER_SPEED, GRIPPER_TYPE)
    current_value = val
    print(f"  Gripper → {val}%")

def read_value():
    val = mc.get_gripper_value()
    print(f"  Gripper current: {val}%")

# ── Startup ───────────────────────────────────────────────────────────────────

print("Initializing gripper...")
mc.init_gripper()
time.sleep(1)
open_gripper()
time.sleep(1)

print()
print("o=open  c=close  0–100=set %  +=open 10%  -=close 10%  t=read  q=quit")
print()

# ── Main loop ─────────────────────────────────────────────────────────────────

while True:
    try:
        key = input("> ").strip().lower()
    except (EOFError, KeyboardInterrupt):
        break

    if key == "q":
        break
    elif key == "o":
        open_gripper()
    elif key == "c":
        close_gripper()
    elif key == "+":
        set_value(current_value + STEP)
    elif key == "-":
        set_value(current_value - STEP)
    elif key == "t":
        read_value()
    elif key.isdigit() or (key.lstrip("-").isdigit()):
        try:
            set_value(int(key))
        except ValueError:
            print(f"  Invalid value: '{key}'")
    elif key:
        print(f"  Unknown: '{key}'")

print("Done.")
