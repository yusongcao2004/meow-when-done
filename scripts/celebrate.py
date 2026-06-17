#!/usr/bin/env python3
"""meow-when-done — completion celebration overlay.

Pops the cat in the screen centre at 2x, snaps to 1x (0.17s), holds (0.67s),
then grows back to 2x while fading out (1s).

Best-effort: needs python3 with Tk + Pillow. If anything is missing (no display,
no Tk, no Pillow, no image) it exits silently — the meow sound still plays.
Tune with the env vars / constants below.
"""
import os
import sys

try:
    import tkinter as tk
    from PIL import Image, ImageTk
except Exception:
    sys.exit(0)

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.environ.get("MEOW_CELEBRATE_IMG") or os.path.join(HERE, "celebrate.png")
if not os.path.exists(IMG):
    # also try one dir up (when installed as ~/.meow-when-done/celebrate.png)
    alt = os.path.join(os.path.dirname(HERE), "celebrate.png")
    IMG = alt if os.path.exists(alt) else IMG
if not os.path.exists(IMG):
    sys.exit(0)

BASE = int(os.environ.get("MEOW_CELEBRATE_SIZE", "300"))   # 1x display size (px)
ENTER_MS = 170    # 2x -> 1x quick shrink-in
HOLD_MS = 670     # hold at 1x
EXIT_MS = 1000    # 1x -> 2x grow + fade out

try:
    root = tk.Tk()
except Exception:
    sys.exit(0)
root.overrideredirect(True)
root.attributes("-topmost", True)
root.config(bg="white")

sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
src = Image.open(IMG).convert("RGB")
cache = {}


def photo(scale):
    s = max(1, int(BASE * scale))
    if s not in cache:
        cache[s] = ImageTk.PhotoImage(src.resize((s, s), Image.LANCZOS))
    return cache[s], s


label = tk.Label(root, bd=0, highlightthickness=0, bg="white")
label.pack()


def set_alpha(a):
    try:
        root.attributes("-alpha", max(0.0, min(1.0, a)))
    except tk.TclError:
        pass


def show(scale, alpha=1.0):
    ph, s = photo(scale)
    label.config(image=ph)
    label.image = ph
    root.geometry(f"{s}x{s}+{(sw - s) // 2}+{(sh - s) // 2}")
    set_alpha(alpha)


show(2.0, 1.0)   # appear at 2x

EN = 7
for k in range(EN + 1):                                  # 2x -> 1x
    root.after(int(ENTER_MS * k / EN), lambda s=2.0 - k / EN: show(s, 1.0))

start = ENTER_MS + HOLD_MS
EX = 24
for k in range(EX + 1):                                  # 1x -> 2x + fade
    root.after(start + int(EXIT_MS * k / EX),
               lambda s=1.0 + k / EX, a=1.0 - k / EX: show(s, a))

root.after(start + EXIT_MS + 250, root.destroy)
root.mainloop()
