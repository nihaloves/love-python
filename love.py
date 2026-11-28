import math as m
import random as r
import turtle as t
import tkinter.font as tkf

SC = 21
OY = 20
DURATION = 10
TICK = 16
ANIM = 42
LIFT = 34
GAP = 7
SIZES = (9, 10, 11, 12)
FONT = "Arial"
BG = "#14070E"
HOLD_BEFORE_VANISH = 1600
SPARKLE_INTERVAL = 95
SPARKLE_BURST = 6
VANISH_FRAMES = 60
PAUSE_AFTER_VANISH = 900

s = t.Screen()
s.setup(800, 800)
s.bgcolor(BG)
s.title("Love Heart")
s.tracer(0)

cv = s.getcanvas()
rng = r.Random(11)

PHRASES = [
    # English
    "I love you",

    # European languages
    "Seni seviyorum",          # Turkish
    "Te amo",                  # Spanish
    "Je t'aime",               # French
    "Ich liebe dich",          # German
    "Ti amo",                  # Italian
    "Eu te amo",               # Portuguese
    "Я тебя люблю",            # Russian
    "Я тебе кохаю",            # Ukrainian
    "Ik hou van jou",          # Dutch
    "Jag älskar dig",          # Swedish
    "Kocham cię",             # Polish
    "Jeg elsker deg",         # Norwegian
    "Jeg elsker dig",         # Danish
    "Rakastan sinua",         # Finnish
    "Te iubesc",              # Romanian
    "Miluji tě",              # Czech
    "Ľúbim ťa",              # Slovak
    "Szeretlek",              # Hungarian
    "Volim te",               # Croatian
    "Обичам те",              # Bulgarian
    "Σ' αγαπώ",               # Greek
    "Aš tave myliu",          # Lithuanian
    "Es tevi mīlu",           # Latvian
    "Ma armastan sind",       # Estonian
    "Ég elska þig",           # Icelandic

    # Indian languages
    "ഞാൻ നിന്നെ സ്നേഹിക്കുന്നു",       # Malayalam
    "நான் உன்னை காதலிக்கிறேன்",        # Tamil
    "నేను నిన్ను ప్రేమిస్తున్నాను",     # Telugu
    "ನಾನು ನಿನ್ನನ್ನು ಪ್ರೀತಿಸುತ್ತೇನೆ",    # Kannada
    "আমি তোমাকে ভালোবাসি",              # Bengali
    "मुझे तुमसे प्यार है",              # Hindi
    "मैं तुमसे प्यार करता हूँ",         # Hindi (masculine)
    "मैं तुमसे प्यार करती हूँ",         # Hindi (feminine)
    "माझं तुझ्यावर प्रेम आहे",          # Marathi
    "હું તને પ્રેમ કરું છું",           # Gujarati
    "ਮੈਂ ਤੈਨੂੰ ਪਿਆਰ ਕਰਦਾ ਹਾਂ",         # Punjabi
    "म तिमीलाई माया गर्छु",             # Nepali
    "මම ඔයාට ආදරෙයි",                 # Sinhala

    # East Asian languages
    "사랑해",                  # Korean
    "愛してる",                # Japanese
    "我爱你",                  # Chinese (Simplified)
    "我愛你",                  # Chinese (Traditional)

    # Southeast Asian languages
    "ฉันรักเธอ",              # Thai
    "Anh yêu em",              # Vietnamese
    "Aku cinta kamu",          # Indonesian
    "Mahal kita",              # Filipino
    "ខ្ញុំស្រឡាញ់អ្នក",        # Khmer
    "ຂ້ອຍຮັກເຈົ້າ",        # Lao

    # Middle Eastern languages
    "أحبك",                    # Arabic
    "دوستت دارم",              # Persian
    "אני אוהב אותך",           # Hebrew

    # African languages
    "Nakupenda",               # Swahili
    "Mo nifẹ rẹ",              # Yoruba
    "Ngiyakuthanda",           # Zulu
    "Ndimakukonda",            # Chichewa

    # Other
    "Te quiero mucho",
    "Love you forever",
    "You are my universe",
    "Mon amour",
    "Mi amor",
    "Amore mio",
    "Forever yours",
]

_fonts = {}


def font_for(size):
    if size not in _fonts:
        _fonts[size] = tkf.Font(
            root=cv, family=FONT, size=size, weight="bold"
        )
    return _fonts[size]


def heart(a):
    x = 16 * (m.sin(a) ** 3)
    y = (
        13 * m.cos(a)
        - 5 * m.cos(2 * a)
        - 2 * m.cos(3 * a)
        - m.cos(4 * a)
    )
    return x * SC, y * SC + OY


def hx(c):
    return "#%02x%02x%02x" % tuple(
        int(max(0, min(1, v)) * 255) for v in c
    )


