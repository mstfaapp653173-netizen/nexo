"""Reel 7 — concept 6: يوم بحياة صاحب مطعم (a day on the clock: 9 AM messages pile up, 1 PM rush, 10 PM tired,
then the AI sales employee takes over the chat through the night, website menu, send prompt).
Usage: python3 ad7_restaurant_day.py [t1 t2 ...]  (preview frames) | no args -> v7.mp4 (OUT env)"""
import sys, os, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from functools import lru_cache
from PIL import Image, ImageDraw
from style_ad import (background, brackets, word_img, blurred, site_card, bot_icon, bot_eyes,
                      gradient, text_img, rounded, place, ease_out, ease_back, prog, clamp,
                      NAVY, DNAVY, BLUE, CYAN, PURPLE, WHITE, GRAY, AR, EN, EN_SB, W, H, FPS)
from render import AR_BLACK, AR_REG
from ad4_step_chat import pill, cust_bubble, bot_bubble, dot_img, overlay, pop
from ad3_night_story import moon, steam, zzz, night_tint, stars, clock_face

DUR = 44.0
N = int(DUR * FPS)
CX = W // 2
TY = 1540

# phrase timings from silencedetect on the voice (starts at 0.0, ends 37.92)
SEG = [(0.0, 0.64), (0.95, 2.66), (2.87, 3.70), (4.05, 5.26), (5.47, 8.05), (8.35, 8.98), (9.22, 10.02),
       (10.37, 11.40), (11.73, 12.75), (12.99, 14.14), (14.46, 15.58), (15.85, 17.09), (17.39, 18.83),
       (19.22, 22.12), (22.51, 25.34), (25.68, 27.28), (27.54, 29.46), (29.72, 30.92), (31.35, 34.29),
       (34.65, 37.92)]
TEXT = [["هلا بيك،"], ["تعال نعيش يوم", "ويا أبو علي،"], ["صاحب مطعم."], ["الساعة تسعة الصبح،"],
        ["يفتح المطعم", "وموبايله مليان رسائل:"], ["شنو المنيو؟"], ["عدكم توصيل؟"], ["الساعة وحدة الظهر،"],
        ["الزحمة بالمطعم،"], ["وما عنده وكت يرد."], ["الساعة عشرة بالليل،"], ["تعبان ويريد ينام،"],
        ["والطلبات بعدها توصل."], ["وكل رسالة ما ينرد عليها،", "زبون يروح لغيره."],
        ["هنا يجي موظف المبيعات الذكي", "من نيكسو:"], ["يرد على كل زبون بثانية،"], ["يراويه المنيو،", "ويثبّت الطلب،"],
        ["حتى وأبو علي نايم."], ["وموقع يخلّي الزبون", "يشوف أكلاتك قبل لا يجي."],
        ["دزّ هذا الفيديو", "لصاحب مطعم تعرفه، وراسلنا هسه."]]
ACCENT = {"يوم", "مطعم.", "تسعة", "الصبح،", "رسائل:", "المنيو؟", "توصيل؟", "وحدة", "الظهر،", "الزحمة", "يرد.",
          "عشرة", "بالليل،", "ينام،", "توصل.", "زبون", "لغيره.", "موظف", "المبيعات", "الذكي", "نيكسو:", "بثانية،",
          "المنيو،", "الطلب،", "نايم.", "وموقع", "أكلاتك", "دزّ", "مطعم", "هسه."}
VO_END = 37.95
T_OUT = 38.0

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

def T(word, after=0.0):
    for s, e, rows in LINE_T:
        for row in rows:
            for w, a, t in row:
                if w == word and t >= after: return t
    raise KeyError(word)

S_AM, S_NOON, S_NIGHT, S_LOST = SEG[3][0], SEG[7][0], SEG[10][0], SEG[13][0]
S_BOT, S_SITE, S_SEND = SEG[14][0], SEG[18][0], SEG[19][0]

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

