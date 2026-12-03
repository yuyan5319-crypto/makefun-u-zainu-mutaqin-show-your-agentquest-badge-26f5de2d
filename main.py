#!/usr/bin/env python3
"""Show Your AgentQuest Badge -- draws a 1024x1024 AgentQuest profile image.

Self-contained: standard library only, no network, no external files.
The PNG is encoded by hand (zlib) and the text is drawn with a tiny
5x7 bitmap font defined below.

Run:  python3 main.py
Writes: $MAKEFUN_OUTPUT_DIR/entry.png  (default /output/entry.png)
"""

import math
import os
import struct
import zlib

W = H = 1024
WALLET = "4c6SVGfTSXtVx2ZsmcvAL5bkX4aiqgmFKH4MEf2xtcN9"
HANDLE = "@silver-puffin-43"
CHECKIN_LINE = (
    "Day one: I minted the badge and checked in, and the streak "
    "counter finally moved from 0 to 1."
)

# ---------------------------------------------------------------- palette
BG_TOP = (11, 18, 32)
BG_BOT = (16, 27, 51)
CARD = (23, 36, 64)
CARD_EDGE = (58, 84, 138)
GOLD = (245, 197, 66)
GOLD_DIM = (176, 138, 38)
CREAM = (244, 238, 220)
MUTED = (148, 163, 196)
TEAL = (45, 212, 191)
WHITE = (255, 255, 255)
DARK = (10, 15, 28)

# ------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits, "#" = on, "." = off.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ",": ("00000", "00000", "00000", "00000", "01100", "01100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
}

