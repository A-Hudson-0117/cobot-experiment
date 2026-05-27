"""
pymycobot — User Input + LED Control
myCobot 280 M5Stack

Interactively control the end-effector RGB LED from the keyboard.

Commands:
  r         → red
  g         → green
  b         → blue
  o         → orange
  p         → purple
  c         → cyan
  w         → white
  off       → off
  R,G,B     → custom color e.g.  255,0,128
  q         → quit

Usage:
    uv run uiflow_example/examples/03_led_control.py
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

# ── Named colors ──────────────────────────────────────────────────────────────

COLORS = {
    "r":   (255,   0,   0),
    "g":   (  0, 255,   0),
    "b":   (  0,   0, 255),
    "o":   (255, 165,   0),
    "p":   (180,   0, 255),
    "c":   (  0, 200, 255),
    "w":   (255, 255, 255),
    "off": (  0,   0,   0),
}

def set_led(r, g, b):
    mc.set_color(r, g, b)
    print(f"  LED → rgb({r}, {g}, {b})")

# ── Startup ───────────────────────────────────────────────────────────────────

set_led(0, 0, 0)
print()
print("Named : r  g  b  o(range)  p(urple)  c(yan)  w(hite)  off")
print("Custom: R,G,B  e.g. 255,0,128")
print()

# ── Main loop ─────────────────────────────────────────────────────────────────

while True:
    try:
        key = input("> ").strip().lower()
    except (EOFError, KeyboardInterrupt):
        break

    if key == "q":
        break
    elif key in COLORS:
        set_led(*COLORS[key])
    elif "," in key:
        try:
            parts = [int(x.strip()) for x in key.split(",")]
            if len(parts) == 3 and all(0 <= v <= 255 for v in parts):
                set_led(*parts)
            else:
                print("  Need 3 values 0–255, e.g. 255,0,128")
        except ValueError:
            print("  Invalid format — use R,G,B e.g. 255,0,128")
    elif key:
        print(f"  Unknown: '{key}'")

mc.set_color(0, 0, 0)
print("LED off. Done.")
