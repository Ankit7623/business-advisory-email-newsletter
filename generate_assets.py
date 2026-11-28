import os
import math
import zlib
import struct

out_dir = r"c:\Users\ankit\suresh-kumar-business-advisory-newsletter\images"
os.makedirs(out_dir, exist_ok=True)

class Canvas:
    def __init__(self, w, h, bg=(0, 0, 0, 0)):
        self.w = w
        self.h = h
        self.pixels = [list(bg) for _ in range(w * h)]

    def set_pixel(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            idx = y * self.w + x
            # Alpha blend color over existing pixel
            sr, sg, sb, sa = color
            if sa == 0:
                return
            if sa == 255:
                self.pixels[idx] = [sr, sg, sb, 255]
                return
            dr, dg, db, da = self.pixels[idx]
            a_norm = sa / 255.0
            inv_a = 1.0 - a_norm
            out_a = a_norm + (da / 255.0) * inv_a
            if out_a > 0:
                out_r = int((sr * a_norm + dr * (da / 255.0) * inv_a) / out_a)
                out_g = int((sg * a_norm + dg * (da / 255.0) * inv_a) / out_a)
                out_b = int((sb * a_norm + db * (da / 255.0) * inv_a) / out_a)
                self.pixels[idx] = [out_r, out_g, out_b, int(out_a * 255)]

    def fill_rect(self, x0, y0, w, h, color):
        for y in range(max(0, y0), min(self.h, y0 + h)):
            for x in range(max(0, x0), min(self.w, x0 + w)):
                self.set_pixel(x, y, color)

    def fill_gradient_v(self, c_top, c_bot):
        for y in range(self.h):
            t = y / max(1, self.h - 1)
            r = int(c_top[0] + (c_bot[0] - c_top[0]) * t)
            g = int(c_top[1] + (c_bot[1] - c_top[1]) * t)
            b = int(c_top[2] + (c_bot[2] - c_top[2]) * t)
            a = int(c_top[3] + (c_bot[3] - c_top[3]) * t) if len(c_top) > 3 else 255
            for x in range(self.w):
                self.pixels[y * self.w + x] = [r, g, b, a]

    def draw_circle(self, cx, cy, radius, fill_color, stroke_color=None, stroke_width=0):
        r_outer = radius + stroke_width / 2.0
        r_inner = radius - stroke_width / 2.0
        min_x = max(0, int(math.floor(cx - r_outer - 1)))
        max_x = min(self.w, int(math.ceil(cx + r_outer + 1)))
        min_y = max(0, int(math.floor(cy - r_outer - 1)))
        max_y = min(self.h, int(math.ceil(cy + r_outer + 1)))

        for y in range(min_y, max_y):
            for x in range(min_x, max_x):
                d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
                if stroke_color and stroke_width > 0:
                    dist_to_stroke = abs(d - radius)
                    if dist_to_stroke <= stroke_width / 2.0 + 0.75:
                        edge = (stroke_width / 2.0 + 0.75) - dist_to_stroke
                        alpha = max(0.0, min(1.0, edge / 1.5))
                        sc = list(stroke_color)
                        sc[3] = int(sc[3] * alpha)
                        self.set_pixel(x, y, sc)
                        continue
                if fill_color:
                    if d <= radius + 0.75:
                        edge = (radius + 0.75) - d
                        alpha = max(0.0, min(1.0, edge / 1.5))
                        fc = list(fill_color)
                        fc[3] = int(fc[3] * alpha)
                        self.set_pixel(x, y, fc)

    def draw_line(self, x0, y0, x1, y1, color, width=1.0):
        length = math.hypot(x1 - x0, y1 - y0)
        if length == 0:
            return
        steps = int(max(1, length * 2))
        hw = width / 2.0
        for s in range(steps + 1):
            t = s / float(steps)
            lx = x0 + (x1 - x0) * t
            ly = y0 + (y1 - y0) * t
            for dy in range(int(math.floor(-hw - 1)), int(math.ceil(hw + 2))):
                for dx in range(int(math.floor(-hw - 1)), int(math.ceil(hw + 2))):
                    px = int(math.floor(lx + dx))
                    py = int(math.floor(ly + dy))
                    d = math.hypot(px + 0.5 - lx, py + 0.5 - ly)
                    if d <= hw + 0.75:
                        alpha = max(0.0, min(1.0, (hw + 0.75 - d) / 1.5))
                        c = list(color)
                        c[3] = int(c[3] * alpha)
                        self.set_pixel(px, py, c)

    def save_png(self, filepath):
        def chunk(ctype, data):
            return struct.pack('>I', len(data)) + ctype + data + struct.pack('>I', zlib.crc32(ctype + data) & 0xffffffff)
        header = b'\x89PNG\r\n\x1a\n'
        ihdr = chunk(b'IHDR', struct.pack('>IIBBBBB', self.w, self.h, 8, 6, 0, 0, 0))
        raw = bytearray()
        for y in range(self.h):
            raw.append(0)
            row_start = y * self.w
            for x in range(self.w):
                raw.extend(self.pixels[row_start + x])
        idat = chunk(b'IDAT', zlib.compress(bytes(raw), 9))
        iend = chunk(b'IEND', b'')
        with open(filepath, 'wb') as f:
            f.write(header + ihdr + idat + iend)

# --- 1. Logo (88x88) ---
logo = Canvas(88, 88)
# Gold circle with slight dark-gold bevel ring
logo.draw_circle(44, 44, 42, fill_color=(212, 169, 76, 255))
logo.draw_circle(44, 44, 40, fill_color=None, stroke_color=(185, 145, 55, 255), stroke_width=1.5)
# Draw "S" and "K" in Navy
navy = (26, 60, 94, 255)
# S letter: segments
logo.draw_line(36, 28, 25, 28, navy, 4.0)
logo.draw_line(25, 28, 24, 42, navy, 4.0)
logo.draw_line(24, 42, 36, 43, navy, 4.0)
logo.draw_line(36, 43, 36, 58, navy, 4.0)
logo.draw_line(36, 58, 24, 58, navy, 4.0)
# K letter: vertical + diagonals
logo.draw_line(49, 28, 49, 58, navy, 4.0)
logo.draw_line(49, 43, 63, 28, navy, 4.0)
logo.draw_line(51, 41, 64, 58, navy, 4.0)
logo.save_png(os.path.join(out_dir, "logo-sk.png"))

# --- 2. Logo Small (72x72) ---
logo_sm = Canvas(72, 72)
logo_sm.draw_circle(36, 36, 34, fill_color=(212, 169, 76, 255))
logo_sm.draw_circle(36, 36, 32, fill_color=None, stroke_color=(185, 145, 55, 255), stroke_width=1.2)
logo_sm.draw_line(30, 24, 20, 24, navy, 3.2)
logo_sm.draw_line(20, 24, 19, 35, navy, 3.2)
logo_sm.draw_line(19, 35, 30, 36, navy, 3.2)
logo_sm.draw_line(30, 36, 30, 48, navy, 3.2)
logo_sm.draw_line(30, 48, 19, 48, navy, 3.2)
logo_sm.draw_line(41, 24, 41, 48, navy, 3.2)
logo_sm.draw_line(41, 36, 53, 24, navy, 3.2)
logo_sm.draw_line(43, 34, 54, 48, navy, 3.2)
logo_sm.save_png(os.path.join(out_dir, "logo-sk-small.png"))

# --- 3. Hero Banner (1200x560) ---
hero = Canvas(1200, 560)
hero.fill_gradient_v((11, 29, 48, 255), (26, 60, 94, 255))
# Grid lines for financial advisor chart feel
grid_col = (255, 255, 255, 12)
for gy in range(40, 520, 60):
    hero.draw_line(40, gy, 1160, gy, grid_col, 1.0)
for gx in range(60, 1160, 100):
    hero.draw_line(gx, 40, gx, 500, grid_col, 1.0)

# Upward growth trend line in gold
trend_pts = [
    (100, 440), (220, 410), (340, 370), (460, 390),
    (580, 310), (700, 280), (820, 210), (940, 170), (1080, 90)
]
for i in range(len(trend_pts) - 1):
    x0, y0 = trend_pts[i]
    x1, y1 = trend_pts[i + 1]
    # Glow line
    hero.draw_line(x0, y0, x1, y1, (212, 169, 76, 50), 10.0)
    # Core line
    hero.draw_line(x0, y0, x1, y1, (212, 169, 76, 255), 4.0)

# Data points on the curve
for x, y in trend_pts:
    hero.draw_circle(x, y, 9, fill_color=(212, 169, 76, 255))
    hero.draw_circle(x, y, 5, fill_color=(255, 255, 255, 255))

# Secondary trend line (cyan/teal advisory benchmark)
sub_pts = [
    (100, 460), (240, 450), (400, 420), (560, 380),
    (720, 350), (880, 290), (1060, 240)
]
for i in range(len(sub_pts) - 1):
    x0, y0 = sub_pts[i]
    x1, y1 = sub_pts[i + 1]
    hero.draw_line(x0, y0, x1, y1, (80, 180, 220, 160), 2.5)
for x, y in sub_pts:
    hero.draw_circle(x, y, 4, fill_color=(80, 180, 220, 230))

# Modern financial pillars / cards overlay on the right
hero.fill_rect(780, 340, 320, 130, (15, 42, 69, 210))
hero.draw_line(780, 340, 1100, 340, (212, 169, 76, 255), 2.0)
# Mini bar chart in the card
bars = [25, 45, 60, 85, 105]
for idx, bh in enumerate(bars):
    bx = 820 + idx * 55
    by = 450 - bh
    hero.fill_rect(bx, by, 32, bh, (212, 169, 76, 200))
    hero.fill_rect(bx, by, 32, 4, (255, 255, 255, 220))

hero.save_png(os.path.join(out_dir, "hero-advisory.png"))

# --- 4. Strategy Badges 1-5 (84x84) ---
gold = (212, 169, 76, 255)
for num in range(1, 6):
    b = Canvas(84, 84)
    b.draw_circle(42, 42, 40, fill_color=navy, stroke_color=gold, stroke_width=2.5)
    # Draw numerals
    if num == 1:
        b.draw_line(35, 30, 42, 22, gold, 4.0)
        b.draw_line(42, 22, 42, 62, gold, 4.5)
        b.draw_line(30, 62, 54, 62, gold, 4.5)
    elif num == 2:
        b.draw_line(30, 30, 42, 22, gold, 4.0)
        b.draw_line(42, 22, 52, 28, gold, 4.0)
        b.draw_line(52, 28, 52, 38, gold, 4.0)
        b.draw_line(52, 38, 30, 62, gold, 4.5)
        b.draw_line(28, 62, 56, 62, gold, 4.5)
    elif num == 3:
        b.draw_line(30, 24, 54, 24, gold, 4.0)
        b.draw_line(54, 24, 42, 39, gold, 4.0)
        b.draw_line(42, 39, 52, 43, gold, 4.0)
        b.draw_line(52, 43, 52, 54, gold, 4.0)
        b.draw_line(52, 54, 42, 62, gold, 4.0)
        b.draw_line(42, 62, 30, 60, gold, 4.0)
    elif num == 4:
        b.draw_line(48, 22, 28, 48, gold, 4.0)
        b.draw_line(28, 48, 56, 48, gold, 4.5)
        b.draw_line(48, 22, 48, 62, gold, 4.5)
    elif num == 5:
        b.draw_line(54, 24, 32, 24, gold, 4.0)
        b.draw_line(32, 24, 30, 40, gold, 4.0)
        b.draw_line(30, 40, 50, 40, gold, 4.0)
        b.draw_line(50, 40, 54, 48, gold, 4.0)
        b.draw_line(54, 48, 52, 56, gold, 4.0)
        b.draw_line(52, 56, 42, 62, gold, 4.0)
        b.draw_line(42, 62, 30, 60, gold, 4.0)
    b.save_png(os.path.join(out_dir, f"badge-{num}.png"))

# --- 5. Social Icons (64x64) ---
# LinkedIn
soc_bg = (42, 82, 120, 255)
li = Canvas(64, 64)
li.draw_circle(32, 32, 30, fill_color=soc_bg)
# "in": 'i' dot & stem, 'n' stem & arch
li.draw_circle(24, 23, 2.8, fill_color=gold)
li.draw_line(24, 30, 24, 45, gold, 4.0)
li.draw_line(33, 30, 33, 45, gold, 4.0)
li.draw_line(33, 34, 42, 30, gold, 3.5)
li.draw_line(42, 30, 45, 36, gold, 3.5)
li.draw_line(45, 36, 45, 45, gold, 4.0)
li.save_png(os.path.join(out_dir, "icon-linkedin.png"))

# X (Twitter)
x_icon = Canvas(64, 64)
x_icon.draw_circle(32, 32, 30, fill_color=soc_bg)
x_icon.draw_line(20, 19, 44, 45, gold, 4.2)
x_icon.draw_line(44, 19, 20, 45, gold, 4.2)
x_icon.save_png(os.path.join(out_dir, "icon-x.png"))

# YouTube
yt = Canvas(64, 64)
yt.draw_circle(32, 32, 30, fill_color=soc_bg)
# Play triangle
for y in range(22, 43):
    progress = 1.0 - abs(y - 32) / 10.0
    w_line = int(progress * 15)
    yt.fill_rect(28, y, max(1, w_line), 1, gold)
yt.save_png(os.path.join(out_dir, "icon-youtube.png"))

# --- 6. Divider Gold (120x6) ---
div = Canvas(120, 6)
div.fill_rect(0, 0, 120, 6, gold)
div.save_png(os.path.join(out_dir, "divider-gold.png"))

# --- 7. Consultation Calendar Icon (96x96) ---
cal = Canvas(96, 96)
cal.draw_circle(48, 48, 46, fill_color=(248, 245, 240, 255), stroke_color=gold, stroke_width=2.0)
# Calendar body
cal.fill_rect(26, 28, 44, 42, navy)
# Header red
cal.fill_rect(26, 28, 44, 12, (200, 16, 46, 255))
# Hanging rings
cal.fill_rect(33, 22, 4, 10, gold)
cal.fill_rect(59, 22, 4, 10, gold)
# Calendar grid dots
for row in range(3):
    for col in range(4):
        cal.fill_rect(32 + col * 9, 45 + row * 7, 5, 4, gold)
cal.save_png(os.path.join(out_dir, "icon-calendar.png"))

print("Image asset creation complete. File listing:")
total = 0
for f in sorted(os.listdir(out_dir)):
    p = os.path.join(out_dir, f)
    s = os.path.getsize(p)
    total += s
    print(f"  {f:25s} {s:6d} bytes ({s/1024:.1f} KB)")
print(f"Total image assets: {total} bytes ({total/1024:.1f} KB)")