# ---------- icons ----------
@lru_cache(None)
def cloche(s=300, col=WHITE):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); u = s / 56; C = col + (255,)
    d.pieslice((8 * u, 14 * u, 48 * u, 54 * u), 180, 360, fill=C)
    d.ellipse((24 * u, 6 * u, 32 * u, 14 * u), fill=C)
    d.rounded_rectangle((2 * u, 34 * u, 54 * u, 40 * u), 3 * u, fill=C)
    d.arc((14 * u, 20 * u, 42 * u, 48 * u), 200, 250, fill=CYAN + (255,), width=int(2.5 * u))
    return im

@lru_cache(None)
def sun(s=200):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = s / 2
    d.ellipse((c - s * 0.24, c - s * 0.24, c + s * 0.24, c + s * 0.24), fill=CYAN + (255,))
    for k in range(8):
        a = math.radians(k * 45)
        d.line((c + s * 0.33 * math.cos(a), c + s * 0.33 * math.sin(a), c + s * 0.46 * math.cos(a), c + s * 0.46 * math.sin(a)),
               fill=CYAN + (255,), width=int(s * 0.06))
    return im

@lru_cache(None)
def phone_frame(w=560, h=800):
    p = rounded(w, h, 64, DNAVY, border=(169, 184, 204, 150)).copy(); d = ImageDraw.Draw(p); o = 40
    d.rounded_rectangle((o + w / 2 - 60, o + 22, o + w / 2 + 60, o + 40), 9, fill=(40, 56, 86, 255))
    return p

