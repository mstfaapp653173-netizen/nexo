"""Reel 8 — concept 7: تحدي الثانية: منو يرد أسرع؟ (a friendly race: busy human employee vs the AI sales employee,
countdown 3-2-1, split-screen lanes with stopwatches, round 2 at 3 AM, website, winner = the customer, send prompt).
Usage: python3 ad8_speed_challenge.py [t1 t2 ...]  (preview frames) | no args -> v8.mp4 (OUT env)"""
import sys, os, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from functools import lru_cache
from PIL import Image, ImageDraw
from style_ad import (background, brackets, word_img, blurred, site_card, bot_icon, bot_eyes,
                      gradient, text_img, rounded, place, ease_out, ease_back, prog, clamp,
                      NAVY, DNAVY, BLUE, CYAN, PURPLE, WHITE, GRAY, AR, EN, EN_SB, W, H, FPS)
from render import AR_BLACK, AR_REG
from ad4_step_chat import pill, cust_bubble, bot_bubble, overlay, pop, product_card, typing
from ad3_night_story import moon, zzz, night_tint, stars

DUR = 44.0
N = int(DUR * FPS)
CX = W // 2
TY = 1560
RED = (255, 90, 110)

# phrase timings from silencedetect on the voice (starts at 0.0, ends 40.99)
SEG = [(0.0, 1.09), (1.45, 3.11), (3.46, 5.22), (5.66, 6.38), (6.73, 8.29), (8.66, 9.20), (9.52, 11.10),
       (11.39, 13.68), (14.02, 14.68), (14.90, 16.89), (17.24, 19.19), (19.53, 20.64), (20.90, 21.57),
       (21.75, 23.11), (23.32, 24.10), (24.41, 25.04), (25.28, 25.90), (26.33, 27.17), (27.44, 28.56),
       (28.88, 31.50), (31.87, 35.27), (35.60, 36.25), (36.44, 37.81), (38.05, 40.99)]
TEXT = [["هلا بيك صاحب المحل،"], ["تعال نسوي تحدي صغير وحلو:"], ["منو يرد أسرع", "على زبونك؟"], ["زبون يسأل:"],
        ["هذا القميص", "متوفر بالأسود؟"], ["بهالجهة:"], ["موظف شاطر", "بس مشغول،"], ["يدوّر بالمخزن،", "يكتب ويمسح."],
        ["وبهالجهة:"], ["موظف المبيعات الذكي", "من نيكسو."], ["ثلاثة، اثنين، واحد!"], ["البوت رد بثانية:"],
        ["إي متوفر،"], ["وهاي الصور والقياسات،"], ["أثبتلك الطلب؟"], ["والموظف؟"], ["بعده يكتب."],
        ["الجولة الثانية:"], ["الساعة ثلاثة بالليل."], ["الموظف نايم،", "والبوت يرد ويثبّت الطلب."],
        ["وويا موقع احترافي،", "الزبون يشوف كل منتجاتك بنفسه."], ["الفائز؟"], ["زبونك اللي ما ينتظر."],
        ["دزّ هذا الفيديو لصاحب محل", "تعرفه، وراسلنا هسه."]]
ACCENT = {"صاحب", "المحل،", "تحدي", "أسرع", "زبونك؟", "القميص", "بالأسود؟", "مشغول،", "ويمسح.", "موظف", "المبيعات",
          "الذكي", "نيكسو.", "واحد!", "بثانية:", "متوفر،", "الصور", "والقياسات،", "الطلب؟", "يكتب.", "الثانية:",
          "ثلاثة", "بالليل.", "نايم،", "الطلب.", "موقع", "احترافي،", "بنفسه.", "الفائز؟", "زبونك", "ينتظر.", "دزّ",
          "محل", "هسه."}
VO_END = 40.99
T_OUT = 41.05

LINE_T = []
for (s, e), lines in zip(SEG, TEXT):
    allw = [w for ln in lines for w in ln.split()]
    tot = sum(len(w) + 1 for w in allw); acc = 0; rows = []
    for ln in lines:
        row = []
        for w in ln.split():
            row.append((w, w in ACCENT, s + (e - s) * acc / tot)); acc += len(w) + 1
        rows.append(row)
    LINE_T.append([s, None, rows])
