"""Draws docs/wiring.svg. Run: python wiring.py"""
from pathlib import Path

W, H = 1000, 860
KEYBOARD = {1: ("Red", "VCC", "3.3V", "#d92b3a"), 3: ("Yellow", "SDA", "GPIO 2", "#f5c518"),
            5: ("White", "SCL", "GPIO 3", "#ffffff"), 9: ("Black", "GND", "Ground", "#111111")}
DISPLAY = {6: ("Black", "GND", "Ground", "#111111"), 11: ("Orange", "RES", "GPIO 17", "#f36c21"),
           17: ("Red", "VCC", "3.3V", "#d92b3a"), 18: ("Purple", "BUSY", "GPIO 24", "#5b4190"),
           19: ("Yellow", "SDA", "GPIO 10", "#f5c518"), 22: ("White", "D/C", "GPIO 25", "#ffffff"),
           23: ("Green", "SCL", "GPIO 11", "#0f8a67"), 24: ("Blue", "CS", "GPIO 8", "#1f55b5")}
TOP, STEP = 108, 54
out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Segoe UI, Helvetica, Arial, sans-serif" role="img" aria-label="Wiring of the keyboard and display to the Raspberry Pi header">',
       f'<rect width="{W}" height="{H}" fill="#fff"/>']


def text(x, y, s, size=18, anchor="middle", weight=400, fill="#1a1a1a"):
    out.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{fill}">{s}</text>')


text(500, 38, "SD card end", 22, weight=600)
text(400, 68, "Board middle", 16, "end", fill="#555")
text(600, 68, "Board edge", 16, "start", fill="#555")
out.append(f'<rect x="436" y="{TOP-32}" width="128" height="{12*STEP+64}" rx="8" fill="#2b2b2b"/>')
for pin in range(1, 27):
    odd = pin % 2
    x, y = 468 if odd else 532, TOP + (pin - 1) // 2 * STEP
    wire = KEYBOARD.get(pin) or DISPLAY.get(pin)
    if wire:
        name, signal, gpio, color = wire
        end, side, tx = (330, "end", 318) if odd else (670, "start", 682)
        out.append(f'<path d="M{x} {y}H{end}" stroke="#777" stroke-width="14"/><path d="M{x} {y}H{end}" stroke="{color}" stroke-width="10"/>')
        text(tx, y - 2, f"{name} – {signal}", 19, side, 600)
        text(tx, y + 18, gpio, 15, side, fill="#555")
        kb, bx = pin in KEYBOARD, 60 if odd else 840
        ink = "#0b6b50" if kb else "#2f4aa0"
        out.append(f'<rect x="{bx}" y="{y-14}" width="100" height="28" rx="14" fill="{"#e1f3ec" if kb else "#e8ecfa"}" stroke="{ink}"/>')
        text(bx + 50, y + 5, "Keyboard" if kb else "Display", 15, weight=600, fill=ink)
    color = wire[3] if wire else "#5e5e5e"
    out.append(f'<circle cx="{x}" cy="{y}" r="22" fill="{color}"' + (' stroke="#fff" stroke-width="2.5"' if wire else "") + "/>")
    text(x, y + 6, pin, 17, weight=600, fill="#111" if color in ("#f5c518", "#ffffff", "#f36c21") else "#fff")
text(500, TOP + 12 * STEP + 62, "Pins 27 to 40 continue below, not used", 16, fill="#555")
out.append("</svg>")
(Path(__file__).resolve().parents[2] / "wiring.svg").write_text("\n".join(out), encoding="utf-8", newline="\n")
