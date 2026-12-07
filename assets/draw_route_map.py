"""Draw the HYD -> LHR route-map graphic for AeroRescue AI (exact text, PIL)."""
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 500
NAVY = (3, 45, 96)
GRID = (24, 78, 128)
LIGHT = (147, 197, 253)
WHITE = (255, 255, 255)
GOLD = (233, 179, 76)

im = Image.new("RGB", (W, H), NAVY)
d = ImageDraw.Draw(im)
for x in range(0, W, 100):
    d.line([(x, 0), (x, H)], fill=GRID, width=1)
for y in range(0, H, 100):
    d.line([(0, y), (W, y)], fill=GRID, width=1)
d.ellipse([90, 300, 330, 470], fill=(8, 58, 112))
d.ellipse([880, 290, 1120, 470], fill=(8, 58, 112))


def bez(p0, p1, p2, t):
    return ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
            (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])


p0, p1, p2 = (180, 380), (600, 90), (1020, 380)
prev = None
for i in range(121):
    t = i / 120
    pt = bez(p0, p1, p2, t)
    if prev and (i % 2 == 0):
        d.line([prev, pt], fill=LIGHT, width=4)
    prev = pt
for (x, y) in (p0, p2):
    d.ellipse([x - 14, y - 14, x + 14, y + 14], outline=WHITE, width=3)
    d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=WHITE)
cx, cy = bez(p0, p1, p2, 0.5)
s = 26
d.polygon([(cx, cy - s), (cx + s * 0.28, cy + s * 0.1), (cx + s * 0.9, cy + s * 0.55),
           (cx + s * 0.34, cy + s * 0.5), (cx + s * 0.22, cy + s * 0.9),
           (cx, cy + s * 0.55), (cx - s * 0.22, cy + s * 0.9), (cx - s * 0.34, cy + s * 0.5),
           (cx - s * 0.9, cy + s * 0.55), (cx - s * 0.28, cy + s * 0.1)], fill=GOLD)
fb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 44)
fr = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 26)
fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
d.text((150, 415), "HYD", font=fb, fill=WHITE)
d.text((130, 462), "Hyderabad", font=fr, fill=LIGHT)
d.text((1000, 415), "LHR", font=fb, fill=WHITE)
d.text((1000, 462), "London", font=fr, fill=LIGHT)
d.text((40, 30), "AR-101  •  HYD → LHR", font=fs, fill=LIGHT)
im.save("assets/route-map.png")
print("route-map saved", im.size)
