#!/usr/bin/env python3
"""The World in One Day -- Saturday, 5 December 2026.

Draws a 1024x1024 newspaper front page summing up six verified news
stories from 5 December 2026, using only the Python standard library.
Writes entry.png to the output directory (MAKEFUN_OUTPUT_DIR or /output).
Deterministic: no randomness, no network, no clock.
"""

import hashlib
import os
import struct
import sys
import zlib

W, H = 1024, 1024
PAPER = (251, 248, 241)
INK = (18, 18, 18)
RED = (178, 34, 34)
GOLD = (201, 162, 39)
BLUE = (31, 78, 121)
GREY = (120, 116, 108)

# ---------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows of 5 pixels, '#' = on, '.' = off.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
}


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def wrap(text, max_chars):
    words = text.split(' ')
    lines, cur = [], ''
    for word in words:
        nxt = word if not cur else cur + ' ' + word
        if len(nxt) <= max_chars:
            cur = nxt
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------ canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * w * h)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)

    def line(self, x0, y0, x1, y1, color):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            self.set(x, y, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, color):
        x, y, d = 0, r, 3 - 2 * r
        while x <= y:
            for px, py in ((cx + x, cy + y), (cx - x, cy + y), (cx + x, cy - y),
                           (cx - x, cy - y), (cx + y, cy + x), (cx - y, cy + x),
                           (cx + y, cy - x), (cx - y, cy - x)):
                self.set(px, py, color)
            if d < 0:
                d += 4 * x + 6
            else:
                d += 4 * (x - y) + 10
                y -= 1
            x += 1

    def fill_circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def poly(self, pts, color):
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            self.line(x0, y0, x1, y1, color)

    def text(self, s, x, y, scale, color):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[' '])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def text_center(self, s, y, scale, color, cx=512):
        self.text(s, cx - text_width(s, scale) // 2, y, scale, color)


def burst(cv, cx, cy, r, color):
    """Starburst: 12 radiating spikes."""
    import math
    pts = []
    for i in range(24):
        ang = math.pi * i / 12.0
        rr = r if i % 2 == 0 else r // 3
        pts.append((int(cx + rr * math.cos(ang)), int(cy + rr * math.sin(ang))))
    cv.poly(pts, color)
    cv.fill_circle(cx, cy, r // 4, color)


# ------------------------------------------------------------------- poster
def draw():
    cv = Canvas(W, H, PAPER)
    M = 42  # margin
    R = W - M  # right edge

    # Masthead
    cv.text_center("THE WORLD IN ONE DAY", 30, 6, INK)
    cv.hline(M, 96, R - M, RED, 3)
    cv.text_center("SATURDAY, 5 DECEMBER 2026", 110, 4, RED)
    cv.hline(M, 152, R - M, INK, 2)

    # ---- Lead story: Ukraine -------------------------------------------
    ly = 172
    cv.text("UKRAINE", M, ly, 2, RED)
    cv.text("UKRAINE HITS BACK", M, ly + 26, 5, INK)
    cv.text("STAVROPOL PLANT ABLAZE; ODESA AND KHERSON DARK",
            M, ly + 68, 2, INK)
    body = [
        "UKRAINE STRUCK A CHEMICAL PLANT IN",
        "RUSSIA'S STAVROPOL REGION, STARTING",
        "A FIRE, AS RUSSIAN STRIKES CUT POWER",
        "AND HEAT IN ODESA AND KHERSON. ELEVEN",
        "KILLED, 77 HURT IN A DAY. PUTIN VOWS",
        "TO TAKE THE DONBAS BY FORCE.",
    ]
    for i, ln in enumerate(body):
        cv.text(ln, M, ly + 102 + i * 18, 2, INK)

    # Lead art: dark skyline, flame burst above it, a fallen power line.
    sx, sy = 660, 180  # scene origin
    cv.rect(sx, sy + 190, 320, 110, INK)
    for bx, bw, bh in ((0, 60, 70), (70, 45, 110), (125, 70, 55),
                       (205, 50, 95), (265, 55, 60)):
        cv.rect(sx + bx, sy + 190 - bh, bw, bh, INK)
    for wx in range(sx + 8, sx + 312, 22):
        for wy in (sy + 210, sy + 240, sy + 270):
            if (wx // 22 + wy // 30) % 3 == 0:
                cv.rect(wx, wy, 8, 10, GOLD)
    burst(cv, sx + 160, sy + 90, 78, RED)
    burst(cv, sx + 160, sy + 90, 40, GOLD)
    cv.line(sx, sy + 300, sx + 320, sy + 285, RED)
    cv.text("POWER OUT", sx + 105, sy + 250, 2, PAPER)

    cv.hline(M, 500, R - M, INK, 2)

    # ---- Grid: stories 2-5 ---------------------------------------------
    cells = [
        ("LEBANON", "BLAST WOUNDS 3 IN LEBANON",
         "A GRENADE ATTACK INJURED THREE SOLDIERS AMID HEZBOLLAH PROTESTS, THE ARMY SAID.",
         "burst"),
        ("MARKETS", "BITCOIN SLIDES UNDER $50,000",
         "THE CRYPTOCURRENCY FELL BELOW $50,000 ON MOUNTING ENCRYPTION-SECURITY FEARS.",
         "coin"),
        ("INDIA", "INDIA LIFTS KEY RATE TO 6%",
         "THE RESERVE BANK RAISED ITS REPO RATE BY HALF A POINT TO TAME INFLATION.",
         "bank"),
        ("CHESS", "GUKESH, SINDAROV DRAW AGAIN",
         "GAME 9 ENDED IN A 41-MOVE DRAW; SINDAROV KEEPS A TWO-POINT LEAD.",
         "board"),
    ]
    col_w = (R - M - 24) // 2
    for idx, (kick, head, txt, icon) in enumerate(cells):
        cx0 = M + (idx % 2) * (col_w + 24)
        cy0 = 522 + (idx // 2) * 158
        cv.text(kick, cx0, cy0, 2, RED)
        head_lines = wrap(head, 21)
        for i, ln in enumerate(head_lines):
            cv.text(ln, cx0, cy0 + 24 + i * 22, 3, INK)
        body_lines = wrap(txt, 31)
        for i, ln in enumerate(body_lines[:3]):
            cv.text(ln, cx0, cy0 + 78 + i * 17, 2, INK)
        ix = cx0 + col_w - 74
        iy = cy0 + 8
        if icon == "burst":
            burst(cv, ix + 37, iy + 34, 34, RED)
            burst(cv, ix + 37, iy + 34, 16, GOLD)
        elif icon == "coin":
            cv.fill_circle(ix + 37, iy + 34, 34, GOLD)
            cv.circle(ix + 37, iy + 34, 34, INK)
            cv.text("B", ix + 27, iy + 14, 3, INK)
        elif icon == "bank":
            cv.line(ix + 4, iy + 30, ix + 37, iy + 4, INK)
            cv.line(ix + 70, iy + 30, ix + 37, iy + 4, INK)
            cv.hline(ix + 2, iy + 30, 70, INK, 3)
            for bx in (8, 30, 52):
                cv.vline(ix + bx, iy + 36, 26, INK, 4)
            cv.hline(ix + 2, iy + 62, 70, INK, 3)
        elif icon == "board":
            for r in range(3):
                for c in range(3):
                    if (r + c) % 2 == 0:
                        cv.rect(ix + c * 22, iy + r * 22, 22, 22, INK)
            cv.rect(ix, iy, 66, 66, INK)
            for r in range(3):
                for c in range(3):
                    if (r + c) % 2 == 0:
                        cv.rect(ix + c * 22 + 2, iy + r * 22 + 2, 18, 18, INK)
                    else:
                        cv.rect(ix + c * 22 + 2, iy + r * 22 + 2, 18, 18, PAPER)
            cv.text("K", ix + 24, iy + 22, 3, RED)
        if idx % 2 == 0:
            cv.vline(cx0 + col_w + 12, cy0, 140, GREY, 1)
        if idx < 2:
            cv.hline(M, cy0 + 148, R - M, GREY, 1)

    cv.hline(M, 838, R - M, INK, 2)

    # ---- Story 6: diplomacy --------------------------------------------
    dy = 858
    cv.text("DIPLOMACY", M, dy, 2, RED)
    cv.text("VANCE COURTS GULF ON IRAN", M, dy + 24, 3, INK)
    cv.text("THE U.S. VICE PRESIDENT MET QATARI AND EMIRATI OFFICIALS",
            M, dy + 58, 2, INK)
    cv.text("TO COORDINATE OUTREACH TO TEHRAN.", M, dy + 76, 2, INK)
    gx, gy = R - 90, dy + 46
    cv.circle(gx, gy, 44, BLUE)
    cv.circle(gx, gy, 22, BLUE)
    cv.hline(gx - 44, gy, 88, BLUE, 1)
    cv.line(gx - 38, gy - 22, gx + 38, gy - 22, BLUE)
    cv.line(gx - 38, gy + 22, gx + 38, gy + 22, BLUE)

    # ---- Footer ----------------------------------------------------------
    cv.hline(M, 966, R - M, INK, 2)
    cv.text_center("SIX STORIES FROM SATURDAY, 5 DECEMBER 2026", 978, 2, INK)
    return cv


# --------------------------------------------------------------------- PNG
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def clear_dir(path):
    os.makedirs(path, exist_ok=True)
    for name in os.listdir(path):
        full = os.path.join(path, name)
        if os.path.isfile(full):
            os.remove(full)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    clear_dir(out_dir)
    data = encode_png(draw())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(data)
    print("wrote %s (%d bytes) sha256=%s"
          % (path, len(data), hashlib.sha256(data).hexdigest()))


if __name__ == "__main__":
    main()
