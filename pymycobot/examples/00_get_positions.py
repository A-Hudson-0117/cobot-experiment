"""
pymycobot — Get Current Positions
myCobot 280 M5Stack

Reads and prints the arm's current state:
  - Joint angles (degrees)
  - Raw encoder values (0–4096 per joint)
  - End-effector coordinates [x, y, z, rx, ry, rz]
  - Servo health (temps, voltages, status)
  - Firmware version + power state

Usage:
    uv run uiflow_example/examples/00_get_positions.py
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

# ── Read state ────────────────────────────────────────────────────────────────

angles   = mc.get_angles()
encoders = mc.get_encoders()
coords   = mc.get_coords()
temps    = mc.get_servo_temps()
volts    = mc.get_servo_voltages()
status   = mc.get_servo_status()
version  = mc.get_system_version()
powered  = mc.is_power_on()

# ── Display ───────────────────────────────────────────────────────────────────

joints = ["J1 (base)", "J2 (shoulder)", "J3 (elbow)", "J4 (wrist pitch)", "J5 (wrist roll)", "J6 (end)"]
axes   = ["x (mm)", "y (mm)", "z (mm)", "rx (°)", "ry (°)", "rz (°)"]

print()
print("── Firmware ─────────────────────────────")
print(f"  Version : {version}")
print(f"  Power   : {'on' if powered == 1 else 'off' if powered == 0 else 'unknown'}")

print()
print("── Joint Angles ─────────────────────────")
for name, angle in zip(joints, angles or []):
    print(f"  {name:<22} {angle:>8.2f}°")

print()
print("── Raw Encoders (0–4096) ────────────────")
for name, enc in zip(joints, encoders or []):
    print(f"  {name:<22} {enc:>6}")

print()
print("── End-Effector Coordinates ─────────────")
for axis, val in zip(axes, coords or []):
    print(f"  {axis:<10} {val:>10.2f}")

print()
print("── Servo Health ─────────────────────────")
print(f"  {'Joint':<22} {'Temp (°C)':>9}  {'Voltage (V)':>11}  {'Status':>6}")
for i, name in enumerate(joints):
    t = temps[i]   if temps   and i < len(temps)   else "?"
    v = volts[i]   if volts   and i < len(volts)   else "?"
    s = status[i]  if status  and i < len(status)  else "?"
    # status per joint is a list [voltage,sensor,temp,current,angle,overload]; any 1 = fault
    fault = any(x == 1 for x in s) if isinstance(s, list) else s != 0
    flag = "FAULT" if fault else "OK"
    print(f"  {name:<22} {str(t):>9}  {str(v):>11}  {flag:>6}")

print()