def mix(a, b, k):
    return tuple(p + (q - p) * k for p, q in zip(a, b))


def dim(c, k):
    return tuple(v * k for v in c)


POLY = [heart(2 * m.pi * i / 720) for i in range(720)]
EDGES = list(zip(POLY, POLY[1:] + POLY[:1]))
YMAX = max(p[1] for p in POLY)
YMIN = min(p[1] for p in POLY)
CY = (YMAX + YMIN) / 2


def spans(y):
    xs = []
    for (x1, y1), (x2, y2) in EDGES:
        if (y1 <= y < y2) or (y2 <= y < y1):
            xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
    xs.sort()
    return list(zip(xs[0::2], xs[1::2]))


def intersect(A, B):
    out = []
    for a in A:
        for b in B:
            lo, hi = max(a[0], b[0]), min(a[1], b[1])
            if hi - lo > 14:
                out.append((lo, hi))
    return out


def phrase_cycle():
    while True:
        order = PHRASES[:]
        rng.shuffle(order)
        yield from order


def build():
    cycle = phrase_cycle()
    row_h = max(font_for(z).metrics("linespace") for z in SIZES) + 4
    half = row_h / 2
    placed = []

    y = YMAX - half
    while y > YMIN + half:
        row = intersect(spans(y + half), spans(y - half))

        for lo, hi in row:
            lo += 4
            hi -= 4
            cur = lo + rng.uniform(0, 8)
            line = []

            while True:
                fit = None
                for _ in range(10):
                    text = next(cycle)
                    size = rng.choice(SIZES)
                    w = font_for(size).measure(text)
                    if cur + w <= hi:
                        fit = (text, size, w)
                        break
                if not fit:
                    break
                text, size, w = fit
                line.append([cur + w / 2, text, size, w])
                cur += w + GAP

            if not line:
                continue

            if len(line) > 1:
                left = hi - (line[-1][0] + line[-1][3] / 2)
                for i, it in enumerate(line):
                    it[0] += left * i / (len(line) - 1)
            else:
                line[0][0] = (lo + hi) / 2

            for i, (x, text, size, w) in enumerate(line):
                edge = i == 0 or i == len(line) - 1
                placed.append(dict(x=x, y=y, text=text, size=size, edge=edge))

        y -= row_h

    berry_plum = (0.52, 0.14, 0.34)
    rose_coral = (0.86, 0.34, 0.58)
    blush_pink = (0.97, 0.68, 0.82)
    for p in placed:
        rad = min(1.0, math_dist(p["x"], p["y"]))
        base = mix(berry_plum, rose_coral, 0.25 + 0.75 * rad)
        base = mix(base, blush_pink, rng.uniform(0, 0.35) + (0.3 if p["edge"] else 0))
        p["color"] = tuple(min(1, v) for v in base)
        p["rad"] = rad

    edges = [p for p in placed if p["edge"]]
    inner = [p for p in placed if not p["edge"]]
    edges.sort(key=lambda p: m.atan2(p["x"], p["y"] - CY) % (2 * m.pi))
    inner.sort(key=lambda p: -p["rad"] + rng.uniform(0, 0.08))
    return edges + inner


def math_dist(x, y):
    return m.hypot(x / (16 * SC), (y - CY) / (14.5 * SC))


FLASH = (1.0, 0.88, 0.94)
formed_items = []
active = []
vanish_frame = 0
vanish_started = False
BGC = tuple(int(BG[i:i + 2], 16) / 255 for i in (1, 3, 5))
ORDER = []
items = None
RATE = 1.0
acc = 0.0
spawning = False


def clamp(v):
    return max(0.0, min(1.0, v))


def spawn(p):
    x, y = p["x"], -p["y"]
    size, text, c = p["size"], p["text"], p["color"]
    font = (FONT, size, "bold")
    big = (FONT, size + 1, "bold")

    shadow = cv.create_text(x + 2, y + 3, text=text, font=font, fill=BG)
    halo = cv.create_text(x, y, text=text, font=big, fill=BG)
    main = cv.create_text(x, y - LIFT, text=text, font=font, fill=BG)

    center_y = -CY
    dx_from_center = x
    dy_from_center = y - center_y
    base_angle = m.atan2(dy_from_center, dx_from_center)
    spiral_dir = rng.choice((-1.0, 1.0))
    burst_dist = rng.uniform(45, 95)
    sparkle_offset = rng.uniform(0.0, 0.28)

    p.update(
        shadow=shadow, halo=halo, main=main,
        f=0, dx=rng.uniform(-10, 10),
        base_angle=base_angle, spiral_dir=spiral_dir,
        burst_dist=burst_dist, sparkle_offset=sparkle_offset
    )
    formed_items.append((
        shadow, halo, main, x, y, c,
        base_angle, spiral_dir, burst_dist, sparkle_offset
    ))
    active.append(p)


