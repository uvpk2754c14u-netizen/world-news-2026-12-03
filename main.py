import os
import struct
import zlib
from pathlib import Path


WIDTH = 1024
HEIGHT = 1024

BG = (7, 17, 28)
PANEL = (14, 30, 43)
SEA = (10, 28, 41)
GRID = (20, 45, 59)
LAND = (25, 51, 63)
LAND_ALT = (21, 45, 57)
WHITE = (238, 241, 231)
MUTED = (143, 167, 177)
GOLD = (255, 197, 98)
CYAN = (77, 211, 218)
CORAL = (255, 117, 101)
BLUE = (117, 168, 255)
GREEN = (137, 219, 171)
VIOLET = (190, 160, 255)


FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01111", "10000", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "J": ("00111", "00010", "00010", "00010", "10010", "10010", "01100"),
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
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "10000", "11110", "00001", "00001", "11110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "00110", "00110"),
    ",": ("00000", "00000", "00000", "00000", "00110", "00110", "00100"),
    ":": ("00000", "00110", "00110", "00000", "00110", "00110", "00000"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
}


def fill_rect(x, y, width, height, color):
    x0 = max(0, x)
    x1 = min(WIDTH, x + width)
    y0 = max(0, y)
    y1 = min(HEIGHT, y + height)
    if x0 >= x1 or y0 >= y1:
        return
    row = bytes(color) * (x1 - x0)
    for py in range(y0, y1):
        start = x0 * 3
        pixels[py][start : x1 * 3] = row


