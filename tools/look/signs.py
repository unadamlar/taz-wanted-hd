"""Build crisp sign and dial textures. Run with the texture output folder and rsvg-convert on PATH and DejaVu Sans Bold installed."""

import subprocess
import sys
from math import cos, sin, tau
from pathlib import Path


def save(name, art, w=100, h=100, width=512):
    path = Path(sys.argv[1]) / (name + ".png")
    path.parent.mkdir(parents=True, exist_ok=True)
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{width}" height="{round(width * h / w)}">{art}</svg>'
    path.write_bytes(subprocess.check_output(["rsvg-convert"], input=svg.encode()))


def rect(x, y, w, h, fill, r=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="#{fill}"/>'


def disk(x, y, radius, fill):
    return f'<circle cx="{x}" cy="{y}" r="{radius}" fill="#{fill}"/>'


def path(d, fill):
    return f'<path d="{d}" fill="#{fill}"/>'


def label(text, x, y, size, colour, stretch=1):
    return (f'<text transform="translate({x} {y}) scale({stretch} 1)" text-anchor="middle" '
            f'font-family="DejaVu Sans" font-weight="bold" font-size="{size}" fill="#{colour}">{text}</text>')


red, black, white = "cb141b", "0e0b17", "ffffff"
paper = rect(0, 0, 100, 100, white)
slide = "aqua/textures/aquaslidesigns"
save(slide + "6", disk(50, 49, 47, "8c0c14") + disk(50, 49, 45, red) + rect(8, 43, 84, 13, white)
     + label("DO NOT", 50, 38, 17, white, .93) + label("ENTER", 50, 73, 17, white))
save(slide + "7", paper + path("M0 0H100L50 100Z", red) + path("M18 12H82L50 76Z", white)
     + label("YIELD", 50, 31, 18, red, .54))
save(slide + "1", paper + path("M81 79H68V42H30V53L10 35L30 17V29H71Q81 29 81 39Z", black)
     + '<circle cx="50" cy="50" r="43" fill="none" stroke="#cf1115" stroke-width="10"/>'
     + path("M14 21L21 14L86 79L79 86Z", red))
board = paper + rect(3, 3, 94, 94, black, 14) + rect(6, 6, 88, 88, white, 11)
save(slide + "4", board + path("M26 61Q26 26 60 22V12L84 29L60 46V36Q41 38 41 61Z", black)
     + label("ONLY", 50, 86, 24, black))
save(slide + "5", board + label("SPEED", 50, 29, 22, black, .92) + label("LIMIT", 50, 50, 22, black)
     + label("50", 50, 88, 46, black))
save(slide + "10", path("M24 2H76L100 50L76 98H24L0 50Z", red)
     + path("M26 6H74L96 50L74 94H26L4 50Z", white) + path("M27 8H73L94 50L73 92H27L6 50Z", red)
     + label("STOP", 50, 67, 45, white, .53))
save(slide + "3", paper + path("M50 1L100 99H0Z", red) + path("M50 15L89 92H11Z", white)
     + label("!", 50, 83, 68, black))
save(slide + "8", paper + path("M50 2L98 50L50 98L2 50Z", black)
     + path("M50 5L95 50L50 95L5 50Z", "f9dc26") + disk(50, 65, 16, red)
     + path("M50 10L63 24H56V42H44V24H37Z", black))
save(slide + "9", board + rect(18, 19, 47, 59, black) + rect(21, 22, 41, 53, white)
     + rect(22, 23, 39, 51, black) + disk(35, 40, 7, white) + disk(35, 40, 5, black)
     + disk(35, 40, 3, white) + disk(51, 61, 4, white) + disk(51, 61, 2, black)
     + "".join(rect(69 + i * 4, 33 + i * 3, 2, 32 - i * 6, black, 1) for i in range(4)))
save("westhub/textures/speedsign", disk(50, 50, 48, red) + disk(50, 50, 43, white)
     + label("80", 50, 69, 53, black, .83))
save("grandc/textures/road_barrier_stop", rect(0, 0, 100, 100, black)
     + path("M29 2H71L98 29V71L71 98H29L2 71V29Z", white)
     + path("M30 5H70L95 30V70L70 95H30L5 70V30Z", red) + label("STOP!", 50, 65, 41, white, .52))

# The helmet animation starts at one and wraps to zero on frame nine.
helmet = rect(0, 0, 100, 100, black) + rect(0, 3, 100, 94, "db2220") + rect(30, 0, 40, 100, black)
helmet += rect(34, 3, 10, 94, white) + rect(47, 3, 6, 94, red) + rect(56, 3, 10, 94, white)
helmet += disk(50, 50, 37, black) + disk(50, 50, 31, white)
for frame, digit in enumerate("1234567890"):
    save(f"crashhelmet/crashhelmet_numbers01.frame{frame}", helmet + label(digit, 50, 71, 57, black, .73), width=256)

# Keep the six-texel advance and the short colon cell at the end of the watch strip.
def segments(digit, x, y, colour):
    bars = ("abcdef", "bc", "abdeg", "abcdg", "bcfg", "acdfg", "acdefg", "abc", "abcdefg", "abcdfg")
    art = ""
    for s in bars[int(digit)]:
        if s in "agd":
            art += rect(x + .65, y + "agd".index(s) * 4, 3.7, .85, colour, .25)
        else:
            art += rect(x + (4.1 if s in "bc" else 0), y + (.7 if s in "bf" else 4.7), .85, 3.45, colour, .25)
    return art


watch = rect(0, 0, 64, 16, "000000") + "".join(segments(d, d * 6, 0, white) for d in range(10))
save("playpen/costume/watchdigits", watch + disk(62, 3, .92, white) + disk(62, 7, .92, white), 64, 16)
case = rect(0, 0, 100, 100, "000000") + path("M3 43L24 22H76L96 43V63L78 82H20L3 65Z", "ce0e13")
case += path("M8 45L26 27H74L91 45V61L76 77H22L8 62Z", "05040a") + rect(19, 40, 60, 24, "78847a")
save("resobjs/textures/watchfront1", case + label("TAZIO", 50, 37, 8, "dfdfde", 1.24))

for name, bg, colour, radius, ticks, numbered in [
    ("frontend/textures/clockface", "0a26aa", "243dab", 47, 12, True),
    ("museum/textures/chessclock", "ffff42", "312947", 46, 12, True),
    ("boss1_outro/clockface", "cc1220", black, 44, 12, False),
    ("frontend/textures/clock_face", "218c08", black, 40, 8, False),
]:
    face = rect(0, 0, 100, 100, bg) + disk(50, 50, radius + 1, "b8bfd4")
    face += disk(50, 50, radius, "c4def2" if ticks == 8 else "fffefa")
    ticks = 8 if ticks == 8 else 12
    for hour in range(1, ticks + 1):
        a = hour * tau / ticks
        if numbered and hour % 3 == 0:
            face += label(hour, 50 + 36 * sin(a), 55 - 36 * cos(a), 15, colour, .86)
        else:
            face += f'<g transform="rotate({hour * 360 / ticks} 50 50)">' + rect(48.7, 53 - radius, 2.6, 7, colour, .7) + '</g>'
    if "museum" in name:
        face += disk(50, 50, 9.5, "ffde45") + disk(50, 50, 3.5, "d8af1c")
    save(name, face)

# These four cutouts are shared by the construction site, department store and museum.
for i, (outline, x, y, angle) in enumerate([
    ("M11 125Q78 48 229 32L244 136Q118 123 63 228Z", 121, 102, -21),
    ("M6 91C131 126 128 45 248 91L218 189C154 135 141 227 32 191Z", 125, 137, -12),
    ("M5 137Q112 72 165 3L246 133L57 239Z", 125, 124, -35),
    ("M7 173Q116 85 176 4L250 81Q127 145 79 250Z", 129, 116, -44),
], 1):
    note = f'<path d="{outline}" fill="#38df48" stroke="#095428" stroke-width="6" stroke-linejoin="round"/>'
    note += f'<g transform="translate({x} {y}) rotate({angle})">' + disk(0, 0, 38, "26bf41")
    note += label("$", 0, 24, 76, "064722") + disk(-75, 0, 8, "107137") + disk(75, 0, 8, "107137") + '</g>'
    save(f"contruct/textures/cash{i}", note, 256, 256)
crate = rect(0, 0, 100, 100, "bfc9ff") + rect(3, 3, 94, 94, "364380") + rect(8, 8, 84, 84, "5f6db2")
for x in (11, 28, 45, 62, 79):
    crate += rect(x, 8, 1, 84, "495796")
save("goldmine/textures/cash_crate_side", crate + label("$", 50, 79, 91, white) + label("$", 50, 78, 87, "006827"))

plate = rect(0, 0, 200, 100, "c90d0b") + rect(0, 87, 200, 13, "e7911b")
plate += '<g transform="rotate(-4 100 48)">' + rect(44, 13, 114, 67, "b96c12", 8)
plate += rect(44, 10, 112, 64, "ffdc42", 8) + disk(49, 42, 3, "cf7928") + disk(151, 42, 3, "cf7928")
save("goldmine_ecs/mcart_no_plate", plate + label("SAM - 1", 100, 55, 36, "5b145f", .61) + '</g>', 200, 100)

glass = path("M0 0H200V100H127V81H72V100H0Z", "535984")
glass += path("M4 4H196V96H130V78H69V96H4Z", "b3bad5")
glass += path("M4 10L64 58V70L4 22Z M130 4L196 55V68L113 4Z", "d2d6e8")
for i, letter in enumerate("TICKETS"):
    glass += f'<g transform="translate(100 80) rotate({(i - 3) * 16})">' + label(letter, 0, -55, 16, "26335b", .88) + '</g>'
glass += path("M100 42L106 54L120 56L109 65L111 78L100 72L89 78L91 65L80 56L94 54Z", "ce3033")
glass += path("M100 46L105 56L115 57L106 64L108 74L100 69L92 74L94 64L85 57L95 56Z", white)
save("cityhub/textures/ticketwindow", glass + label("G", 100, 67, 18, "2d75ae"), 200, 100, 1024)

# Decorative till readout. The middle reel in the original is only three pixels wide.
till = rect(0, 0, 64, 32, "24bde7") + rect(1, 1, 62, 30, "135ab7") + rect(3, 3, 58, 26, "102b76")
till += rect(5, 5, 54, 22, "124880") + path("M5 5H59V10L5 22Z", "17548d")
for i, digit in enumerate("689"):
    x = 16 * (i + 1)
    till += rect(x - 6, 9, 12, 17, "082e5c", 1) + segments(digit, x - 2.5, 14, "8df8ff")
save("deptstr/textures/cashwindow", till, 64, 32)

meter = disk(50, 49, 47, "b70616") + disk(50, 49, 44, "fa1722") + disk(50, 49, 40, "ffa1a6")
for angle in range(-48, 49, 16):
    meter += f'<g transform="rotate({angle} 50 49)">' + rect(49, 8, 2, 8, "cc1025", 1) + '</g>'
meter += path("M20 24L39 26L34 30L51 46L46 51L29 35L25 40Z", "fffaf1")
save("cityhub/textures/parkingmeter", meter + disk(50, 49, 19, "433953") + disk(50, 49, 17, "858296"))
save("contruct/costume/swatcaplogo", rect(0, 0, 100, 100, "000000") + label("S.W.A.T.", 51, 72, 65, "1925ad", .3))

crate = rect(0, 0, 100, 100, "223962") + rect(3, 3, 94, 94, "395786", 3)
for x in (10, 90):
    for y in (10, 90):
        crate += disk(x, y, 5, "1a2e52") + disk(x, y - 1, 4, "829bc2")
crate += '<g transform="rotate(39 50 50)">' + label("DYN-O-MITE", 50, 60, 29, "142448", 0.53)
crate += label("DYN-O-MITE", 50, 58, 29, "fff6ce", 0.53) + '</g>'
save("westboss/textures/exp_crate", crate)
