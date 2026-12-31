"""Draws my profile banner: me lying back with a laptop, hacking a lab box.

Needs Pillow:  pip install pillow
Run:           python banner.py   ->  wafiy-banner.gif
"""
import math
import random

from PIL import Image, ImageDraw, ImageFont

CELL = 5                      # size of one "pixel" in the final image
SUPER = 4                     # draw bigger first, then shrink
GRID_W, GRID_H = 220, 104
WIDTH, HEIGHT = GRID_W * CELL, GRID_H * CELL
BG = 196
FRAMES = 78

# body joints, in grid units
HIP, SHOULDER, HEAD = (154, 86), (187, 69), (192, 52)
NEAR_KNEE, NEAR_FOOT = (131, 60), (112, 91)
FAR_KNEE, FAR_FOOT = (124, 66), (98, 92)
ELBOW, HAND, LAPTOP = (176, 84), (155, 70), (146, 69)
HEAD_TILT, SCREEN_ANGLE = 14, 112


def load_font(size, bold=False):
    names = ["DejaVuSansMono-Bold.ttf" if bold else "DejaVuSansMono.ttf",
             "consolab.ttf" if bold else "consola.ttf"]
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default(size)


BIG = load_font(46, bold=True)
MEDIUM = load_font(22)
SMALL = load_font(16)
SYMBOL = load_font(22, bold=True)


def scaled(point):
    return point[0] * SUPER, point[1] * SUPER


def shape(draw, points, colour):
    draw.polygon([scaled(p) for p in points], fill=colour)


def oval(draw, x0, y0, x1, y1, colour):
    draw.ellipse([scaled((x0, y0)), scaled((x1, y1))], fill=colour)


