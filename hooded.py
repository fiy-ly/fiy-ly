"""Draws the hooded man made of flickering code characters.

Needs Pillow:  pip install pillow
Run:           python hooded.py   ->  hooded.gif
"""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from banner import load_font

WIDTH, HEIGHT = 1000, 560
MIDDLE = 710
CELL_W, CELL_H = 7, 10
CHARS = "01<>[]{}#$%&*+=/\\|?!ΣΔΩπλφ¥§¶▪▫░▒"
FRAMES = 30
CLEAR = 255                  # this shade becomes see-through


def draw_portrait():
    """Grey picture of the man. Each shade later picks a character colour."""
    image = Image.new("L", (WIDTH, HEIGHT), 0)
    draw = ImageDraw.Draw(image)

    def shape(points, shade):
        draw.polygon([(MIDDLE + x, y) for x, y in points], fill=shade)

    def line(points, shade, width):
        draw.line([(MIDDLE + x, y) for x, y in points], fill=shade, width=width, joint="curve")

    def mirrored(half):
        return half + [(-x, y) for x, y in reversed(half)]

    shape(mirrored([(-250, 560), (-248, 468), (-222, 418), (-150, 388), (-92, 352)]), 84)      # shoulders
    hood = mirrored([(-6, 40), (-62, 52), (-108, 95), (-128, 165), (-124, 250), (-112, 318), (-132, 372)])
    shape(hood + [(0, 410)], 98)
    line([(-132, 372), (-112, 318), (-124, 250), (-128, 165), (-108, 95), (-62, 52), (0, 38),
          (62, 52), (108, 95), (128, 165), (124, 250), (112, 318), (132, 372)], 155, 8)
    shape([(0, 88), (-52, 102), (-86, 150), (-90, 230), (-84, 300), (-60, 370), (0, 392),
           (60, 370), (84, 300), (90, 230), (86, 150), (52, 102)], 30)                          # inside the hood
    shape([(-60, 370), (-54, 300), (54, 300), (60, 370), (0, 392)], 78)                         # neck
    shape(mirrored([(-70, 185), (-70, 262), (-58, 306), (-32, 338)]), 128)                      # jaw
    line(mirrored([(-70, 240), (-58, 306), (-32, 338)]), 185, 8)
    shape([(-84, 110), (84, 110), (86, 208), (40, 222), (0, 212), (-40, 222), (-86, 208)], 28)  # eye shadow
    line([(-48, 208), (-18, 212)], 8, 10)
    line([(18, 212), (48, 208)], 8, 10)
    line([(5, 214), (11, 256), (-9, 262)], 188, 8)                                              # nose
    line([(-28, 292), (0, 289), (28, 292)], 25, 9)                                              # mouth
    line([(-17, 305), (17, 305)], 170, 6)
    shape([(-30, 316), (30, 316), (22, 332), (-22, 332)], 92)                                   # stubble
    line(mirrored([(-92, 352), (-44, 402)]), 150, 9)                                           # collar
    for side in (-1, 1):
        line([(30 * side, 408), (38 * side, 498)], 190, 7)                                      # drawstrings
        draw.ellipse([MIDDLE + 38 * side - 7, 492, MIDDLE + 38 * side + 7, 514], fill=190)
        line([(170 * side, 398), (200 * side, 560)], 45, 8)                                     # arms
    line([(0, 416), (0, 560)], 45, 5)
    return image.filter(ImageFilter.GaussianBlur(0.8))


def blend(value, stops_in, stops_out):
    for (a, b), (c, d) in zip(zip(stops_in, stops_in[1:]), zip(stops_out, stops_out[1:])):
        if value <= b:
            return c + (d - c) * max(0, value - a) / (b - a)
    return stops_out[-1]


def make_cells(portrait):
    """Cut the man into character-sized cells."""
    solid = portrait.point(lambda v: 255 if v > 18 else 0)
    solid = solid.filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.MinFilter(17))
    cells = []
    for gy in range(0, HEIGHT, CELL_H):
        for gx in range(0, WIDTH, CELL_W):
            at = (min(gx + 3, WIDTH - 1), min(gy + 5, HEIGHT - 1))
            if solid.getpixel(at):
                cells.append([gx, gy, portrait.getpixel(at), random.choice(CHARS), random.random()])
    return cells


def draw_frame(number, cells, rain, font):
    image = Image.new("L", (WIDTH, HEIGHT), CLEAR)
    draw = ImageDraw.Draw(image)

    for x, offset, speed in rain:
        head = ((offset + number * speed / FRAMES) % 1) * (HEIGHT + 140) - 70
        for k in range(6):
            y = int((head - k * CELL_H) // CELL_H * CELL_H)
            draw.text((x, y), CHARS[(x + y + number // 3) % len(CHARS)], font=font, fill=int(140 + 50 * k / 6))

    scan_line = (number / FRAMES) * (HEIGHT + 80) - 40
    for cell in cells:
        x, y, shade, char, phase = cell
        if random.random() < 0.05:
            char = cell[3] = random.choice(CHARS)
        tone = blend(shade, [0, 35, 70, 105, 125, 185, 230, 255], [18, 22, 42, 86, 112, 158, 184, 190])
        tone += 4 * math.sin(2 * math.pi * (number / FRAMES * 3 + phase))
        if abs(y - scan_line) < 14:
            tone -= 30
        if number in (11, 12) and (y // 36) % 5 == 1:          # little glitch
            x += 14
        draw.rectangle([x, y, x + CELL_W - 1, y + CELL_H - 1], fill=int(max(0, min(190, tone))) // 12 * 12)
        draw.text((x, y), char, font=font, fill=int(tone + 30 if tone < 95 else tone - 30) // 12 * 12)

    return image.crop((460, 20, 960, 560))


def see_through(frame):
    """Brighten a bit, add a gap on the left and make the background clear."""
    frame = frame.point(lambda p: CLEAR if p >= 250 else min(232, int(p * 1.15) // 16 * 16 + 8))
    canvas = Image.new("L", (560, 540), CLEAR)
    canvas.paste(frame, (60, 0))
    out = Image.frombytes("P", canvas.size, canvas.tobytes())
    out.putpalette([grey for i in range(256) for grey in (i, i, i)])
    return out


def main():
    random.seed(7)
    font = load_font(11, bold=True)
    cells = make_cells(draw_portrait())
    rain = [(random.randrange(460, 960, 9), random.random(), random.choice((1, 2))) for _ in range(30)]
    frames = [see_through(draw_frame(n, cells, rain, font)) for n in range(FRAMES)]
    frames = frames[::2]
    frames[0].save("hooded.gif", save_all=True, append_images=frames[1:], duration=240,
                   loop=0, transparency=CLEAR, disposal=2)


if __name__ == "__main__":
    main()