def draw_line(x0, y0, x1, y1, color, thickness=1):
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    error = dx + dy
    while True:
        fill_rect(x0 - thickness // 2, y0 - thickness // 2, thickness, thickness, color)
        if x0 == x1 and y0 == y1:
            break
        twice = 2 * error
        if twice >= dy:
            error += dy
            x0 += sx
        if twice <= dx:
            error += dx
            y0 += sy


def fill_circle(cx, cy, radius, color):
    radius_sq = radius * radius
    for y in range(-radius, radius + 1):
        half = int((radius_sq - y * y) ** 0.5)
        fill_rect(cx - half, cy + y, half * 2 + 1, 1, color)


def fill_polygon(points, color):
    min_y = max(0, min(y for _, y in points))
    max_y = min(HEIGHT - 1, max(y for _, y in points))
    for y in range(min_y, max_y + 1):
        crossings = []
        for index, (x0, y0) in enumerate(points):
            x1, y1 = points[(index + 1) % len(points)]
            if y0 <= y < y1:
                crossings.append(x0 + (y - y0) * (x1 - x0) // (y1 - y0))
            elif y1 <= y < y0:
                crossings.append(x1 + (y - y1) * (x0 - x1) // (y0 - y1))
        crossings.sort()
        for index in range(0, len(crossings) - 1, 2):
            left = crossings[index]
            right = crossings[index + 1]
            fill_rect(left, y, right - left + 1, 1, color)


def draw_text(x, y, text, color, scale=1):
    cursor = x
    for character in text.upper():
        glyph = FONT.get(character, FONT["?"])
        for row, pattern in enumerate(glyph):
            for column, bit in enumerate(pattern):
                if bit == "1":
                    fill_rect(
                        cursor + column * scale,
                        y + row * scale,
                        scale,
                        scale,
                        color,
                    )
        cursor += 6 * scale
    return cursor


def wrap_text(text, max_width, scale):
    max_chars = max(1, max_width // (6 * scale))
    lines = []
    current = ""
    for word in text.split():
        candidate = word if not current else current + " " + word
        if len(candidate) <= max_chars:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_wrapped(x, y, text, color, scale, max_width, line_gap=0):
    line_height = 8 * scale + line_gap
    for line in wrap_text(text, max_width, scale):
        draw_text(x, y, line, color, scale)
        y += line_height
    return y


def draw_marker(x, y, color):
    fill_circle(x, y, 10, (8, 21, 32))
    fill_circle(x, y, 7, color)
    fill_circle(x, y, 3, WHITE)


def png_chunk(kind, data):
    checksum = zlib.crc32(kind + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", checksum)


def render():
    global pixels
    pixels = [bytearray(BG * WIDTH) for _ in range(HEIGHT)]

    fill_rect(0, 0, WIDTH, 9, CYAN)
    draw_text(38, 28, "THURSDAY / 03 DECEMBER 2026", GOLD, 2)
    draw_text(35, 67, "THE WORLD IN ONE DAY", WHITE, 5)
    draw_text(39, 125, "A GLOBAL NEWS DISPATCH", MUTED, 2)
    draw_line(36, 159, 988, 159, GRID, 2)

    fill_rect(30, 177, 964, 217, SEA)
    for x in range(78, 980, 90):
        draw_line(x, 184, x, 387, GRID)
    for y in range(205, 388, 46):
        draw_line(38, y, 986, y, GRID)

    fill_polygon(
        [(97, 226), (145, 203), (207, 208), (236, 229), (276, 238),
         (289, 261), (265, 275), (249, 304), (222, 314), (204, 349),
         (180, 341), (163, 305), (133, 292), (120, 269), (97, 258)],
        LAND,
    )
    fill_polygon(
        [(250, 320), (280, 326), (302, 354), (292, 386), (278, 411),
         (270, 441), (250, 452), (242, 419), (231, 396), (235, 366)],
        LAND_ALT,
    )
    fill_polygon(
        [(462, 230), (490, 218), (520, 226), (531, 244), (518, 257),
         (494, 258), (479, 250)],
        LAND_ALT,
    )
    fill_polygon(
        [(490, 266), (526, 264), (550, 282), (548, 309), (532, 326),
         (528, 354), (507, 373), (486, 351), (479, 322), (468, 296)],
        LAND,
    )
    fill_polygon(
        [(516, 225), (563, 207), (631, 208), (674, 223), (718, 219),
         (764, 234), (820, 232), (866, 250), (913, 250), (943, 270),
         (928, 287), (885, 282), (849, 299), (810, 293), (786, 310),
         (749, 302), (714, 316), (680, 300), (652, 281), (620, 282),
         (592, 263), (560, 266), (539, 248)],
        LAND,
    )
    fill_polygon(
        [(734, 328), (770, 320), (809, 329), (833, 346), (817, 364),
         (781, 365), (753, 353)],
        LAND_ALT,
    )
    fill_polygon(
        [(827, 364), (862, 360), (886, 371), (879, 384), (847, 386)],
        LAND,
    )

    for x, y, color in (
        (544, 248, CORAL),
        (747, 267, GOLD),
        (788, 283, VIOLET),
        (552, 318, BLUE),
        (586, 340, CORAL),
        (686, 328, GREEN),
        (277, 300, GOLD),
        (727, 370, CYAN),
    ):
        draw_marker(x, y, color)
    draw_text(755, 188, "DATELINE MARKERS", MUTED, 1)

    stories = [
        ("EUROPE / UKRAINE / KYIV",
         "RUSSIAN STRIKES DAMAGE GERMAN EMBASSY", "REUTERS / DW", CORAL),
        ("EAST ASIA / BEIJING",
         "KIM AND XI MEET DURING CHINA STATE VISIT", "REUTERS", GOLD),
        ("EAST ASIA / SOUTH KOREA",
         "TOP COURT UPHOLDS KIM KEON HEE'S 5-YEAR TERM",
         "REUTERS / KOREA HERALD", VIOLET),
        ("MIDDLE EAST / GAZA",
         "WINTER RAIN FLOODS DISPLACEMENT CAMPS", "REUTERS / CNN", BLUE),
        ("MIDDLE EAST / RIYADH",
         "MISSILE DEBRIS INJURES FOUR PEOPLE", "AL JAZEERA / GUARDIAN", CORAL),
        ("SOUTH ASIA / NEPAL",
         "THOUSANDS MISSING AFTER AUGUST FLOODS DECLARED DEAD",
         "BBC / DW", GREEN),
        ("CARIBBEAN / HAITI",
         "HAITI DEPLOYS SALVADORAN TROOPS IN GANG PUSH",
         "FRANCE 24", GOLD),
        ("SOUTHEAST ASIA / MALAYSIA",
         "EX-PM MUHYIDDIN ACQUITTED OF SEDITION",
         "REUTERS", CYAN),
    ]

    card_width = 468
    card_height = 128
    left_x = 36
    right_x = 520
    first_y = 411
    row_step = 137
    for index, (place, headline, source, accent) in enumerate(stories):
        column = index % 2
        row = index // 2
        x = left_x if column == 0 else right_x
        y = first_y + row * row_step
        fill_rect(x, y, card_width, card_height, PANEL)
        fill_rect(x, y, 5, card_height, accent)
        draw_text(x + 18, y + 13, place, accent, 2)
        headline_bottom = draw_wrapped(
            x + 18,
            y + 41,
            headline,
            WHITE,
            3,
            card_width - 36,
            line_gap=1,
        )
        source_y = max(y + 111, headline_bottom + 2)
        draw_text(x + 18, source_y, source, MUTED, 1)

    draw_line(36, 974, 988, 974, GRID)
    draw_text(38, 987, "WORLD DESK / REPORTS FILED 03 DECEMBER 2026", MUTED, 1)

    raw = b"".join(b"\x00" + bytes(row) for row in pixels)
    compressed = zlib.compress(raw, 9)
    header = struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", header)
        + png_chunk(b"IDAT", compressed)
        + png_chunk(b"IEND", b"")
    )


def main():
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "entry.png").write_bytes(render())


if __name__ == "__main__":
    main()
