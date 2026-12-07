"""Add a small flight visual (dashed route arc + plane) to the empty middle of
the navy header bar on each AeroRescue UI mockup. No text is touched."""
from PIL import Image, ImageDraw

LIGHT = (147, 197, 253)
WHITE = (255, 255, 255)
GOLD = (233, 179, 76)

FILES = [
    "ui-images/01-operations-dashboard.png",
    "ui-images/02-risk-scoring.png",
    "ui-images/03-agentforce-chat.png",
    "ui-images/04-rebooking-confirmation.png",
]


def bez(p0, p1, p2, t):
    return ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
            (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])


def draw_plane(d, cx, cy):
    # small right-pointing plane silhouette
    d.polygon([(cx - 13, cy), (cx + 10, cy - 3.5), (cx + 15, cy), (cx + 10, cy + 3.5)], fill=GOLD)
    d.polygon([(cx + 1, cy - 1), (cx - 5, cy - 12), (cx - 9, cy - 12), (cx - 3, cy - 1)], fill=GOLD)
    d.polygon([(cx + 1, cy + 1), (cx - 5, cy + 12), (cx - 9, cy + 12), (cx - 3, cy + 1)], fill=GOLD)


for path in FILES:
    im = Image.open(path).convert("RGB")
    d = ImageDraw.Draw(im)
    p0, p1, p2 = (490, 50), (600, 12), (710, 50)
    prev = None
    for i in range(81):
        t = i / 80
        pt = bez(p0, p1, p2, t)
        if prev and (i % 2 == 0):
            d.line([prev, pt], fill=LIGHT, width=3)
        prev = pt
    for (x, y) in (p0, p2):
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=WHITE)
    ax, ay = bez(p0, p1, p2, 0.5)
    draw_plane(d, int(ax), int(ay) + 2)
    im.save(path)
    print("updated", path)
