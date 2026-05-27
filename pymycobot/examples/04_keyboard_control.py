"""
pymycobot — Keyboard Control
myCobot 280 M5Stack

Uses keyboard input to trigger arm moves from the terminal.
Commands fire immediately — no waiting for the arm to finish.
Sending a new command while moving redirects the arm to the new target.

Controls:
  a     → Position A (reach forward)
  b     → Position B (reach right)
  h     → Home + open gripper
  s     → Stop (freeze in place)
  pos   → Print current joint angles + coordinates
  q     → Quit

Usage:
    uv run uiflow_example/examples/04_button_control.py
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

SPEED = 35

POSITION_A = [0,    -45, -60, -15, 0, 0]   # reach forward low
POSITION_B = [90,   -30, -60, -15, 0, 0]   # reach right
HOME       = [0,      0,   0,   0, 0, 0]

# ── Move helpers ──────────────────────────────────────────────────────────────

def go_home():
    mc.set_color(0, 255, 0)         # green
    mc.set_gripper_state(0, 50)
    mc.send_angles(HOME, SPEED)
    print("→ Home")

def go_position_a():
    mc.set_color(0, 200, 255)       # cyan
    mc.send_angles(POSITION_A, SPEED)
    print("→ Position A")

def go_position_b():
    mc.set_color(180, 0, 255)       # purple
    mc.send_angles(POSITION_B, SPEED)
    print("→ Position B")

def print_position():
    angles = mc.get_angles()
    coords = mc.get_coords()
    print(f"  angles: {angles}")
    print(f"  coords: {coords}")

# ── Startup ───────────────────────────────────────────────────────────────────

go_home()
print("\n[a] Pos A  [b] Pos B  [h] Home  [s] Stop  [pos] Print position  [q] Quit\n")

# ── Main loop ─────────────────────────────────────────────────────────────────

while True:
    try:
        key = input("> ").strip().lower()
    except (EOFError, KeyboardInterrupt):
        break

    if key == "a":
        go_position_a()
    elif key == "b":
        go_position_b()
    elif key == "h":
        go_home()
    elif key == "s":
        mc.stop()
        mc.set_color(255, 0, 0)
        print("→ Stopped")
    elif key == "pos":
        print_position()
    elif key == "q":
        break
    elif key:
        print(f"  Unknown: '{key}' — use a / b / h / s / pos / q")

print("Quitting.")
