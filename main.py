#!/usr/bin/env python3
"""AgentQuest profile image generator.

Draws a 1024x1024 PNG of a day-one AgentQuest profile: a gold badge
emblem, a 1-day check-in streak with a 7-day strip, the entrant's wallet
address and handle, and a short line about the first check-in.

Pure Python 3 standard library: the PNG is encoded by hand (zlib for the
pixel data, struct for the chunk headers) and every letter is plotted
from a small 5x7 bitmap font defined below. No network, no files read,
no third-party packages.

Usage:
    python3 main.py

Writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
"""

import math
import os
import struct
import zlib

# ---------------------------------------------------------------------------
# Canvas
# ---------------------------------------------------------------------------

WIDTH = 1024
HEIGHT = 1024

BG = (13, 20, 38)          # deep navy background
PANEL = (22, 34, 58)       # card background
PANEL_EDGE = (52, 70, 104)  # card border
GOLD = (242, 193, 78)      # badge gold
GOLD_DEEP = (176, 128, 30)  # darker gold for shading
CREAM = (244, 241, 232)    # main text
MUTED = (154, 168, 192)    # secondary text
INK = (26, 20, 8)          # dark text drawn on gold


class Canvas:
    """An RGB pixel buffer with small drawing helpers."""

    def __init__(self, width, height, colour):
        self.width = width
        self.height = height
        self.pixels = bytearray(colour * (width * height))

    def put(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.pixels[i:i + 3] = bytes(colour)

    def rect(self, x, y, w, h, colour):
        for yy in range(max(y, 0), min(y + h, self.height)):
            base = (yy * self.width + max(x, 0)) * 3
            span = min(x + w, self.width) - max(x, 0)
            if span > 0:
                self.pixels[base:base + span * 3] = bytes(colour) * span

    def frame(self, x, y, w, h, colour, thick=2):
        self.rect(x, y, w, thick, colour)
        self.rect(x, y + h - thick, w, thick, colour)
        self.rect(x, y, thick, h, colour)
        self.rect(x + w - thick, y, thick, h, colour)

    def hline(self, x, y, length, colour):
        self.rect(x, y, length, 1, colour)

    def disc(self, cx, cy, radius, colour):
        """Filled circle, drawn one horizontal span per row."""
        for dy in range(-radius, radius + 1):
            dx = int(math.sqrt(radius * radius - dy * dy))
            self.hline(cx - dx, cy + dy, 2 * dx + 1, colour)

    def ring(self, cx, cy, outer, inner, colour):
        self.disc(cx, cy, outer, colour)
        self.disc(cx, cy, inner, BG)

    def thick_line(self, x0, y0, x1, y1, colour, thick=5):
        """A line drawn by stamping small discs along its path."""
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            x = round(x0 + (x1 - x0) * t)
            y = round(y0 + (y1 - y0) * t)
            self.disc(x, y, thick // 2, colour)

    def polygon(self, points, colour):
        """Scanline fill of a simple polygon."""
        top = min(y for _, y in points)
        bottom = max(y for _, y in points)
        count = len(points)
        for y in range(top, bottom + 1):
            crossings = []
            for i in range(count):
                x1, y1 = points[i]
                x2, y2 = points[(i + 1) % count]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    crossings.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            crossings.sort()
            for i in range(0, len(crossings) - 1, 2):
                start = math.ceil(crossings[i])
                end = math.floor(crossings[i + 1])
                if end >= start:
                    self.hline(start, y, end - start + 1, colour)

    def star(self, cx, cy, outer, inner, colour):
        """A five-pointed star, first point at the top."""
        points = []
        for k in range(10):
            angle = -math.pi / 2 + k * math.pi / 5
            radius = outer if k % 2 == 0 else inner
            points.append((round(cx + radius * math.cos(angle)),
                           round(cy + radius * math.sin(angle))))
        self.polygon(points, colour)


# ---------------------------------------------------------------------------
# Bitmap font (5 wide x 7 tall, '.' off, '#' on)
# ---------------------------------------------------------------------------

FONT = {
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    'a': (".....", ".....", ".###.", "....#", ".####", "#...#", ".####"),
    'b': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    'c': (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    'd': ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    'e': (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    'f': ("..##.", ".#..#", ".#...", "####.", ".#...", ".#...", ".#..."),
    'g': (".....", ".####", "#...#", "#...#", ".####", "....#", ".###."),
    'h': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'i': ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
    'j': ("....#", ".....", "..##.", "...#.", "...#.", "...#.", ".##.."),
    'k': ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    'l': (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'm': (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    'n': (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'o': (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    'p': (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    'q': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    'r': (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    's': (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    't': (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    'u': (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    'v': (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'w': (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    'x': (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    'y': (".....", ".....", "#...#", "#...#", ".#.#.", "..#..", ".#..."),
    'z': (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    '0': (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    '-': (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    '@': (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
    '/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '_': (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    '+': (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    '=': (".....", ".....", ".###.", ".....", ".###.", ".....", "....."),
    '#': (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    '&': (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    '%': ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    '*': (".....", ".#.#.", "..#..", ".###.", "..#..", ".#.#.", "....."),
    '$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '[': (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    ']': (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
}

BLANK = (".....",) * 7


def text_width(text, scale):
    """Pixel width of text drawn at the given scale."""
    return len(text) * 6 * scale - scale if text else 0


def draw_text(canvas, x, y, text, scale, colour):
    """Draw text left-aligned at (x, y); returns the x just past the end."""
    for ch in text:
        glyph = FONT.get(ch, BLANK)
        for row, bits in enumerate(glyph):
            for col, bit in enumerate(bits):
                if bit == '#':
                    canvas.rect(x + col * scale, y + row * scale,
                                scale, scale, colour)
        x += 6 * scale
    return x


def draw_text_centred(canvas, y, text, scale, colour):
    draw_text(canvas, (WIDTH - text_width(text, scale)) // 2, y,
              text, scale, colour)


def wrap(text, scale, max_width):
    """Greedy word wrap; returns a list of lines fitting max_width."""
    lines = []
    current = ""
    for word in text.split(" "):
        trial = word if not current else current + " " + word
        if text_width(trial, scale) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


# ---------------------------------------------------------------------------
# PNG encoding (colour type 2, 8-bit RGB, filter 0 on every row)
# ---------------------------------------------------------------------------

def encode_png(canvas):
    def chunk(kind, data):
        block = struct.pack(">I", len(data)) + kind + data
        return block + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    header = struct.pack(">IIBBBBB", canvas.width, canvas.height,
                         8, 2, 0, 0, 0)
    rows = bytearray()
    stride = canvas.width * 3
    for y in range(canvas.height):
        rows.append(0)
        rows += canvas.pixels[y * stride:(y + 1) * stride]
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(bytes(rows), 9))
            + chunk(b"IEND", b""))


# ---------------------------------------------------------------------------
# The profile picture
# ---------------------------------------------------------------------------

WALLET = "4c6SVGfTSXtVx2ZsmcvAL5bkX4aiqgmFKH4MEf2xtcN9"
HANDLE = "@silver-puffin-43"
FIRST_CHECKIN = ("Day one: I minted the free badge on BNB Chain, checked in, "
                 "and my streak moved from 0 to 1.")


def build_image():
    cv = Canvas(WIDTH, HEIGHT, BG)

    # Header ---------------------------------------------------------------
    draw_text_centred(cv, 44, "AGENTQUEST", 5, GOLD)
    draw_text_centred(cv, 94, "PROFILE - DAY 1", 2, MUTED)
    cv.rect(392, 122, 240, 3, GOLD_DEEP)
    cv.disc(384, 123, 4, GOLD)
    cv.disc(640, 123, 4, GOLD)

    # Badge emblem: gold ring, dark disc, gold star, "AQ" monogram ---------
    badge_cx, badge_cy = 512, 318
    cv.disc(badge_cx, badge_cy, 160, GOLD)
    cv.disc(badge_cx, badge_cy, 146, PANEL)
    cv.star(badge_cx, badge_cy, 95, 40, GOLD)
    aq = "AQ"
    draw_text(cv, badge_cx - text_width(aq, 5) // 2,
              badge_cy - 17, aq, 5, INK)

    draw_text_centred(cv, 492, "MINTED FREE ON BNB CHAIN", 2, GOLD)
    draw_text_centred(cv, 528, HANDLE, 4, CREAM)

    # Streak card ----------------------------------------------------------
    cv.rect(92, 580, 840, 156, PANEL)
    cv.frame(92, 580, 840, 156, PANEL_EDGE, 2)
    draw_text(cv, 122, 600, "CHECK-IN STREAK", 3, GOLD)
    big = "1 DAY"
    draw_text(cv, 932 - 28 - text_width(big, 5), 596, big, 5, CREAM)

    strip_y = 688
    for day in range(1, 8):
        cx = 132 + (day - 1) * 126
        if day == 1:
            cv.disc(cx, strip_y, 28, GOLD)
            cv.thick_line(cx - 12, strip_y, cx - 2, strip_y + 10, INK, 5)
            cv.thick_line(cx - 2, strip_y + 10, cx + 14, strip_y - 12, INK, 5)
        else:
            cv.ring(cx, strip_y, 28, 24, MUTED)
            label = str(day)
            draw_text(cv, cx - text_width(label, 2) // 2,
                      strip_y - 7, label, 2, MUTED)

    # Wallet card ----------------------------------------------------------
    cv.rect(92, 752, 840, 90, PANEL)
    cv.frame(92, 752, 840, 90, PANEL_EDGE, 2)
    draw_text(cv, 122, 770, "WALLET", 2, MUTED)
    draw_text_centred(cv, 796, WALLET, 3, CREAM)

    # First check-in line --------------------------------------------------
    cv.rect(392, 862, 240, 3, GOLD_DEEP)
    lines = wrap(FIRST_CHECKIN, 3, 880)
    y = 886
    for line in lines:
        draw_text_centred(cv, y, line, 3, CREAM)
        y += 30

    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    data = encode_png(build_image())
    with open(path, "wb") as fh:
        fh.write(data)
    width, height = struct.unpack(">II", data[16:24])
    print(f"Wrote {path}: {width}x{height}, {len(data)} bytes")


if __name__ == "__main__":
    main()
