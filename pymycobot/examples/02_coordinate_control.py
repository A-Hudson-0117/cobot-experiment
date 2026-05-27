"""
pymycobot — Coordinate Control
myCobot 280 M5Stack

Moves the end-effector to positions in 3D space using XYZ + rotation.
Coordinates: [x, y, z, rx, ry, rz]  units: mm + degrees
Mode: 0 = joint-interpolated (faster), 1 = linear straight-line path

Workspace limits:
  X/Y: ±281.45 mm
  Z:   -70 to +412.67 mm
  RX/RY/RZ: ±180°

Usage:
    uv run uiflow_example/examples/02_coordinate_control.py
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

SPEED = 30
PAUSE = 3.0

# ── Home first (joint mode) before switching to coordinate control ─────────────

print("Homing...")
mc.send_angles([0, 0, 0, 0, 0, 0], 20)
time.sleep(3)

# ── Coordinate moves ──────────────────────────────────────────────────────────

print("Moving to start position...")
mc.send_coords([150, 0, 200, 0, 0, 0], SPEED, 1)
time.sleep(PAUSE)

print("Sweep along X...")
mc.send_coords([200, 0, 200, 0, 0, 0], SPEED, 1)
time.sleep(PAUSE)
mc.send_coords([100, 0, 200, 0, 0, 0], SPEED, 1)
time.sleep(PAUSE)

print("Sweep along Y...")
mc.send_coords([150, 80, 200, 0, 0, 0], SPEED, 1)
time.sleep(PAUSE)
mc.send_coords([150, -80, 200, 0, 0, 0], SPEED, 1)
time.sleep(PAUSE)

print("Moving down/up on Z...")
mc.send_coords([150, 0, 120, 0, 0, 0], SPEED, 1)
time.sleep(PAUSE)
mc.send_coords([150, 0, 200, 0, 0, 0], SPEED, 1)
time.sleep(PAUSE)

print("Rotating end-effector (RZ)...")
mc.send_coords([150, 0, 200, 0, 0, 90], SPEED, 1)
time.sleep(PAUSE)
mc.send_coords([150, 0, 200, 0, 0, -90], SPEED, 1)
time.sleep(PAUSE)
mc.send_coords([150, 0, 200, 0, 0, 0], SPEED, 1)
time.sleep(PAUSE)

coords = mc.get_coords()
print(f"Final position: {coords}")
print("Done.")