def segment(draw, a, b, ra, rb, colour):
    """A rounded bar from a to b that can be thicker at one end."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = math.hypot(dx, dy) or 1
    nx, ny = -dy / length, dx / length
    shape(draw, [(a[0] + nx * ra, a[1] + ny * ra), (b[0] + nx * rb, b[1] + ny * rb),
                 (b[0] - nx * rb, b[1] - ny * rb), (a[0] - nx * ra, a[1] - ny * ra)], colour)
    for (x, y), r in ((a, ra), (b, rb)):
        oval(draw, x - r, y - r, x + r, y + r, colour)


def limb(draw, joints, radius, edge, base, light):
    """Outline first, then the fill, then a highlight along the top."""
    bones = range(len(joints) - 1)
    for i in bones:
        segment(draw, joints[i], joints[i + 1], radius[i] + 1, radius[i + 1] + 1, edge)
    for i in bones:
        segment(draw, joints[i], joints[i + 1], radius[i], radius[i + 1], base)
    for i in bones:
        a, b = joints[i], joints[i + 1]
        lift = radius[i] * 0.4
        segment(draw, (a[0] + lift * 0.3, a[1] - lift), (b[0] + lift * 0.3, b[1] - lift),
                radius[i] * 0.35, radius[i + 1] * 0.35, light)


def head_part(draw, points, colour):
    """Points are relative to the middle of the head and tilt with it."""
    angle = math.radians(HEAD_TILT)
    cos, sin = math.cos(angle), math.sin(angle)
    shape(draw, [(HEAD[0] + x * cos - y * sin, HEAD[1] + x * sin + y * cos) for x, y in points], colour)


def shoe(draw, foot, colour):
    x, y = foot
    shape(draw, [(x - 9, y + 4), (x - 8, y), (x - 3, y - 2), (x + 1, y - 4), (x + 4, y - 2), (x + 4, y + 4)], 30)
    shape(draw, [(x - 7, y + 2), (x - 6, y), (x - 2, y - 1), (x + 1, y - 2), (x + 3, y - 1), (x + 3, y + 2)], colour)
    draw.rectangle([scaled((x - 9, y + 3)), scaled((x + 4, y + 4))], fill=150)


def draw_head(draw, blink):
    head_part(draw, [(-6, -6), (-7, -2), (-9.5, 1.5), (-7, 2.5), (-7.5, 4), (-6, 5), (-6.5, 7.5),
                     (-3, 9), (2, 7), (5, 3), (5, -6), (0, -9)], 148)                      # face
    head_part(draw, [(-2, 7), (2, 6), (5, 2), (3, 8), (-3, 9)], 128)                        # jaw shadow
    head_part(draw, [(-7, -4), (-6, -9), (-1, -12), (5, -11), (9, -6), (9, 0), (6, 5), (3, 4),
                     (3, 0), (0, -2), (0, -5), (-3, -6)], 28)                               # hair
    head_part(draw, [(-3, -9), (2, -10), (6, -8), (3, -8)], 64)
    head_part(draw, [(1, -1), (3, -1), (3.5, 2.5), (1.5, 2.5)], 128)                        # ear
    head_part(draw, [(-6.5, -3), (-3, -3.4), (-3, -2.2), (-6.5, -1.8)], 44)                 # eyebrow
    if blink:
        head_part(draw, [(-6, 0), (-3.5, 0), (-3.5, 1), (-6, 1)], 70)
    else:
        head_part(draw, [(-5.5, -1), (-4, -1), (-4, 1.4), (-5.5, 1.4)], 30)
    head_part(draw, [(-7, 3.4), (-4, 3.8), (-4, 4.6), (-7, 4.4)], 92)                       # mouth


def draw_laptop(draw):
    """Returns the top of the screen so the terminal can come out of it."""
    hx, hy = LAPTOP[0] - 12, LAPTOP[1] + 2
    ex, ey = hx + 25, hy + 1
    angle = math.radians(SCREEN_ANGLE)
    top = (hx + math.cos(angle) * 24, hy - math.sin(angle) * 24)
    segment(draw, (hx, hy), top, 2.1, 1.6, 36)
    segment(draw, (hx + 0.9, hy - 1), (top[0] + 0.9, top[1] + 0.6), 0.8, 0.6, 232)
    shape(draw, [(hx - 1, hy - 1), (ex, ey - 1), (ex, ey + 1.6), (hx - 1, hy + 2)], 52)
    shape(draw, [(hx, hy - 1.6), (ex - 1, ey - 1.6), (ex - 1, ey - 0.4), (hx, hy - 0.4)], 128)
    return top


def draw_man(blink, typing):
    image = Image.new("L", (GRID_W * SUPER, GRID_H * SUPER), 0)
    draw = ImageDraw.Draw(image)

    oval(draw, 96, 91, 212, 99, 168)                                                        # floor shadow
    shape(draw, [(170, 95), (176, 74), (188, 58), (202, 56), (212, 68), (214, 88), (208, 95)], 92)
    shape(draw, [(176, 92), (181, 75), (191, 62), (201, 60), (208, 70), (209, 86), (204, 92)], 116)

    limb(draw, [HIP, NEAR_KNEE, NEAR_FOOT], [7, 5, 3], 22, 48, 62)
    shoe(draw, NEAR_FOOT, 48)

    neck = (SHOULDER[0] + (HEAD[0] - SHOULDER[0]) * 0.55, SHOULDER[1] + (HEAD[1] - SHOULDER[1]) * 0.55)
    segment(draw, SHOULDER, neck, 4, 3.5, 128)
    middle = ((HIP[0] + SHOULDER[0]) / 2, (HIP[1] + SHOULDER[1]) / 2)
    limb(draw, [HIP, middle, SHOULDER], [8, 9, 9.5], 40, 90, 108)                           # hoodie
    segment(draw, (SHOULDER[0] + 4, SHOULDER[1] - 4), (SHOULDER[0] + 9, SHOULDER[1] + 4), 4, 3, 76)

    limb(draw, [HIP, FAR_KNEE, FAR_FOOT], [7.5, 5.5, 3.2], 24, 66, 82)
    shoe(draw, FAR_FOOT, 62)

    draw_head(draw, blink)
    screen_top = draw_laptop(draw)

    hand = (HAND[0], HAND[1] - 1 + typing * 0.8)
    limb(draw, [(SHOULDER[0] - 2, SHOULDER[1] + 2), ELBOW, (hand[0] + 5, hand[1] + 1)],
         [5, 4, 2.6], 32, 80, 98)
    segment(draw, (hand[0] + 5, hand[1] + 1), hand, 2.2, 1.6, 148)
    segment(draw, hand, (hand[0] - 3, hand[1] + 1 + typing), 1, 0.8, 148)
    return image.resize((GRID_W, GRID_H), Image.NEAREST), screen_top


def terminal_lines(step):
    """What the terminal shows at each step. None means ACCESS GRANTED."""
    if step < 30:                                   # scan the box
        scan = ["root@lab:~# nmap lab-box", "PORT   STATE  SERVICE", "22     open   ssh",
                "80     open   http", "root@lab:~# ./exploit.py", "[*] target: lab-box"]
        if step < 8:
            return [scan[0][:step * 4]]
        lines = scan[:min(4, 1 + (step - 8) // 2)]
        if step >= 17:
            lines.append(scan[4][:12 + (step - 17) * 3])
        if step >= 23:
            lines.append(scan[5])
        return lines
    if step < 48:                                   # crack the password
        rng = random.Random(step)
        secret = "S3cur3P4ss"
        found = min(len(secret), (step - 30) * len(secret) // 15)
        noise = "".join(rng.choice("#$%&@0123456789ABCDEF") for _ in range(len(secret) - found))
        bar = min(16, (step - 30) * 16 // 15)
        lines = ["[*] cracking password", "", "  " + secret[:found] + noise, "",
                 "  [" + "#" * bar + "-" * (16 - bar) + "] %d%%" % (bar * 100 // 16)]
        for _ in range(3):
            lines.append("  " + " ".join("%02x" % rng.randrange(256) for _ in range(8)))
        return lines
    if step < 60:
        return None
    command = "root@lab-box:~# whoami"              # we are in
    lines = [command[:16 + (step - 60) * 2]]
    if step >= 65:
        lines += ["root", "root@lab-box:~# cat flag", "FLAG{y0u_g0t_1n}", "root@lab-box:~# _"]
    return lines


def draw_terminal(image, screen_top, step):
    draw = ImageDraw.Draw(image)
    grow = min(1, (step + 1) / 4, (FRAMES - step) / 3)          # opens and closes
    ox, oy = screen_top[0] * CELL, screen_top[1] * CELL

    def snap(value, origin):
        return round((origin + (value - origin) * grow) / CELL) * CELL

    x0, y0, x1, y1 = snap(345, ox), snap(20, oy), snap(620, ox), snap(250, oy)
    draw.polygon([(ox - 4, oy), (x1 - 30, y1), (x1 - 90, y1)], fill=150)
    draw.rectangle([x0, y0, x1, y1], fill=26)
    draw.rectangle([x0, y0, x1, y0 + 19], fill=72)
    for i in range(3):
        draw.rectangle([x0 + 10 + i * 18, y0 + 5, x0 + 19 + i * 18, y0 + 14], fill=BG)
    if grow < 1:
        return

    lines = terminal_lines(step)
    if lines is None:
        flash = (step // 2) % 2 == 0
        box = [x0 + 10, y0 + 75, x1 - 10, y0 + 165]
        if flash:
            draw.rectangle(box, fill=235)
        else:
            draw.rectangle(box, outline=235, width=3)
        for i, word in enumerate(["ACCESS", "GRANTED"]):
            x = (x0 + x1 - draw.textlength(word, font=BIG)) / 2
            draw.text((x, y0 + 80 + i * 40), word, font=BIG, fill=26 if flash else 235)
    else:
        for i, line in enumerate(lines):
            colour = 235 if line.startswith(("FLAG", "[*]")) else BG
            draw.text((x0 + 10, y0 + 28 + i * 24), line, font=SMALL, fill=colour)

    rng = random.Random(step // 2)                              # floating bits
    for i in range(7):
        rise = (step * 0.05 + i / 7) % 1
        draw.text((660 + i * 26, 190 - int(rise * 160)), rng.choice(["0", "1", "01", "10", "$", "#"]),
                  font=SYMBOL, fill=int(40 + 150 * rise))


def background():
    image = Image.new("L", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(image)
    for y in range(0, HEIGHT, 4):
        draw.line([(0, y), (WIDTH, y)], fill=BG - 5)
    draw.text((56, 170), "> whoami", font=SMALL, fill=72)
    draw.text((56, 200), "Muhammad", font=BIG, fill=26)
    draw.text((56, 254), "Wafiy", font=BIG, fill=26)
    draw.text((58, 330), "Cybersecurity Student", font=MEDIUM, fill=50)
    return image


def main():
    base = background()
    frames = []
    for step in range(FRAMES):
        man, screen_top = draw_man(blink=step in (14, 33, 50, 70), typing=step % 2)
        man = man.resize((WIDTH, HEIGHT), Image.NEAREST)
        image = base.copy()
        image.paste(man, (0, 0), man.point(lambda v: 255 if v else 0))
        draw_terminal(image, screen_top, step)
        frames.append(image)
    frames[0].save("wafiy-banner.gif", save_all=True, append_images=frames[1:],
                   duration=130, loop=0, optimize=True)


if __name__ == "__main__":
    main()