@lru_cache(None)
def badge(n):
    s = 110; im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((6, 6, s - 6, s - 6), fill=(255, 70, 90, 255), outline=NAVY + (255,), width=6)
    tx = text_img(str(n), EN, 46 if n < 10 else 40, WHITE, rtl=False)
    im.alpha_composite(tx, ((s - tx.width) // 2, (s - tx.height) // 2 - 3))
    return im

@lru_cache(None)
def notif(txt, dim=False):
    w = 470
    c = rounded(w, 104, 30, (20, 32, 56) if dim else (26, 40, 70), border=(169, 184, 204, 70 if dim else 120), shadow=False).copy()
    d = ImageDraw.Draw(c); o = 40
    d.ellipse((o + w - 80, o + 24, o + w - 24, o + 80), fill=(GRAY if dim else BLUE) + (255,))
    tx = text_img(txt, AR, 36, GRAY if dim else WHITE)
    c.alpha_composite(tx, (o + w - 100 - tx.width + 40, o + 52 - tx.height // 2))
    return c

@lru_cache(None)
def ticket(k):
    w, h = 220, 270
    c = rounded(w, h, 18, (230, 238, 250), shadow=True).copy(); d = ImageDraw.Draw(c); o = 40
    tx = text_img("طلب", AR, 40, NAVY); c.alpha_composite(tx, (o + (w - tx.width) // 2 + 0, o + 10 - 30))
    num = text_img(f"#{k + 1}", EN, 40, BLUE, rtl=False); c.alpha_composite(num, (o + (w - num.width) // 2, o + 70 - 30))
    for j in range(3):
        d.rounded_rectangle((o + 30, o + 150 + j * 36, o + w - 30 - j * 30, o + 168 + j * 36), 9, fill=(150, 165, 190, 255))
    return c

@lru_cache(None)
def pot():
    w, h = 340, 220
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 50, w - 40, h - 10), 40, fill=WHITE + (255,))
    d.rounded_rectangle((20, 40, w - 20, 70), 15, fill=CYAN + (255,))
    d.rounded_rectangle((0, 90, 50, 120), 12, fill=WHITE + (255,)); d.rounded_rectangle((w - 50, 90, w, 120), 12, fill=WHITE + (255,))
    return im

def person(d, x, y, a, col=GRAY, s=1.0):
    A = int(255 * a)
    d.ellipse((x - 22 * s, y - 92 * s, x + 22 * s, y - 48 * s), fill=col + (A,))
    d.rounded_rectangle((x - 34 * s, y - 40 * s, x + 34 * s, y + 40 * s), int(30 * s), fill=col + (A,))

@lru_cache(None)
def menu_card():
    w, h = 520, 330
    c = rounded(w, h, 30, (12, 30, 62), border=(0, 212, 255, 160), shadow=False).copy(); d = ImageDraw.Draw(c); o = 40
    hd = text_img("المنيو", AR_BLACK, 44, WHITE); c.alpha_composite(hd, (o + w - 30 - hd.width + 40, o + 40 - hd.height // 2))
    items = ["برگر", "شاورما", "پيتزا"]
    for k, it in enumerate(items):
        y = o + 100 + k * 74
        g = gradient(64, 56, *[(BLUE, CYAN), (BLUE, PURPLE), (CYAN, PURPLE)][k]).convert("RGBA")
        m = Image.new("L", (64, 56), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 64, 56), 14, fill=255)
        c.paste(g, (o + w - 30 - 64, y), m)
        tx = text_img(it, AR, 38, WHITE); c.alpha_composite(tx, (o + w - 30 - 64 - 20 - tx.width + 40, y + 28 - tx.height // 2))
        d.rounded_rectangle((o + 30, y + 20, o + 180, y + 38), 9, fill=(169, 184, 204, 80))
    return c

# ---------- day header: clock + time label (illustrative) ----------
TIMES = [(S_AM, 9.0, "9:00 الصبح"), (S_NOON, 13.0, "1:00 الظهر"), (S_NIGHT, 22.0, "10:00 بالليل"),
         (SEG[17][0], 26.0, "2:00 الفجر")]
def day_header(f, t):
    if t < S_AM - 0.3 or t > S_SITE + 0.1: return
    a = ease_out(prog(t, S_AM - 0.3, 0.35)) * (1 - prog(t, S_SITE - 0.3, 0.3))
    if S_BOT - 0.3 < t < SEG[17][0] - 0.3:    # hide during the bot intro + chat (chat panel needs the room)
        a *= max(prog(S_BOT - t, 0, 0.3), prog(t, SEG[17][0] - 0.1, 0.3))
    if a <= 0.01: return
    hrs = TIMES[0][1]; label = TIMES[0][2]; st = TIMES[0][0]
    for k, (s, h, lb) in enumerate(TIMES):
        if t >= s - 0.2:
            prev = TIMES[k - 1][1] if k else h
            hrs = prev + (h - prev) * ease_out(prog(t, s - 0.2, 0.8)); label = lb; st = s
    clock_face(f, CX + 300, 330, 92, hrs, a)
    q = pop(t, st - 0.15, 0.4)
    place(f, text_img(label, AR_BLACK, 70, WHITE), CX - 80, 330, a * clamp(q * 1.4), 0.85 + 0.15 * q)
    night = hrs >= 20
    if night: place(f, moon(70), CX + 410, 230, a)
    else: place(f, sun(90), CX + 410, 230, a)

# ---------- hook / title card (frame 0) ----------
def scene_hook(f, t):
    if t > S_AM + 0.1: return
    out = 1 - prog(t, S_AM - 0.35, 0.3)
    place(f, text_img("يوم بحياة", AR_BLACK, 130, WHITE), CX, 300, out)
    place(f, text_img("صاحب مطعم", AR_BLACK, 118, CYAN, glow=12), CX, 450, out)
    bob = math.sin(t * 2.2) * 8
    place(f, cloche(340), CX, 880 + bob, out)
    brackets(f, CX, 880, 520, -1.0, t, out=out)
    steam(f, CX, 720 + bob, t, out * 0.8)
    # sun -> moon travelling on an arc under the icon = "a whole day"
    lay, d = overlay(f)
    d.arc((CX - 380, 1080, CX + 380, 1500), 180, 360, fill=CYAN + (int(120 * out),), width=5)
    f.alpha_composite(lay)
    ph = clamp(t / 3.6)
    ang = math.pi * (1 - ph)
    x = CX + 380 * math.cos(ang); y = 1290 - 210 * math.sin(ang)
    if ph < 0.5: place(f, sun(110), W - x, y, out)
    else: place(f, moon(80), W - x, y, out)

# ---------- 9 AM: phone filling with messages ----------
AM_MSGS = [("السلام عليكم", SEG[4][0] + 0.6), ("أريد أطلب", SEG[4][0] + 1.4), ("شنو المنيو؟", SEG[5][0]),
           ("عدكم توصيل؟", SEG[6][0])]
def scene_am(f, t):
    if t < S_AM - 0.3 or t > S_NOON + 0.1: return
    a = ease_out(prog(t, S_AM - 0.1, 0.4)) * (1 - prog(t, S_NOON - 0.3, 0.3))
    q = ease_back(prog(t, S_AM, 0.5))
    shake = math.sin(t * 40) * 6 * max(0, 1 - ((t - SEG[6][0]) % 10) * 3) if t > SEG[5][0] else 0
    place(f, phone_frame(), CX + shake, 900, a * clamp(q * 1.4), 0.85 + 0.15 * q)
    n = 0
    for k, (txt, st) in enumerate(AM_MSGS):
        if t < st - 0.1: continue
        n += 1; p = pop(t, st - 0.1)
        place(f, notif(txt), CX + shake, 640 + k * 130 + (1 - p) * 30, a * clamp(p * 1.5), 0.9 + 0.1 * p)
    if n:
        place(f, badge(n * 3), CX + 250 + shake, 520, a, 0.9 + 0.1 * pop(t, AM_MSGS[n - 1][1] - 0.1))
    if t > AM_MSGS[1][1]:
        place(f, pill("رسائل كثيرة… والمطعم بعده يفتح", 38, border=(169, 184, 204, 140), col=GRAY), CX, 1360,
              a * ease_out(prog(t, AM_MSGS[1][1], 0.3)))

# ---------- 1 PM: rush ----------
def scene_noon(f, t):
    if t < S_NOON - 0.3 or t > S_NIGHT + 0.1: return
    a = ease_out(prog(t, S_NOON - 0.1, 0.4)) * (1 - prog(t, S_NIGHT - 0.3, 0.3))
    place(f, pot(), CX + 220, 1130, a)
    steam(f, CX + 220, 1040, t, a)
    place(f, pot(), CX - 220, 1150, a, 0.85)
    steam(f, CX - 220, 1070, t + 1, a)
    # order tickets dropping onto a rail
    lay, d = overlay(f)
    d.line((90, 560, W - 90, 560), fill=GRAY + (int(200 * a),), width=8)
    f.alpha_composite(lay)
    for k in range(4):
        st = S_NOON + 0.3 + k * 0.55
        p = pop(t, st, 0.4)
        if p <= 0.01: continue
        x = W - 210 - k * 220
        sw = math.sin(t * 3 + k) * 3
        place(f, ticket(k).rotate(sw, resample=Image.BICUBIC, expand=True), x, 700 - (1 - clamp(p)) * 160, a * clamp(p * 1.5), 0.92)
    # phone buzzing in the corner, unread badge climbing (illustrative)
    if t > SEG[8][0]:
        q = pop(t, SEG[8][0])
        buzz = math.sin(t * 45) * 7
        ph = phone_frame(200, 300)
        place(f, ph, CX + buzz, 1000, a * clamp(q * 1.5), 0.9)
        nn = 12 + int(clamp((t - SEG[8][0]) / 2.5) * 15)
        place(f, badge(nn), CX + 90 + buzz, 860, a * clamp(q * 1.5), 0.8)
    if t > SEG[9][0] - 0.1:
        q = pop(t, SEG[9][0] - 0.1)
        place(f, pill("ما عنده وكت يرد", 46, border=(255, 70, 90, 220)), CX, 1360, a * clamp(q * 1.5), 0.8 + 0.2 * q)

# ---------- 10 PM: tired, messages go unanswered, customers leave ----------
def scene_night(f, t):
    if t < S_NIGHT - 0.3 or t > S_BOT + 0.1: return
    a = ease_out(prog(t, S_NIGHT - 0.1, 0.4)) * (1 - prog(t, S_BOT - 0.3, 0.3))
    night_tint(f, a); stars(f, t, a)
    if t < S_LOST - 0.1:
        b = 1 - prog(t, S_LOST - 0.4, 0.3)
        # dimmed shop sign + tired owner (zzz)
        sign = pill("مغلق", 64, border=(169, 184, 204, 160), col=GRAY)
        place(f, sign, CX + 200, 700, a * b)
        lay, d = overlay(f); person(d, CX - 200, 840, a * b, GRAY, 2.0); f.alpha_composite(lay)
        if t > SEG[11][0]: zzz(f, CX - 150, 600, t, a * b)
        # late orders still arriving
        st = SEG[12][0]
        for k, txt in enumerate(["طلب جديد", "متوفر هسه؟", "أريد توصيل"]):
            p = pop(t, st + k * 0.45)
            if p > 0.01: place(f, notif(txt), CX, 1000 + k * 125 + (1 - p) * 30, a * b * clamp(p * 1.5), 0.92)
    else:
        b = ease_out(prog(t, S_LOST - 0.1, 0.4))
        for k, txt in enumerate(["طلب جديد", "متوفر هسه؟", "أريد توصيل"]):
            place(f, notif(txt, dim=True), CX + 120, 640 + k * 125, a * b * 0.85, 0.85)
            place(f, text_img("ما انرد عليها", AR, 34, (255, 110, 125)), CX - 270, 640 + k * 125, a * b)
        st = T("زبون") - 0.2
        lay, d = overlay(f)
        for k in range(3):
            pr = clamp((t - st - k * 0.3) / 2.2)
            if pr <= 0: continue
            x = CX + 260 - k * 160 - pr * 520
            person(d, x, 1210, a * (1 - pr * 0.8), GRAY, 1.1)
        f.alpha_composite(lay)
        if t > st:
            q = pop(t, st)
            place(f, pill("الزبون يروح لغيرك", 44, border=(255, 70, 90, 220)), CX, 1360, a * clamp(q * 1.5), 0.8 + 0.2 * q)

# ---------- bot arrives + takes over the chat ----------
CHAT = [("c", "شنو المنيو؟", SEG[15][0] + 0.1), ("b", "هلا بيك! هذا المنيو", SEG[15][0] + 0.9), ("m", None, SEG[16][0]),
        ("c", "2 برگر ويا توصيل", SEG[16][0] + 1.0), ("b", "تم تثبيت طلبك ✓", T("الطلب،") - 0.05)]
def scene_bot(f, t):
    if t < S_BOT - 0.3 or t > S_SITE + 0.1: return
    a = ease_out(prog(t, S_BOT - 0.1, 0.4)) * (1 - prog(t, S_SITE - 0.3, 0.3))
    t_chat = SEG[15][0] - 0.2
    # intro: bot icon in brackets
    if t < t_chat + 0.3:
        b = 1 - prog(t, t_chat - 0.1, 0.35)
        q = ease_back(prog(t, S_BOT, 0.5))
        place(f, bot_icon(), CX, 800, a * b * clamp(q * 1.4), 0.75 + 0.15 * q)
        bot_eyes(f, CX, 800, 0.75 + 0.15 * q, t, a * b * clamp(q * 1.4))
        brackets(f, CX, 800, 600, S_BOT + 0.1, t, out=a * b)
        place(f, pill("موظف المبيعات الذكي من NEXO", 44, col=CYAN), CX, 1220, a * b * ease_out(prog(t, S_BOT + 0.6, 0.3)))
        place(f, text_img("هنا يجي الحل", AR_BLACK, 84, WHITE), CX, 340, a * b)
    if t < t_chat - 0.1: return
    c = ease_out(prog(t, t_chat - 0.1, 0.4))
    # chat panel header
    hdr = rounded(940, 120, 40, (12, 30, 62), border=(0, 212, 255, 150), shadow=False).copy()
    hd = ImageDraw.Draw(hdr); o = 40
    hd.ellipse((o + 940 - 100, o + 20, o + 940 - 20, o + 100), fill=BLUE + (255,))
    nm = text_img("مطعم أبو علي", AR, 40, WHITE); hdr.alpha_composite(nm, (o + 940 - 120 - nm.width + 40, o + 40 - nm.height // 2))
    on = text_img("يرد بثانية", AR_REG, 28, CYAN); hdr.alpha_composite(on, (o + 940 - 120 - on.width + 40, o + 86 - on.height // 2))
    place(f, hdr, CX, 300 if t < SEG[17][0] - 0.55 else 300 - 400 * prog(t, SEG[17][0] - 0.55, 0.3), a * c)
    # messages stack, scroll up as they come
    ys = {"c": 0, "b": 0, "m": 0}
    rows = []; y = 0
    for kind, txt, st in CHAT:
        if t < st - 0.1: continue
        h = 330 if kind == "m" else 110
        rows.append((kind, txt, st, y + h / 2)); y += h + 24
    top = 440; bottom = 1300
    shift = max(0, top + y - bottom)
    late = prog(t, SEG[17][0] - 0.3, 0.4)
    for kind, txt, st, yy in rows:
        p = pop(t, st - 0.1)
        al = a * c * clamp(p * 1.5) * (1 - 0.8 * late)
        yc = top + yy - shift + (1 - p) * 30
        if kind == "c":
            im = cust_bubble(txt, 42); place(f, im, W - 70 - (im.width - 80) / 2 - 40 + 40, yc, al)
        elif kind == "b":
            im = bot_bubble(txt, 42); place(f, im, 70 + (im.width - 80) / 2, yc, al)
        else:
            im = menu_card(); place(f, im, 70 + (im.width - 80) / 2, yc, al)
    # owner asleep, bot still working
    if t > SEG[17][0] - 0.2:
        q = pop(t, SEG[17][0] - 0.2)
        place(f, moon(150), CX + 220, 720, a * clamp(q * 1.5))
        zzz(f, CX + 300, 650, t, a * clamp(q))
        place(f, pill("أبو علي نايم… والبوت شغّال", 44, col=CYAN), CX, 1360, a * clamp(q * 1.5), 0.8 + 0.2 * q)

# ---------- website ----------
def scene_site(f, t):
    if t < S_SITE - 0.3 or t > S_SEND + 0.1: return
    a = ease_out(prog(t, S_SITE - 0.1, 0.4)) * (1 - prog(t, S_SEND - 0.3, 0.3))
    q = ease_back(prog(t, S_SITE, 0.5))
    place(f, text_img("وموقع لمطعمك", AR_BLACK, 84, WHITE), CX, 330, a)
    place(f, site_card(0), CX, 860, clamp(q * 1.4) * a, 0.66 + 0.1 * q)
    brackets(f, CX, 860, 660, S_SITE + 0.1, t, out=a)
    for k, (txt, sd, y) in enumerate([("صور الأكلات", 1, 560), ("المنيو كامل", -1, 860), ("يلگاك من گوگل", 1, 1160)]):
        p = pop(t, T("يشوف") - 0.3 + k * 0.45)
        im = pill(txt, 32, col=CYAN if k % 2 else WHITE)
        x = CX + sd * (225 + im.width / 2 - 30)
        if p > 0.01: place(f, im, x, y, a * clamp(p * 1.5), 0.8 + 0.2 * p)

# ---------- send + outro ----------
def scene_send(f, t):
    if t < S_SEND - 0.1 or t > T_OUT + 0.4: return
    out = 1 - prog(t, T_OUT - 0.2, 0.3)
    p = ease_back(prog(t, S_SEND, 0.45))
    k = t - S_SEND
    x = CX - 120 + k * 110; y = 860 - math.sin(k * 2.0) * 60
    s = 150 * (0.6 + 0.4 * p)
    lay, d = overlay(f); al = int(255 * clamp(p * 1.5) * out)
    pts = [(x + s, y - s * 0.3), (x - s, y - s * 0.05), (x - s * 0.35, y + s * 0.15), (x - s * 0.2, y + s * 0.7)]
    d.polygon([pts[0], pts[1], pts[2]], fill=WHITE + (al,)); d.polygon([pts[0], pts[2], pts[3]], fill=CYAN + (al,))
    for j in range(4):
        tx = x - s - 40 - j * 50; ty = y + 20 + j * 18
        d.ellipse((tx - 8, ty - 8, tx + 8, ty + 8), fill=CYAN + (int(al * (1 - j / 4)),))
    f.alpha_composite(lay)
    place(f, cloche(150), CX, 520, clamp(p * 1.5) * out)
    place(f, pill("دزّه لصاحب مطعم تعرفه", 50), CX, 1200, ease_out(prog(t, T("لصاحب"), 0.3)) * out)

def scene_outro(f, t):
    if t < T_OUT - 0.1: return
    p = ease_out(prog(t, T_OUT, 0.55))
    logo = text_img("NEXO", EN, 260, WHITE, rtl=False)
    if p < 1:
        logo = logo.copy(); m = Image.new("L", logo.size, 0)
        ImageDraw.Draw(m).rectangle((int(logo.width * (1 - p)), 0, logo.width, logo.height), fill=255)
        logo.putalpha(Image.composite(logo.getchannel("A"), Image.new("L", logo.size, 0), m))
    place(f, logo, CX, 640, clamp(p * 2))
    place(f, text_img("نيكسو", AR, 56, WHITE), CX + 260, 780, ease_out(prog(t, T_OUT + 0.3, 0.35)))
    q = ease_out(prog(t, T_OUT + 0.5, 0.4))
    if q > 0.01:
        lay, d = overlay(f); hw = 160 * q
        d.line((CX - hw, 870, CX + hw, 870), fill=CYAN + (int(255 * q),), width=5); f.alpha_composite(lay)
    ws = [("مطعمك", False, T_OUT + 0.9), ("يرد", True, T_OUT + 1.2), ("على", False, T_OUT + 1.5), ("زبائنه", False, T_OUT + 1.8), ("24 ساعة", True, T_OUT + 2.1)]
    imgs = [word_img(w, a) for w, a, _ in ws]; gap = -40
    total = sum(i.width for i in imgs) + gap * (len(imgs) - 1)
    sc = min(1.0, 960 / total); x = W / 2 + total * sc / 2
    for (w, a, st), im in zip(ws, imgs):
        r = ease_out(prog(t, st, 0.26))
        if r > 0.01: place(f, blurred(w, a, int(round((1 - r) * 8))), x - im.width * sc / 2, 1040 + (1 - r) * 24, r, sc)
        x -= (im.width + gap) * sc
    c = ease_back(prog(t, T_OUT + 2.4, 0.45))
    if c > 0.01:
        btn = rounded(640, 140, 70, BLUE, grad=(BLUE, (0, 160, 255))).copy()
        bt = text_img("راسلنا هسه", AR, 70, WHITE)
        btn.alpha_composite(bt, ((btn.width - bt.width) // 2, (btn.height - bt.height) // 2))
        pulse = 1 + 0.035 * math.sin(t * 6) * prog(t, T_OUT + 2.9, 0.3)
        place(f, btn, CX, 1300, clamp(c * 1.4), (0.8 + 0.2 * c) * pulse)
    dd = ease_out(prog(t, T_OUT + 2.8, 0.4))
    place(f, text_img("WhatsApp  07751027553", EN_SB, 50, WHITE, rtl=False), CX, 1490, dd)
    place(f, text_img("nexodeveloper.net", EN_SB, 46, CYAN, rtl=False), CX, 1570, dd)
    place(f, text_img("Connect to the Future.", EN_SB, 40, GRAY, rtl=False), CX, 1680, ease_out(prog(t, T_OUT + 3.3, 0.5)))

def frame(i):
    t = i / FPS
    f = background(t)
    scene_hook(f, t); scene_am(f, t); scene_noon(f, t); scene_night(f, t)
    scene_bot(f, t); scene_site(f, t); day_header(f, t)
    scene_send(f, t); scene_outro(f, t)
    if t < T_OUT: captions(f, t)
    return f.convert("RGB")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        for ts in sys.argv[1:]: frame(int(round(float(ts) * FPS))).save(f"p_{ts}.png")
        sys.exit()
    out = os.environ.get("OUT", "v7.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out],
                         stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait()
