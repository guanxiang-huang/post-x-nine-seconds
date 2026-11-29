"""Draw the ten-second vertical clip for the make.fun bounty
"post-x-nine-seconds-before-the-20261129-0600".

The clip is a fictional contest clock running down its last nine seconds.
A giant digit ticks 9 down to 1 while entries keep landing in the feed
and the leaderboard keeps moving; at zero the board freezes under a
LOCKED stamp, and the final two and a half seconds are make.fun's
referral end card carrying our code. The stakes and the last entry are
stated on screen: $100 across 50 places, first place takes $20, and the
last entry, "Nine seconds", lands with 0.8 seconds to spare.

Frames are drawn here with Pillow and the tick/thud audio is synthesised
here too; build.sh stitches frames, card and audio into the mp4.
Everything is drawn from scratch — no third-party images or footage.
"""

import math, os
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from struct import pack as pack_short
from wave import open as open_wave

CANVAS = (1080, 1920)
FPS = 30
SECONDS = 10.0
SLOT = 0.8  # seconds each countdown digit stays on screen
TOTAL_FRAMES = int(FPS * SECONDS)
FRAMES_DIR = "frames"
DEJAVU_DIR = "/usr/share/fonts/truetype/dejavu"


def load_font(filename, size):
    return ImageFont.truetype(os.path.join(DEJAVU_DIR, filename), size)


BIG = load_font("DejaVuSans-Bold.ttf", 560)
TITLE = load_font("DejaVuSans-Bold.ttf", 96)
SUB = load_font("DejaVuSans-Bold.ttf", 46)
FEED = load_font("DejaVuSansMono.ttf", 34)
FEED_BOLD = load_font("DejaVuSansMono-Bold.ttf", 34)
BOARD = load_font("DejaVuSansMono.ttf", 36)
BOARD_BOLD = load_font("DejaVuSansMono-Bold.ttf", 36)
SMALL = load_font("DejaVuSans.ttf", 34)
LOCK = load_font("DejaVuSans-Bold.ttf", 150)

WHITE = (255, 255, 255)
SOFT = (196, 178, 205)
PINK = (255, 0, 128)
SHADOW_PINK = (120, 0, 64)
HOT_PINK = (255, 120, 170)
AMBER = (255, 196, 66)
LOCK_RED = (210, 0, 80)
LIVE_GREEN = (90, 220, 120)

FEED_LINES = [
    {"show_at": 0.4, "text": "09.0s  entry #46 lands", "hot": False},
    {"show_at": 2.0, "text": "07.4s  entry #47 lands", "hot": False},
    {"show_at": 3.6, "text": "05.8s  entry #48 lands", "hot": False},
    {"show_at": 5.2, "text": "04.2s  entry #49 lands", "hot": False},
    {"show_at": 6.5, "text": "00.8s  entry #50 lands", "hot": True},
    {"show_at": 6.5, "text": "       'Nine seconds'  <- last entry", "hot": True},
]

BOARD_ROWS = [
    {"place": "1", "name": "@pixel-drift", "points": 1180},
    {"place": "2", "name": "@nova-makes", "points": 1156},
    {"place": "3", "name": "@lucky-beacon", "points": 1129},
]


def make_backdrop():
    """Dark gradient with a magenta glow and a thin pink frame."""
    canvas = Image.new("RGB", CANVAS)
    pen = ImageDraw.Draw(canvas)
    top = (26, 17, 34)
    bottom = (46, 16, 52)
    for row in range(CANVAS[1]):
        mix = row / CANVAS[1]
        pen.line(
            [(0, row), (CANVAS[0], row)],
            fill=tuple(
                int(top[c] + (bottom[c] - top[c]) * mix) for c in range(3)
            ),
        )
    halo = Image.new("RGB", CANVAS, (0, 0, 0))
    halo_pen = ImageDraw.Draw(halo)
    halo_pen.ellipse([-350, -260, 1430, 620], fill=(96, 10, 64))
    halo = halo.filter(ImageFilter.GaussianBlur(180))
    canvas = Image.blend(canvas, Image.blend(canvas, halo, 0.55), 0.6)
    pen = ImageDraw.Draw(canvas)
    pen.rectangle(
        [14, 14, CANVAS[0] - 15, CANVAS[1] - 15], outline=PINK, width=4
    )
    return canvas


BACKDROP = make_backdrop()


def centred(pen, y, text, face, colour):
    width = pen.textlength(text, font=face)
    pen.text(((CANVAS[0] - width) / 2, y), text, font=face, fill=colour)