for i, L in enumerate(LINE_T):
    L[1] = (LINE_T[i + 1][0] - 0.03) if i + 1 < len(LINE_T) else VO_END

S_ASK, S_EMP, S_BOTC, S_GO = SEG[3][0], SEG[5][0], SEG[8][0], SEG[10][0]
S_RACE, S_STILL, S_R2, S_SITE, S_WIN, S_SEND = SEG[11][0], SEG[15][0], SEG[17][0], SEG[20][0], SEG[21][0], SEG[23][0]

def captions(f, t, y=TY):
    for s, e, rows in LINE_T:
        if t < s - 0.06 or t > e or s >= T_OUT: continue
        out = 1 - prog(t, e - 0.18, 0.18)
        size = 92 if len(rows) == 1 else 80
        ys = [y] if len(rows) == 1 else [y - 58, y + 58]
        for row, yy in zip(rows, ys):
            imgs = [word_img(w, a, size) for w, a, _ in row]
            gap = -40; total = sum(im.width for im in imgs) + gap * (len(imgs) - 1)
            sc = min(1.0, 990 / max(total, 1)); x = W / 2 + total * sc / 2
            for (w, a, st), im in zip(row, imgs):
                if t >= st - 0.06 or st < 0.05:
                    p = 1.0 if st < 0.05 else ease_out(prog(t, st - 0.06, 0.22))
                    place(f, im, x - im.width * sc / 2, yy + (1 - p) * 24, p * out, sc * (1.08 - 0.08 * p))
                x -= (im.width + gap) * sc

def fit(im, maxw):
    if im.width - 80 <= maxw: return im
    r = maxw / (im.width - 80)
    return im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)

# ---------- icons ----------
@lru_cache(None)
def stopwatch_base(s=300, col=WHITE):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); u = s / 60; C = col + (255,)
    d.rounded_rectangle((25 * u, 2 * u, 35 * u, 8 * u), 2 * u, fill=C)
    d.rectangle((28 * u, 7 * u, 32 * u, 12 * u), fill=C)
    d.line((46 * u, 10 * u, 50 * u, 14 * u), fill=C, width=int(3.5 * u))
    d.ellipse((6 * u, 11 * u, 54 * u, 59 * u), outline=C, width=int(4.5 * u))
    for k in range(12):
        a = math.radians(k * 30); r1 = 18 * u if k % 3 else 15 * u
        d.line((30 * u + r1 * math.sin(a), 35 * u - r1 * math.cos(a), 30 * u + 20.5 * u * math.sin(a), 35 * u - 20.5 * u * math.cos(a)),
               fill=(CYAN if k % 3 == 0 else GRAY) + (255,), width=int(2.2 * u))
    return im

def stopwatch(f, cx, cy, s, ang, a, col=WHITE):
    if a <= 0.01: return
    place(f, stopwatch_base(s, col), cx, cy, a)
    lay, d = overlay(f); u = s / 60; c = (cx, cy - s / 2 + 35 * u)
    L = 16 * u
    d.line((c[0], c[1], c[0] + L * math.sin(ang), c[1] - L * math.cos(ang)), fill=CYAN + (int(255 * a),), width=int(3 * u))
    d.ellipse((c[0] - 2.5 * u, c[1] - 2.5 * u, c[0] + 2.5 * u, c[1] + 2.5 * u), fill=CYAN + (int(255 * a),))
    f.alpha_composite(lay)

@lru_cache(None)
def shirt(s=220, col=(30, 30, 40)):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); u = s / 10
    pts = [(3.6 * u, 1 * u), (1.5 * u, 2 * u), (0.3 * u, 4.2 * u), (2 * u, 5 * u), (2.4 * u, 4.2 * u), (2.4 * u, 9.2 * u),
           (7.6 * u, 9.2 * u), (7.6 * u, 4.2 * u), (8 * u, 5 * u), (9.7 * u, 4.2 * u), (8.5 * u, 2 * u), (6.4 * u, 1 * u)]
    d.polygon(pts, fill=col + (255,))
    d.line(pts + [pts[0]], fill=WHITE + (255,), width=int(0.25 * u), joint="curve")
    d.arc((3.6 * u, 0.2 * u, 6.4 * u, 2.4 * u), 0, 180, fill=WHITE + (255,), width=int(0.25 * u))
    return im