def animate(p):
    p["f"] += 1
    u = clamp(p["f"] / ANIM)
    e = 1 - (1 - u) ** 3
    c = p["color"]
    x, y = p["x"], -p["y"]
    hover = (1 - e) * LIFT
    px = x + p["dx"] * (1 - e)
    py = y - hover

    cv.itemconfig(p["shadow"], fill=hx(mix(BGC, dim(c, 0.30), e)))
    cv.itemconfig(p["halo"], fill=hx(mix(BGC, dim(c, 0.20), e * e)))
    cv.coords(p["halo"], px, py)

    flash = 0.75 * math_sin(clamp((u - 0.55) / 0.45))
    col = mix(mix(BGC, c, e ** 1.5), FLASH, flash)
    cv.itemconfig(p["main"], fill=hx(col))
    cv.coords(p["main"], px, py)

    if u >= 1:
        cv.coords(p["halo"], x, y)
        cv.coords(p["main"], x, y)
        cv.itemconfig(p["main"], fill=hx(c))
        return False
    return True


def math_sin(v):
    return m.sin(m.pi * v)


def start_cycle():
    global ORDER, items, RATE, acc, spawning, formed_items, active, vanish_frame, vanish_started
    try:
        cv.delete("all")
    except Exception:
        pass
    formed_items = []
    active = []
    vanish_frame = 0
    vanish_started = False
    ORDER = build()
    items = iter(ORDER)
    RATE = max(0.1, len(ORDER) / (DURATION * 1000 / TICK))
    acc = 0.0
    spawning = True
    step()


def step():
    global spawning, acc
    if spawning:
        acc += RATE
        try:
            while acc >= 1:
                acc -= 1
                spawn(next(items))
        except StopIteration:
            spawning = False

    active[:] = [p for p in active if animate(p)]

    if not spawning and not active:
        cv.after(HOLD_BEFORE_VANISH, begin_vanish)
        cv.after(60, sparkle_hold)
        return
    cv.after(TICK, step)


def _safe_coords(item_id, x, y):
    try:
        cv.coords(item_id, x, y)
    except Exception:
        pass


def _safe_fill(item_id, color_hex):
    try:
        cv.itemconfig(item_id, fill=color_hex)
    except Exception:
        pass


def _fade_sparkle(main_id, base_color, step_idx, total_steps):
    if vanish_started:
        return
    t_norm = clamp(step_idx / max(1, total_steps))
    strength = 0.65 * (1.0 - t_norm)
    _safe_fill(main_id, hx(mix(base_color, FLASH, strength)))
    if step_idx < total_steps:
        cv.after(35, lambda: _fade_sparkle(main_id, base_color, step_idx + 1, total_steps))
    else:
        _safe_fill(main_id, hx(base_color))


def sparkle_hold():
    if vanish_started or not formed_items:
        return
    picks = rng.sample(formed_items, min(SPARKLE_BURST, len(formed_items)))
    for _, _, main, _, _, c, _, _, _, _ in picks:
        _fade_sparkle(main, c, 0, 6)
    cv.after(SPARKLE_INTERVAL, sparkle_hold)


def begin_vanish():
    global vanish_started
    if vanish_started:
        return
    vanish_started = True
    vanish()


def vanish():
    global vanish_frame
    vanish_frame += 1
    u = clamp(vanish_frame / VANISH_FRAMES)

    for shadow, halo, main, x, y, c, base_angle, spiral_dir, burst_dist, sparkle_off in formed_items:
        local_u = clamp((u - sparkle_off) / max(0.1, 1.0 - sparkle_off))
        ease_out = 1.0 - ((1.0 - local_u) ** 2.2)
        swirl_angle = base_angle + spiral_dir * (1.15 * ease_out)
        radial_offset = burst_dist * (ease_out ** 1.25)

        px = x + m.cos(swirl_angle) * radial_offset
        py = y + m.sin(swirl_angle) * radial_offset

        _safe_coords(shadow, px + 2, py + 3)
        _safe_coords(halo, px, py)
        _safe_coords(main, px, py)

        sparkle = math_sin(clamp((local_u - 0.1) / 0.5)) * 0.65
        faded_base = mix(c, FLASH, sparkle)
        fade_factor = local_u ** 1.6
        final_main = mix(faded_base, BGC, fade_factor)
        final_halo = mix(dim(c, 0.20), BGC, fade_factor)
        final_shadow = mix(dim(c, 0.30), BGC, fade_factor)

        _safe_fill(main, hx(final_main))
        _safe_fill(halo, hx(final_halo))
        _safe_fill(shadow, hx(final_shadow))

    if u >= 1.0:
        cv.after(PAUSE_AFTER_VANISH, start_cycle)
        return

    cv.after(TICK, vanish)


try:
    cv.after(200, start_cycle)
    t.done()
except (t.Terminator, Exception):
    pass