def draw_frame(index):
    moment = index / FPS
    frame = BACKDROP.copy()
    pen = ImageDraw.Draw(frame, "RGBA")

    pen.rounded_rectangle([300, 64, 780, 122], radius=29, outline=PINK, width=3)
    centred(pen, 74, "$100  ·  50 PLACES", SMALL, AMBER)

    centred(pen, 160, "NINE SECONDS", TITLE, WHITE)
    centred(pen, 268, "BEFORE THE DEADLINE", SUB, SOFT)
    centred(
        pen, 330, "1st takes $20  ·  entries close at 06:00 UTC", SMALL, SOFT
    )

    frozen = moment >= 7.2
    if not frozen:
        left = 9 - int(moment / SLOT)
        left = max(1, left)
        within = (moment % SLOT) / SLOT
        zoom = 1.14 - 0.14 * min(1.0, within * 2.5)
        px = int(560 * zoom)
        face = load_font("DejaVuSans-Bold.ttf", px)
        glyph = str(left)
        gw = pen.textlength(glyph, font=face)
        gx = (CANVAS[0] - gw) / 2
        gy = 470 + (560 - px) / 2
        pen.text((gx + 8, gy + 8), glyph, font=face, fill=SHADOW_PINK)
        pen.text((gx, gy), glyph, font=face, fill=WHITE)
        centred(pen, 1060, "SECONDS TO LOCK", SUB, PINK)
        done = moment / 7.2
        pen.rounded_rectangle(
            [140, 1150, 940, 1174], radius=12, fill=(255, 255, 255, 38)
        )
        if done > 0.01:
            pen.rectangle([140, 1150, 140 + 800 * done, 1174], fill=PINK)
    else:
        face = load_font("DejaVuSans-Bold.ttf", 560)
        glyph = "0"
        gw = pen.textlength(glyph, font=face)
        pen.text(
            ((CANVAS[0] - gw) / 2 + 8, 478), glyph, font=face, fill=SHADOW_PINK
        )
        pen.text(
            ((CANVAS[0] - gw) / 2, 470), glyph, font=face, fill=HOT_PINK
        )
        grow = 1.0 if moment > 7.35 else 0.86 + (moment - 7.2) / 0.15 * 0.14
        stamp_size = int(150 * grow)
        stamp_face = load_font("DejaVuSans-Bold.ttf", stamp_size)
        word = "LOCKED"
        word_w = pen.textlength(word, font=stamp_face)
        box_left = (CANVAS[0] - word_w) / 2 - 46
        box_top = 1040
        box_right = (CANVAS[0] + word_w) / 2 + 46
        box_bottom = 1040 + stamp_size + 44
        pen.rounded_rectangle(
            [box_left, box_top, box_right, box_bottom],
            radius=18,
            fill=LOCK_RED,
        )
        pen.text(
            ((CANVAS[0] - word_w) / 2, box_top + 14),
            word,
            font=stamp_face,
            fill=WHITE,
        )

    cursor = 1240
    pen.text((90, cursor), "ENTRIES LANDING", font=SMALL, fill=SOFT)
    cursor += 52
    for item in FEED_LINES:
        if moment >= item["show_at"]:
            pen.text(
                (90, cursor),
                item["text"],
                font=FEED_BOLD if item["hot"] else FEED,
                fill=(255, 120, 180) if item["hot"] else WHITE,
            )
            cursor += 48

    cursor = 1620
    pen.text((90, cursor), "LEADERBOARD", font=SMALL, fill=SOFT)
    pen.text(
        (880, cursor),
        "FINAL" if frozen else "LIVE",
        font=SMALL,
        fill=AMBER if frozen else LIVE_GREEN,
    )
    cursor += 52
    lift = 0 if frozen else int(moment * 3)
    for row in BOARD_ROWS:
        pen.text((90, cursor), row["place"], font=BOARD_BOLD, fill=AMBER)
        pen.text((150, cursor), row["name"], font=BOARD, fill=WHITE)
        points = f"{row['points'] + lift:,}"
        points_w = pen.textlength(points, font=BOARD_BOLD)
        pen.text((990 - points_w, cursor), points, font=BOARD_BOLD, fill=WHITE)
        cursor += 50

    if frozen:
        centred(
            pen, 1840, "The board is frozen. The next contest opens.", SMALL, SOFT
        )
    else:
        centred(pen, 1840, "One more post can still take it.", SMALL, SOFT)

    frame.save(os.path.join(FRAMES_DIR, f"{index:04d}.png"))


def build_audio(path):
    """Nine ticks, one every SLOT seconds, then a low thud as the board locks."""
    rate = 44100
    total = int(rate * SECONDS)
    wave_data = [0.0] * total
    for tick in range(9):
        start = tick * SLOT
        for j in range(int(rate * 0.07)):
            pos = int(start * rate) + j
            if pos < total:
                decay = math.exp(-j / (rate * 0.02))
                wave_data[pos] += (
                    0.5 * decay * math.sin(2 * math.pi * 1250 * j / rate)
                )
    for j in range(int(rate * 0.35)):
        pos = int(7.2 * rate) + j
        if pos < total:
            decay = math.exp(-j / (rate * 0.09))
            wave_data[pos] += (
                0.8 * decay * math.sin(2 * math.pi * 90 * j / rate)
            )
    with open_wave(path, "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(rate)
        out.writeframes(
            b"".join(
                pack_short("<h", max(-32767, min(32767, int(v * 32767))))
                for v in wave_data
            )
        )


def main():
    os.makedirs(FRAMES_DIR, exist_ok=True)
    for n in range(TOTAL_FRAMES):
        draw_frame(n)
        if n % 60 == 0:
            print(f"drew frame {n} of {TOTAL_FRAMES}")
    here = os.path.dirname(os.path.abspath(__file__))
    build_audio(os.path.join(here, "audio.wav"))
    print("all frames and audio ready")


if __name__ == "__main__": main()