@lru_cache(None)
def person_img(s=200, col=GRAY):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); u = s / 10
    d.ellipse((3.3 * u, 0.4 * u, 6.7 * u, 3.8 * u), fill=col + (255,))
    d.rounded_rectangle((1.6 * u, 4.4 * u, 8.4 * u, 9.8 * u), int(2.6 * u), fill=col + (255,))
    return im

@lru_cache(None)
def boxes(s=170):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); u = s / 10
    for (x0, y0, x1, y1) in [(0.3, 5.2, 4.9, 9.7), (5.1, 5.2, 9.7, 9.7), (2.7, 0.6, 7.3, 5.0)]:
        d.rounded_rectangle((x0 * u, y0 * u, x1 * u, y1 * u), int(0.5 * u), fill=(176, 132, 84, 255), outline=(120, 86, 52, 255), width=int(0.25 * u))
        mx = (x0 + x1) / 2
        d.rectangle(((mx - 0.35) * u, y0 * u, (mx + 0.35) * u, (y0 + 1.6) * u), fill=(230, 210, 170, 255))
    return im

@lru_cache(None)
def trophy(s=320):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); u = s / 10; C = WHITE + (255,)
    d.pieslice((2.2 * u, -1.6 * u, 7.8 * u, 6.2 * u), 0, 180, fill=C)
    d.rectangle((2.2 * u, 0.6 * u, 7.8 * u, 2.3 * u), fill=C)
    for sx in (0, 1):
        x0 = 0.6 * u if sx == 0 else 7.2 * u
        d.arc((x0, 1.0 * u, x0 + 2.2 * u, 4.2 * u), 90 if sx == 0 else -90, 270 if sx == 0 else 90, fill=C, width=int(0.5 * u))
    d.rectangle((4.4 * u, 6.0 * u, 5.6 * u, 7.6 * u), fill=C)
    d.rounded_rectangle((2.8 * u, 7.6 * u, 7.2 * u, 9.4 * u), int(0.4 * u), fill=CYAN + (255,))
    # star on the cup
    cx, cy, r = 5 * u, 2.6 * u, 1.1 * u
    pts = []
    for k in range(10):
        a = math.radians(-90 + k * 36); rr = r if k % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=BLUE + (255,))
    return im