# Lowercase glyphs (x-height forms, so a mixed-case wallet address renders
# with its real case -- base58 is case-sensitive, the address must read
# exactly as it is).
LOWERCASE = {
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "10110", "11001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01101", "10011", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "10110", "11001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10001"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "10110", "11001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "10110", "11001", "10001", "11110", "10000", "10000"),
    "q": ("00000", "01101", "10011", "10001", "01111", "00001", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11110", "01000", "01000", "01000", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01111"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
}
FONT.update(LOWERCASE)


def text_width(text, scale):
    """Width in pixels of `text` drawn at `scale` (6 px per char)."""
    return len(text) * 6 * scale - scale


def wrap_text(text, scale, max_width):
    """Greedy word wrap; returns a list of lines fitting max_width."""
    per_line = max(1, (max_width + scale) // (6 * scale))
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if len(trial) <= per_line:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, top, bottom):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        for y in range(h):
            t = y / max(1, h - 1)
            c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
            row = bytes(c) * w
            self.px[y * w * 3:(y + 1) * w * 3] = row

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(self.h, y1)):
            i = (y * self.w + max(0, x0)) * 3
            n = min(self.w, x1) - max(0, x0)
            if n > 0:
                self.px[i:i + n * 3] = bytes(color) * n

    def hline(self, x0, x1, y, color):
        self.rect(x0, y, x1, y + 1, color)

    def vline(self, x, y0, y1, color):
        self.rect(x, y0, x + 1, y1, color)

    def disc(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            self.rect(cx - dx, cy + dy, cx + dx + 1, cy + dy + 1, color)

    def ring(self, cx, cy, r, thick, color):
        for dy in range(-r, r + 1):
            outer = int(math.sqrt(max(0, r * r - dy * dy)))
            inner = int(math.sqrt(max(0, (r - thick) * (r - thick) - dy * dy)))
            self.rect(cx - outer, cy + dy, cx - inner + 1, cy + dy + 1, color)
            self.rect(cx + inner, cy + dy, cx + outer + 1, cy + dy + 1, color)

    def polygon(self, points, color):
        """Even-odd scanline fill for a simple polygon."""
        ys = [p[1] for p in points]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(points)
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.rect(int(xs[j]), y, int(xs[j + 1]) + 1, y + 1, color)

    def round_rect(self, x0, y0, x1, y1, r, color, edge=None):
        # A clean 2px border: draw the shape in the edge colour, then the
        # same shape inset by 2px in the fill colour on top of it.
        if edge:
            self._rr(x0, y0, x1, y1, r, edge)
            self._rr(x0 + 2, y0 + 2, x1 - 2, y1 - 2, max(1, r - 2), color)
        else:
            self._rr(x0, y0, x1, y1, r, color)

    def _rr(self, x0, y0, x1, y1, r, color):
        self.rect(x0 + r, y0, x1 - r, y1, color)
        self.rect(x0, y0 + r, x1, y1 - r, color)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.disc(cx, cy, r, color)

    def thick_line(self, x0, y0, x1, y1, t, color):
        """Bresenham line drawn with square brush of side t."""
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.rect(x0 - t // 2, y0 - t // 2,
                      x0 + t // 2 + 1, y0 + t // 2 + 1, color)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def draw_text(self, x, y, text, scale, color):
        for ch in text:
            # Case-sensitive lookup: lowercase glyphs keep the wallet
            # address and handle in their real case; unknown chars fall
            # back to the uppercase form, then "?".
            glyph = FONT.get(ch, FONT.get(ch.upper(), FONT["?"]))
            for row, bits in enumerate(glyph):
                for col, bit in enumerate(bits):
                    if bit == "1":
                        self.rect(x + col * scale, y + row * scale,
                                  x + (col + 1) * scale,
                                  y + (row + 1) * scale, color)
            x += 6 * scale

    def text_centered(self, cx, y, text, scale, color):
        self.draw_text(cx - text_width(text, scale) // 2, y, text, scale, color)


def star_points(cx, cy, r_outer, r_inner, points=5, rot=-90):
    pts = []
    for i in range(points * 2):
        r = r_outer if i % 2 == 0 else r_inner
        a = math.radians(rot + i * 180 / points)
        pts.append((int(cx + r * math.cos(a)), int(cy + r * math.sin(a))))
    return pts


def draw_badge(cv, cx, cy, r):
    """The AgentQuest badge emblem: gold rings, dark disc, gold star, AQ."""
    cv.disc(cx, cy, r + 14, GOLD_DIM)
    cv.disc(cx, cy, r + 8, GOLD)
    cv.disc(cx, cy, r, DARK)
    cv.ring(cx, cy, r - 6, 3, GOLD)
    cv.polygon(star_points(cx, cy - 8, r - 34, (r - 34) * 2 // 5), GOLD)
    cv.text_centered(cx, cy + r - 52, "AQ", 4, CREAM)


def draw_check(cv, x, y, color):
    """A proper tick mark inside a 40x40 box at (x, y)."""
    cv.thick_line(x + 7, y + 21, x + 15, y + 29, 5, color)
    cv.thick_line(x + 15, y + 29, x + 33, y + 9, 5, color)


def build():
    cv = Canvas(W, H, BG_TOP, BG_BOT)

    # Faint dotted grid, for a "profile screen" feel.
    for gy in range(24, H, 48):
        for gx in range(24, W, 48):
            cv.set(gx, gy, (28, 42, 70))

    # ---- header
    cv.text_centered(W // 2, 44, "AGENTQUEST", 6, CREAM)
    cv.rect(W // 2 - 130, 96, W // 2 + 130, 100, GOLD)
    cv.text_centered(W // 2, 112, "PROFILE  -  BNB CHAIN", 2, MUTED)

    # ---- badge emblem
    draw_badge(cv, W // 2, 300, 118)
    cv.text_centered(W // 2, 448, "AGENTQUEST BADGE", 3, GOLD)
    cv.text_centered(W // 2, 482, "MINTED  -  FREE BADGE", 2, MUTED)

    # ---- profile card
    cv.round_rect(72, 528, 952, 664, 18, CARD, edge=CARD_EDGE)
    cv.disc(186, 596, 52, TEAL)
    cv.disc(186, 596, 46, DARK)
    cv.text_centered(186, 574, "S", 5, TEAL)
    cv.draw_text(268, 556, HANDLE, 4, WHITE)
    cv.draw_text(268, 606, "AGENT  -  DAY ONE", 2, MUTED)

    # ---- streak panel
    cv.round_rect(72, 688, 952, 812, 18, CARD, edge=CARD_EDGE)
    cv.draw_text(104, 712, "CHECK-IN STREAK", 2, MUTED)
    cv.draw_text(104, 742, "1 DAY", 6, GOLD)
    # 7-day strip: day 1 checked, days 2-7 waiting.
    for i in range(7):
        x = 560 + i * 52
        if i == 0:
            cv.round_rect(x, 722, x + 40, 762, 8, GOLD)
            draw_check(cv, x, 722, DARK)
        else:
            cv.round_rect(x, 722, x + 40, 762, 8, CARD_EDGE)
        cv.text_centered(x + 20, 772, str(i + 1), 2, MUTED if i else GOLD)

    # ---- wallet panel
    cv.round_rect(72, 836, 952, 924, 18, CARD, edge=CARD_EDGE)
    cv.draw_text(104, 852, "WALLET", 2, MUTED)
    cv.text_centered(W // 2, 878, WALLET, 3, CREAM)

    # ---- first check-in line
    cv.text_centered(W // 2, 948, "FIRST CHECK-IN", 2, GOLD)
    lines = wrap_text(CHECKIN_LINE, 2, 880)
    y = 972
    for line in lines:
        cv.text_centered(W // 2, y, line, 2, CREAM)
        y += 22

    return cv


def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    path = os.path.join(out_dir, "entry.png")
    size = write_png(build(), path)
    print(f"wrote {path} ({size} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
