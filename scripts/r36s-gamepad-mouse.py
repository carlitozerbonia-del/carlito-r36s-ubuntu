#!/usr/bin/env python3
"""R36S Gamepad to Desktop Mouse/Keyboard daemon (evdev + uinput).

Maps left analog stick -> mouse pointer, right analog stick -> scroll,
D-pad -> arrow keys, A/R1 -> left click, B/L1 -> right click,
X -> Enter, Y -> Backspace, Start -> Super, Select -> Esc.
Press Select + Start together to toggle desktop mouse mode on/off.
"""
import time
import sys
import select
from evdev import InputDevice, UInput, ecodes as e, list_devices

MOUSE_SPEED = 14.0
DEADZONE = 0.18

CAPABILITIES = {
    e.EV_KEY: [
        e.BTN_LEFT, e.BTN_RIGHT, e.BTN_MIDDLE,
        e.KEY_UP, e.KEY_DOWN, e.KEY_LEFT, e.KEY_RIGHT,
        e.KEY_ENTER, e.KEY_BACKSPACE, e.KEY_ESC, e.KEY_LEFTMETA,
    ],
    e.EV_REL: [e.REL_X, e.REL_Y, e.REL_WHEEL, e.REL_HWHEEL],
}


def find_gamepad():
    for path in sorted(list_devices()):
        try:
            dev = InputDevice(path)
            name = (dev.name or "").lower()
            if "virtual" in name:
                continue
            caps = dev.capabilities(absinfo=False)
            if name == "r36s_gamepad" or "gamepad" in name or "odroidgo" in name or (
                e.EV_ABS in caps and e.EV_KEY in caps and e.BTN_SOUTH in caps[e.EV_KEY]
            ):
                return dev
        except Exception:
            continue
    return None


def norm_axis(val, info):
    mid = (info.max + info.min) / 2.0
    half = max((info.max - info.min) / 2.0, 1.0)
    n = (val - mid) / half
    if abs(n) < DEADZONE:
        return 0.0
    sign = 1.0 if n > 0 else -1.0
    return sign * ((abs(n) - DEADZONE) / (1.0 - DEADZONE))


def main():
    ui = UInput(CAPABILITIES, name="r36s-virtual-mouse-kbd")
    while True:
        dev = find_gamepad()
        if dev is None:
            time.sleep(2.0)
            continue
        print(f"Attached to {dev.path} ({dev.name})", flush=True)
        abs_codes = dev.capabilities(absinfo=False).get(e.EV_ABS, [])
        abs_info = {code: dev.absinfo(code) for code in (e.ABS_X, e.ABS_Y, e.ABS_RX, e.ABS_RY) if code in abs_codes}
        axes = {e.ABS_X: 0.0, e.ABS_Y: 0.0, e.ABS_RX: 0.0, e.ABS_RY: 0.0}
        held_select = False
        held_start = False
        toggle_lock = False
        active = True
        scroll_acc_y = 0.0
        scroll_acc_x = 0.0

        try:
            while True:
                r, _, _ = select.select([dev.fd], [], [], 0.016)
                if r:
                    for ev in dev.read():
                        if ev.type == e.EV_KEY:
                            if ev.code == e.BTN_SELECT:
                                held_select = bool(ev.value)
                            elif ev.code == e.BTN_START:
                                held_start = bool(ev.value)
                            if held_select and held_start:
                                if not toggle_lock:
                                    active = not active
                                    toggle_lock = True
                                    print(f"Gamepad desktop mode: {active}", flush=True)
                                continue
                            if not held_select and not held_start:
                                toggle_lock = False
                            if not active:
                                continue

                            key_map = {
                                e.BTN_SOUTH: e.BTN_LEFT,
                                e.BTN_TR: e.BTN_LEFT,
                                e.BTN_EAST: e.BTN_RIGHT,
                                e.BTN_TL: e.BTN_RIGHT,
                                e.BTN_THUMBL: e.BTN_MIDDLE,
                                e.BTN_DPAD_UP: e.KEY_UP,
                                e.BTN_DPAD_DOWN: e.KEY_DOWN,
                                e.BTN_DPAD_LEFT: e.KEY_LEFT,
                                e.BTN_DPAD_RIGHT: e.KEY_RIGHT,
                                e.BTN_NORTH: e.KEY_ENTER,
                                e.BTN_WEST: e.KEY_BACKSPACE,
                                e.BTN_START: e.KEY_LEFTMETA,
                                e.BTN_SELECT: e.KEY_ESC,
                            }
                            if ev.code in key_map and ev.value in (0, 1):
                                ui.write(e.EV_KEY, key_map[ev.code], ev.value)
                                ui.syn()

                        elif ev.type == e.EV_ABS:
                            if ev.code in abs_info:
                                axes[ev.code] = norm_axis(ev.value, abs_info[ev.code])
                            elif active and ev.code == e.ABS_HAT0X:
                                ui.write(e.EV_KEY, e.KEY_LEFT, 1 if ev.value < 0 else 0)
                                ui.write(e.EV_KEY, e.KEY_RIGHT, 1 if ev.value > 0 else 0)
                                ui.syn()
                            elif active and ev.code == e.ABS_HAT0Y:
                                ui.write(e.EV_KEY, e.KEY_UP, 1 if ev.value < 0 else 0)
                                ui.write(e.EV_KEY, e.KEY_DOWN, 1 if ev.value > 0 else 0)
                                ui.syn()

                if active:
                    dx = int(round(axes[e.ABS_X] * MOUSE_SPEED))
                    dy = int(round(axes[e.ABS_Y] * MOUSE_SPEED))
                    moved = False
                    if dx:
                        ui.write(e.EV_REL, e.REL_X, dx)
                        moved = True
                    if dy:
                        ui.write(e.EV_REL, e.REL_Y, dy)
                        moved = True
                    scroll_acc_y += -axes[e.ABS_RY] * 0.25
                    scroll_acc_x += axes[e.ABS_RX] * 0.25
                    if abs(scroll_acc_y) >= 1.0:
                        sy = int(scroll_acc_y)
                        scroll_acc_y -= sy
                        ui.write(e.EV_REL, e.REL_WHEEL, sy)
                        moved = True
                    if abs(scroll_acc_x) >= 1.0:
                        sx = int(scroll_acc_x)
                        scroll_acc_x -= sx
                        ui.write(e.EV_REL, e.REL_HWHEEL, sx)
                        moved = True
                    if moved:
                        ui.syn()
        except OSError:
            time.sleep(1.0)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(0)