@lru_cache(None)
def lane_head(kind):
    w, h = 450, 130
    c = rounded(w, h, 40, (12, 30, 62), border=(0, 212, 255, 170) if kind == "b" else (169, 184, 204, 120), shadow=False).copy()
    o = 40; d = ImageDraw.Draw(c)
    ax, ay = o + w - 70, o + h // 2
    d.ellipse((ax - 46, ay - 46, ax + 46, ay + 46), fill=(BLUE if kind == "b" else (60, 76, 104)) + (255,))
    if kind == "b":
        d.rounded_rectangle((ax - 28, ay - 18, ax + 28, ay + 20), 15, fill=WHITE + (255,))
        d.ellipse((ax - 16, ay - 5, ax - 6, ay + 5), fill=BLUE + (255,)); d.ellipse((ax + 6, ay - 5, ax + 16, ay + 5), fill=BLUE + (255,))
        t1, t2 = "البوت", "موظف مبيعات ذكي"
    else:
        c.alpha_composite(person_img(70, WHITE), (ax - 35, ay - 35))
        t1, t2 = "الموظف", "شاطر بس مشغول"
    a = text_img(t1, AR_BLACK, 42, WHITE); b = text_img(t2, AR_REG, 28, CYAN if kind == "b" else GRAY)
    c.alpha_composite(a, (ax - 66 - a.width + 40, ay - 22 - a.height // 2))
    c.alpha_composite(b, (ax - 66 - b.width + 40, ay + 26 - b.height // 2))
    return c

@lru_cache(None)
def vs_badge():
    s = 150; im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    g = gradient(s, s, BLUE, PURPLE).convert("RGBA"); m = Image.new("L", (s, s), 0)
    ImageDraw.Draw(m).ellipse((8, 8, s - 8, s - 8), fill=255); im.paste(g, (0, 0), m)
    d.ellipse((8, 8, s - 8, s - 8), outline=CYAN + (255,), width=5)
    tx = text_img("VS", EN, 58, WHITE, rtl=False); im.alpha_composite(tx, ((s - tx.width) // 2, (s - tx.height) // 2 - 4))
    return im

@lru_cache(None)
def timer_chip(txt, good):
    return pill(txt, 40, border=(0, 212, 255, 230) if good else (255, 90, 110, 220), col=CYAN if good else WHITE, font=EN, rtl=False)

# ---------- hook / title card (frame 0) ----------
def scene_hook(f, t):
    if t > S_ASK + 0.1: return
    out = 1 - prog(t, S_ASK - 0.35, 0.3)
    place(f, pill("تحدي", 46, col=CYAN), CX, 250, out)
    place(f, text_img("تحدي الثانية", AR_BLACK, 140, WHITE), CX, 400, out)
    place(f, text_img("منو يرد أسرع؟", AR_BLACK, 104, CYAN, glow=12), CX, 555, out)
    bob = math.sin(t * 2.2) * 8
    stopwatch(f, CX, 960 + bob, 380, t * 2.6, out)
    brackets(f, CX, 960, 560, -1.0, t, out=out)
    # two contenders peeking in from the sides
    q = ease_out(prog(t, 1.4, 0.5))
    place(f, person_img(170, GRAY), CX + 330 + (1 - q) * 80, 1300, out * q)
    place(f, bot_icon(), CX - 330 - (1 - q) * 80, 1300, out * q, 0.36)
    bot_eyes(f, CX - 330 - (1 - q) * 80, 1300, 0.36, t, out * q)
    place(f, vs_badge(), CX, 1300, out * ease_back(prog(t, 1.9, 0.4)), 0.8)

# ---------- the question ----------
def scene_ask(f, t):
    if t < S_ASK - 0.3 or t > S_GO + 0.1: return
    a = ease_out(prog(t, S_ASK - 0.15, 0.4))
    # first big: question card centre, then shrinks to the top while contenders arrive
    k = ease_out(prog(t, S_EMP - 0.2, 0.5))
    y = 700 - 420 * k; sc = 1.0 - 0.3 * k
    out = 1 - prog(t, S_GO - 0.3, 0.3)
    q = pop(t, S_ASK)
    place(f, person_img(110, GRAY), CX + 330, y - 150 * (1 - k), a * out * (1 - k))
    b = cust_bubble("هذا القميص متوفر بالأسود؟", 50)
    place(f, b, CX, y + 20 * (1 - k), a * out * clamp(q * 1.5), sc * (0.85 + 0.15 * q))
    if t > SEG[4][0] - 0.1 and k < 1:
        p = pop(t, SEG[4][0] - 0.1)
        place(f, shirt(260), CX, 1050, a * out * clamp(p * 1.5) * (1 - k), 0.8 + 0.2 * p)
        dots = [(30, 30, 40), (240, 240, 245), (0, 102, 255)]
        lay, d = overlay(f)
        for j, c in enumerate(dots):
            x = CX - 70 + j * 70
            d.ellipse((x - 22, 1250 - 22, x + 22, 1250 + 22), fill=c + (int(255 * a * out * (1 - k) * clamp(p)),),
                      outline=(CYAN if j == 0 else GRAY) + (int(255 * a * out * (1 - k) * clamp(p)),), width=5)
        f.alpha_composite(lay)

# ---------- contenders intro ----------
RX, LX = CX + 260, CX - 260
def scene_intro(f, t):
    if t < S_EMP - 0.3 or t > S_RACE + 0.1: return
    out = 1 - prog(t, S_RACE - 0.3, 0.3)
    # human side (right)
    pe = ease_back(prog(t, S_EMP, 0.45))
    if pe > 0.01:
        sh = math.sin(t * 9) * 6 if SEG[7][0] < t < SEG[8][0] else 0
        place(f, person_img(260, GRAY), RX + sh, 760, out * clamp(pe * 1.5), 0.8 + 0.2 * pe)
        place(f, pill("الموظف", 46), RX, 960, out * clamp(pe * 1.5))
        if t > SEG[7][0] - 0.1:
            p = pop(t, SEG[7][0] - 0.1)
            place(f, boxes(150), RX + 150, 860, out * clamp(p * 1.5) * (1 - prog(t, S_GO - 0.3, 0.3)))
            # typing bubble that writes and deletes
            ph = (t - SEG[7][0]) % 1.6
            txt = "متوفر بـ" if ph < 0.8 else "متو"
            place(f, cust_bubble(txt, 36), RX - 40, 1100, out * clamp(p * 1.5) * (1 - prog(t, S_GO - 0.3, 0.3)))
    # bot side (left)
    pb = ease_back(prog(t, S_BOTC, 0.45))
    if pb > 0.01:
        place(f, bot_icon(), LX, 760, out * clamp(pb * 1.5), 0.48 * (0.8 + 0.2 * pb))
        bot_eyes(f, LX, 760, 0.48 * (0.8 + 0.2 * pb), t, out * clamp(pb * 1.5))
        brackets(f, LX, 760, 340, S_BOTC + 0.1, t, out=out)
        place(f, pill("موظف المبيعات الذكي", 38, col=CYAN), LX, 960, out * clamp(pb * 1.5))
        place(f, text_img("NEXO", EN, 40, WHITE, rtl=False), LX, 1030, out * clamp(pb * 1.5))
    if pe > 0.01:
        place(f, vs_badge(), CX, 760, out * ease_back(prog(t, S_EMP + 0.3, 0.4)), 0.8)
    # countdown 3-2-1 big in the middle
    if t > S_GO - 0.1:
        marks = [(S_GO, "3"), (S_GO + 0.6, "2"), (S_GO + 1.2, "1")]
        for k, (st, n) in enumerate(marks):
            en = marks[k + 1][0] if k + 1 < len(marks) else S_RACE - 0.15
            if st - 0.05 <= t < en:
                p = ease_back(prog(t, st - 0.05, 0.3)); fo = 1 - prog(t, en - 0.12, 0.12)
                g = Image.new("RGBA", (360, 360), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
                gd.ellipse((10, 10, 350, 350), fill=DNAVY + (235,), outline=CYAN + (255,), width=10)
                tx = text_img(n, EN, 210, WHITE, rtl=False); g.alpha_composite(tx, ((360 - tx.width) // 2, (360 - tx.height) // 2 - 12))
                place(f, g, CX, 1250, fo * clamp(p * 1.5), 0.85 * (0.6 + 0.4 * p))

# ---------- the race: split-screen lanes ----------
def lanes(f, t, a, night=0.0):
    lay, d = overlay(f)
    d.line((CX, 380, CX, 1390), fill=(0, 212, 255, int(110 * a)), width=4)
    f.alpha_composite(lay)
    place(f, lane_head("e"), RX, 330, a * (1 - 0.5 * night))
    place(f, lane_head("b"), LX, 330, a)

def scene_race(f, t):
    if t < S_RACE - 0.3 or t > S_R2 + 0.1: return
    a = ease_out(prog(t, S_RACE - 0.25, 0.35)) * (1 - prog(t, S_R2 - 0.3, 0.3))
    lanes(f, t, a)
    # question in both lanes
    place(f, fit(cust_bubble("متوفر بالأسود؟", 36), 400), RX, 470, a)
    place(f, fit(cust_bubble("متوفر بالأسود؟", 36), 400), LX, 470, a)
    # bot lane
    rt = SEG[12][0] - 0.1
    if t > rt:
        p = pop(t, rt); place(f, bot_bubble("إي متوفر ✓", 38), LX, 590, a * clamp(p * 1.5), 0.85 + 0.15 * p)
    elif t > S_RACE:
        typing(f, LX - 120, 590, t, a)
    if t > SEG[13][0] - 0.05:
        p = pop(t, SEG[13][0] - 0.05)
        place(f, product_card(2, 4, False), LX, 830, a * clamp(p * 1.5), 0.76 * (0.85 + 0.15 * p))
    if t > SEG[14][0] - 0.05:
        p = pop(t, SEG[14][0] - 0.05)
        place(f, fit(bot_bubble("أثبتلك الطلب؟", 38), 420), LX, 1060, a * clamp(p * 1.5), 0.85 + 0.15 * p)
    # human lane: keeps typing, deleting
    typing(f, RX + 100, 590, t, a)
    place(f, boxes(130), RX, 820, a * 0.9)
    lay, d = overlay(f)
    for k in range(3):
        y = 960 + k * 46; ww = 300 - k * 70
        w2 = ww * (0.4 + 0.6 * abs(math.sin(t * 1.3 + k)))
        d.rounded_rectangle((RX + 170 - w2, y, RX + 170, y + 22), 11, fill=(169, 184, 204, int(90 * a)))
    f.alpha_composite(lay)
    # stopwatches (illustrative)
    el = max(0.0, t - S_RACE)
    stopwatch(f, LX, 1260, 150, min(el, 1.0) * 0.6, a)
    stopwatch(f, RX, 1260, 150, el * 1.4, a)
    bsec = 1 if t > rt else 0
    place(f, timer_chip(f"00:0{bsec}", True), LX, 1380, a)
    hs = int(el * 3.2)
    place(f, timer_chip(f"00:{hs:02d}", False), RX, 1380, a)
    if t > S_STILL - 0.1:
        p = pop(t, S_STILL - 0.1)
        place(f, pill("بعده يكتب…", 40, border=(255, 90, 110, 220)), RX, 1110, a * clamp(p * 1.5), 0.8 + 0.2 * p)
    if t > S_RACE + 0.8:
        place(f, text_img("مثال توضيحي", AR_REG, 26, (120, 135, 160)), CX, 1450, a * 0.9)

def scene_round2(f, t):
    if t < S_R2 - 0.3 or t > S_SITE + 0.1: return
    a = ease_out(prog(t, S_R2 - 0.25, 0.35)) * (1 - prog(t, S_SITE - 0.3, 0.3))
    night_tint(f, a); stars(f, t, a)
    title = ease_out(prog(t, S_R2, 0.3)) * (1 - prog(t, SEG[18][1] - 0.2, 0.3))
    if title > 0.01:
        place(f, text_img("الجولة 2", AR_BLACK, 150, WHITE), CX, 640, a * title)
        place(f, moon(150), CX, 860, a * title)
        place(f, pill("3:00 الفجر", 50, col=CYAN), CX, 1060, a * ease_out(prog(t, SEG[18][0], 0.3)) * title)
    if t < SEG[19][0] - 0.3: return
    b = ease_out(prog(t, SEG[19][0] - 0.3, 0.35)) * a
    lanes(f, t, b, night=1.0)
    # human: asleep
    place(f, person_img(220, (110, 122, 140)), RX, 760, b * 0.8)
    zzz(f, RX + 60, 600, t, b)
    place(f, fit(cust_bubble("أريد أطلب", 36), 400), RX, 1000, b * 0.6)
    place(f, text_img("ما انرد عليها", AR, 34, RED), RX, 1080, b)
    # bot: replies and confirms
    place(f, fit(cust_bubble("أريد أطلب", 36), 400), LX, 520, b)
    for k, (txt, st) in enumerate([("هلا بيك! أي قياس؟", T("والبوت") - 0.1), ("تم تثبيت طلبك ✓", T("ويثبّت") + 0.1)]):
        if t > st:
            p = pop(t, st)
            place(f, fit(bot_bubble(txt, 36), 420), LX, 650 + k * 130, b * clamp(p * 1.5), 0.85 + 0.15 * p)
    if t > T("ويثبّت") + 0.3:
        p = pop(t, T("ويثبّت") + 0.3)
        place(f, trophy(180), LX, 1060, b * clamp(p * 1.5), 0.8 + 0.2 * p)

def T(word, after=0.0):
    for s, e, rows in LINE_T:
        for row in rows:
            for w, a, t in row:
                if w == word and t >= after: return t
    raise KeyError(word)

# ---------- website ----------
def scene_site(f, t):
    if t < S_SITE - 0.3 or t > S_WIN + 0.1: return
    a = ease_out(prog(t, S_SITE - 0.1, 0.4)) * (1 - prog(t, S_WIN - 0.3, 0.3))
    q = ease_back(prog(t, S_SITE, 0.5))
    place(f, text_img("وموقع احترافي", AR_BLACK, 90, WHITE), CX, 300, a)
    place(f, site_card(1), CX, 860, clamp(q * 1.4) * a, 0.66 + 0.1 * q)
    brackets(f, CX, 860, 660, S_SITE + 0.1, t, out=a)
    for k, (txt, sd, y) in enumerate([("كل المنتجات", 1, 560), ("الصور والقياسات", -1, 860), ("يلگاك من گوگل", 1, 1160)]):
        p = pop(t, T("يشوف") - 0.3 + k * 0.45)
        im = pill(txt, 32, col=CYAN if k % 2 else WHITE)
        x = CX + sd * (225 + im.width / 2 - 30)
        if p > 0.01: place(f, im, x, y, a * clamp(p * 1.5), 0.8 + 0.2 * p)

# ---------- winner = your customer ----------
def scene_win(f, t):
    if t < S_WIN - 0.3 or t > S_SEND + 0.1: return
    a = ease_out(prog(t, S_WIN - 0.15, 0.35)) * (1 - prog(t, S_SEND - 0.3, 0.3))
    q = ease_back(prog(t, S_WIN, 0.5))
    place(f, text_img("الفائز؟", AR_BLACK, 130, WHITE), CX, 330, a)
    place(f, trophy(420), CX, 820, a * clamp(q * 1.5), 0.8 + 0.2 * q)
    lay, d = overlay(f)
    for k in range(14):     # confetti
        ph = ((t - S_WIN) * 0.7 + k / 14) % 1
        x = CX + math.sin(k * 2.3) * 420; y = 520 + ph * 700
        c = [CYAN, BLUE, PURPLE, WHITE][k % 4]
        d.rounded_rectangle((x - 9, y - 4, x + 9, y + 4), 3, fill=c + (int(220 * a * math.sin(ph * math.pi)),))
    f.alpha_composite(lay)
    if t > SEG[22][0] - 0.1:
        p = pop(t, SEG[22][0] - 0.1)
        place(f, pill("زبونك", 64, col=CYAN), CX, 1180, a * clamp(p * 1.5), 0.8 + 0.2 * p)
        place(f, text_img("ما ينتظر ولا ثانية", AR, 46, WHITE), CX, 1300, a * ease_out(prog(t, T("ينتظر.") - 0.1, 0.3)))

# ---------- send + outro ----------
def scene_send(f, t):
    if t < S_SEND - 0.1 or t > T_OUT + 0.4: return
    out = 1 - prog(t, T_OUT - 0.2, 0.3)
    p = ease_back(prog(t, S_SEND, 0.45))
    k = t - S_SEND
    x = CX - 140 + k * 100; y = 820 - math.sin(k * 2.0) * 60
    s = 150 * (0.6 + 0.4 * p)
    lay, d = overlay(f); al = int(255 * clamp(p * 1.5) * out)
    pts = [(x + s, y - s * 0.3), (x - s, y - s * 0.05), (x - s * 0.35, y + s * 0.15), (x - s * 0.2, y + s * 0.7)]
    d.polygon([pts[0], pts[1], pts[2]], fill=WHITE + (al,)); d.polygon([pts[0], pts[2], pts[3]], fill=CYAN + (al,))
    for j in range(4):
        tx = x - s - 40 - j * 50; ty = y + 20 + j * 18
        d.ellipse((tx - 8, ty - 8, tx + 8, ty + 8), fill=CYAN + (int(al * (1 - j / 4)),))
    f.alpha_composite(lay)
    stopwatch(f, CX, 470, 190, t * 2, clamp(p * 1.5) * out)
    place(f, pill("دزّه لصاحب محل تعرفه", 50), CX, 1180, ease_out(prog(t, T("لصاحب"), 0.3)) * out)

def scene_outro(f, t):
    if t < T_OUT - 0.1: return
    p = ease_out(prog(t, T_OUT, 0.45))
    logo = text_img("NEXO", EN, 260, WHITE, rtl=False)
    if p < 1:
        logo = logo.copy(); m = Image.new("L", logo.size, 0)
        ImageDraw.Draw(m).rectangle((int(logo.width * (1 - p)), 0, logo.width, logo.height), fill=255)
        logo.putalpha(Image.composite(logo.getchannel("A"), Image.new("L", logo.size, 0), m))
    place(f, logo, CX, 640, clamp(p * 2))
    place(f, text_img("نيكسو", AR, 56, WHITE), CX + 260, 780, ease_out(prog(t, T_OUT + 0.25, 0.3)))
    q = ease_out(prog(t, T_OUT + 0.4, 0.35))
    if q > 0.01:
        lay, d = overlay(f); hw = 160 * q
        d.line((CX - hw, 870, CX + hw, 870), fill=CYAN + (int(255 * q),), width=5); f.alpha_composite(lay)
    ws = [("ترد", False, T_OUT + 0.6), ("على", False, T_OUT + 0.8), ("زبونك", True, T_OUT + 1.0), ("بثانية،", True, T_OUT + 1.2),
          ("ليل", False, T_OUT + 1.4), ("ونهار", False, T_OUT + 1.6)]
    imgs = [word_img(w, a) for w, a, _ in ws]; gap = -40
    total = sum(i.width for i in imgs) + gap * (len(imgs) - 1)
    sc = min(1.0, 960 / total); x = W / 2 + total * sc / 2
    for (w, a, st), im in zip(ws, imgs):
        r = ease_out(prog(t, st, 0.24))
        if r > 0.01: place(f, blurred(w, a, int(round((1 - r) * 8))), x - im.width * sc / 2, 1040 + (1 - r) * 24, r, sc)
        x -= (im.width + gap) * sc
    c = ease_back(prog(t, T_OUT + 1.7, 0.4))
    if c > 0.01:
        btn = rounded(640, 140, 70, BLUE, grad=(BLUE, (0, 160, 255))).copy()
        bt = text_img("راسلنا هسه", AR, 70, WHITE)
        btn.alpha_composite(bt, ((btn.width - bt.width) // 2, (btn.height - bt.height) // 2))
        pulse = 1 + 0.035 * math.sin(t * 6) * prog(t, T_OUT + 2.2, 0.3)
        place(f, btn, CX, 1300, clamp(c * 1.4), (0.8 + 0.2 * c) * pulse)
    dd = ease_out(prog(t, T_OUT + 2.0, 0.35))
    place(f, text_img("WhatsApp  07751027553", EN_SB, 50, WHITE, rtl=False), CX, 1490, dd)
    place(f, text_img("nexodeveloper.net", EN_SB, 46, CYAN, rtl=False), CX, 1570, dd)
    place(f, text_img("Connect to the Future.", EN_SB, 40, GRAY, rtl=False), CX, 1680, ease_out(prog(t, T_OUT + 2.3, 0.4)))

def frame(i):
    t = i / FPS
    f = background(t)
    scene_hook(f, t); scene_ask(f, t); scene_intro(f, t); scene_race(f, t); scene_round2(f, t)
    scene_site(f, t); scene_win(f, t); scene_send(f, t); scene_outro(f, t)
    if t < T_OUT: captions(f, t)
    return f.convert("RGB")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        for ts in sys.argv[1:]: frame(int(round(float(ts) * FPS))).save(f"p_{ts}.png")
        sys.exit()
    out = os.environ.get("OUT", "v8.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out],
                         stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait()
