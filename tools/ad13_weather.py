"""Reel 13 — fresh angle: "نشرة الرسائل لمحلك" presented as a TV weather forecast.
Frame 0 = forecast title card (cloud + chat bubble in brackets). A day-part strip (الصبح / العصر / الليل) drives
the forecast card: morning = light cloud with a couple of question bubbles, afternoon = shower of message bubbles from
Messenger / Instagram / WhatsApp, night = storm with lightning, bubbles pile up on a phone, one customer drifts away
("راح لغيرك"). Then the bot under an umbrella in brackets turns the storm into blue replies, feature pills + mini chat,
optional website, tomorrow's forecast "سماء صافية" with every message answered, send prompt, outro.
Voice sped up 1.1x (atempo); word timings = ElevenLabs alignment / 1.1.
Usage: python3 ad13_weather.py [t1 t2 ...]  (preview frames) | no args -> v13.mp4 (OUT env)"""
import sys, os, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter
from style_ad import (background, brackets, word_img, blurred, bot_icon, bot_eyes, site_card,
                      gradient, text_img, rounded, place, ease_out, ease_back, prog, clamp,
                      NAVY, DNAVY, BLUE, CYAN, PURPLE, WHITE, GRAY, AR, EN, EN_SB, W, H, FPS)
from render import AR_BLACK, AR_REG
from ad4_step_chat import pill, cust_bubble, bot_bubble, overlay, pop
from ad3_night_story import moon
from ad11_order_tracking import sun, check_dot, platform_icon

DUR = 44.0
N = int(DUR * FPS)
CX = W // 2
TY = 1610
SPEED = 1.1

_RAW = [("هلا", 0), ("بيك،", 0.44), ("وياك", 0.96), ("نشرة", 1.6), ("الرسائل", 1.88), ("لمحلك.", 2.52),
        ("الصبح:", 3.52), ("غيوم", 4.48), ("خفيفة،", 4.92), ("كم", 5.72), ("سؤال", 6.0), ("هنا", 6.2), ("وهناك", 6.48),
        ("عن", 7.12), ("القياس", 7.28), ("والتوصيل.", 7.72), ("العصر:", 8.8), ("زخات", 9.68), ("رسائل", 10.2),
        ("من", 10.72), ("ماسنجر", 10.84), ("وإنستغرام", 11.52), ("وواتساب.", 12.28), ("وبالليل؟", 13.2),
        ("عاصفة", 14.08), ("رسائل", 14.76), ("قوية", 15.2), ("وإنت", 15.64), ("نايم،", 16.0), ("وتكعد", 16.52),
        ("الصبح", 16.96), ("تشوفها", 17.36), ("متراكمة،", 17.88), ("وكل", 18.8), ("رسالة", 19.24), ("ما", 19.64),
        ("تنرد", 19.76), ("ممكن", 20.32), ("زبونها", 20.72), ("يروح", 21.08), ("لغيرك.", 21.36), ("الحل", 22.32),
        ("بسيط:", 22.8), ("موظف", 23.44), ("مبيعات", 23.92), ("ذكي", 24.4), ("من", 24.8), ("نيكسو.", 24.96),
        ("يرد", 25.72), ("على", 26.0), ("زبائنك", 26.16), ("بثانية،", 26.72), ("يجاوب", 27.56), ("أسئلتهم،", 27.92),
        ("يعرض", 28.76), ("المنتجات", 29.12), ("ويثبّت", 29.88), ("الطلب،", 30.4), ("ليل", 31.12), ("ونهار.", 31.36),
        ("وإذا", 32.04), ("تريد،", 32.32), ("نسويلك", 32.92), ("موقع", 33.36), ("احترافي", 33.72), ("هم.", 34.28),
        ("وتوقعات", 34.84), ("باچر؟", 35.48), ("سماء", 36.2), ("صافية،", 36.56), ("وكل", 37.28), ("رسالة", 37.64),
        ("تنرد", 38.08), ("بوقتها.", 38.4), ("راسلنا", 39.28), ("هسه", 39.72), ("على", 40.0), ("الواتساب،", 40.16),
        ("ودزّ", 41.0), ("الفيديو", 41.307), ("لصاحب", 41.68), ("محل", 42.08), ("تعرفه.", 42.4)]
WT = [(w, round(t / SPEED, 3)) for w, t in _RAW]
LAYOUT = [[2], [4], [3], [4, 3], [3], [2, 2], [4], [2], [2, 2], [4], [2, 2], [2], [2, 3], [2, 2], [2], [2, 2], [2],
          [2, 4], [2], [2], [2, 2], [2, 2], [2, 3]]
ACCENT = {"بيك،", "نشرة", "الرسائل", "الصبح:", "غيوم", "خفيفة،", "القياس", "والتوصيل.", "العصر:", "زخات", "ماسنجر",
          "وإنستغرام", "وواتساب.", "وبالليل؟", "عاصفة", "قوية", "نايم،", "متراكمة،", "تنرد", "لغيرك.", "بسيط:", "موظف",
          "مبيعات", "ذكي", "نيكسو.", "بثانية،", "أسئلتهم،", "الطلب،", "ليل", "ونهار.", "موقع", "احترافي", "باچر؟", "سماء",
          "صافية،", "بوقتها.", "هسه", "الواتساب،", "ودزّ", "لصاحب", "محل"}
VO_END = 43.04 / SPEED
T_OUT = VO_END + 0.25

SEGS = []
i = 0
for rows in LAYOUT:
    rr = []
    for n in rows:
        rr.append([(w, w in ACCENT, t) for w, t in WT[i:i + n]]); i += n
    SEGS.append([rr[0][0][2], None, rr])
assert i == len(WT), (i, len(WT))
for k, S in enumerate(SEGS):
    S[1] = (SEGS[k + 1][0] - 0.03) if k + 1 < len(SEGS) else VO_END

def T(word, after=0.0):
    for w, t in WT:
        if w == word and t >= after - 1e-6: return t
    raise KeyError(word)

def captions(f, t, y=TY):
    for s, e, rows in SEGS:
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

S_MORN = T("الصبح:"); S_AFT = T("العصر:"); S_NIGHT = T("وبالليل؟"); S_PILE = T("وتكعد"); S_LOSE = T("وكل")
S_SOL = T("الحل"); S_FEAT = T("يرد"); S_SITE = T("وإذا"); S_TMR = T("وتوقعات"); S_SEND = T("راسلنا")

# ---------- icons ----------
@lru_cache(None)
def cloud(s=360, col=(235, 242, 252), dark=False):
    """fluffy cloud, s = width"""
    h = int(s * 0.62); im = Image.new("RGBA", (s + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im); o = 20
    c = col + (255,)
    for (x, y, r) in [(0.28, 0.58, 0.22), (0.5, 0.42, 0.3), (0.74, 0.56, 0.22), (0.62, 0.66, 0.2), (0.38, 0.68, 0.2)]:
        d.ellipse((o + (x - r) * s, o + y * h - r * s, o + (x + r) * s, o + y * h + r * s), fill=c)
    d.rounded_rectangle((o + 0.1 * s, o + 0.6 * h, o + 0.9 * s, o + 0.98 * h), int(0.18 * h), fill=c)
    if dark:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((0, int(o + 0.7 * h), im.width, im.height), fill=(20, 30, 60, 90))
        im = Image.composite(Image.alpha_composite(im, sh), im, im.getchannel("A"))
    return im

@lru_cache(None)
def mini_chat(s=120, col=BLUE):
    im = Image.new("RGBA", (s + 20, s + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im); o = 10
    d.rounded_rectangle((o, o, o + s, o + s * 0.72), int(s * 0.26), fill=col + (255,))
    d.polygon([(o + s * 0.22, o + s * 0.66), (o + s * 0.14, o + s * 0.95), (o + s * 0.46, o + s * 0.7)], fill=col + (255,))
    for k in range(3):
        cx = o + s * (0.3 + 0.2 * k); cy = o + s * 0.36
        d.ellipse((cx - s * 0.06, cy - s * 0.06, cx + s * 0.06, cy + s * 0.06), fill=WHITE + (255,))
    return im

@lru_cache(None)
def title_icon():
    im = Image.new("RGBA", (620, 520), (0, 0, 0, 0))
    s = sun(230); im.alpha_composite(s, (330, 20))
    c = cloud(440); im.alpha_composite(c, (60, 150))
    m = mini_chat(170); im.alpha_composite(m, (360, 300))
    return im

@lru_cache(None)
def bolt(s=150):
    im = Image.new("RGBA", (s, int(s * 1.5)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(0.62, 0), (0.18, 0.56), (0.46, 0.56), (0.3, 1.0), (0.84, 0.38), (0.54, 0.38), (0.74, 0)]
    d.polygon([(x * s, y * s * 1.5) for x, y in pts], fill=(255, 214, 90, 255))
    g = im.filter(ImageFilter.GaussianBlur(10)); out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.alpha_composite(g); out.alpha_composite(g); out.alpha_composite(im)
    return out

@lru_cache(None)
def umbrella(s=520):
    h = int(s * 0.75); im = Image.new("RGBA", (s + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im); o = 10
    canopy = gradient(s, s // 2, BLUE, CYAN).convert("RGBA")
    m = Image.new("L", (s, s // 2), 0); md = ImageDraw.Draw(m)
    md.pieslice((0, 0, s, s), 180, 360, fill=255)
    for k in range(4):   # scalloped bottom
        r = s / 8; cx = r + k * 2 * r
        md.ellipse((cx - r, s / 2 - r * 0.7, cx + r, s / 2 + r * 0.7), fill=0)
    im.paste(canopy, (o, o), m)
    for k in range(1, 4):
        x = o + k * s / 4
        d.line((o + s / 2, o + 6, x, o + s / 2 - s / 16), fill=(255, 255, 255, 90), width=4)
    d.line((o + s / 2, o + s / 2 - 20, o + s / 2, o + s / 2 + 50), fill=WHITE + (255,), width=12)
    d.ellipse((o + s / 2 - 12, o - 4, o + s / 2 + 12, o + 20), fill=WHITE + (255,))
    return im

@lru_cache(None)
def phone_big(w=420, h=560):
    p = rounded(w, h, 56, (10, 26, 56), border=(0, 212, 255, 170), shadow=False).copy(); d = ImageDraw.Draw(p); o = 40
    d.rounded_rectangle((o + w // 2 - 60, o + 18, o + w // 2 + 60, o + 34), 8, fill=NAVY + (255,))
    return p

@lru_cache(None)
def badge_n(n):
    s = 96; im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((4, 4, s - 4, s - 4), fill=(255, 70, 90, 255), outline=NAVY + (255,), width=6)
    tx = text_img(str(n) if n < 10 else "9+", EN, 40 if n < 10 else 34, WHITE, rtl=False)
    im.alpha_composite(tx, (s // 2 - tx.width // 2, s // 2 - tx.height // 2 - 2))
    return im

@lru_cache(None)
def level_bar(level, label):
    """forecast intensity meter (illustrative, no numbers): 5 segments"""
    w, h = 820, 120
    c = rounded(w, h, 40, (8, 22, 48), border=(0, 212, 255, 80), shadow=False).copy(); d = ImageDraw.Draw(c); o = 40
    tx = text_img("زحمة الرسائل", AR_REG, 34, GRAY)
    c.alpha_composite(tx, (o + w - 30 - tx.width + 40, o + h // 2 - tx.height // 2))
    cols = [(0, 212, 255), (0, 170, 255), (90, 120, 255), (190, 90, 255), (255, 80, 110)]
    for k in range(5):
        x1 = o + w - 300 - k * 76; x0 = x1 - 62
        on = k < level
        d.rounded_rectangle((x0, o + 42, x1, o + h - 42), 14, fill=(cols[k] + (255,)) if on else (40, 56, 86, 255))
    lt = text_img(label, AR_BLACK, 38, WHITE)
    c.alpha_composite(lt, (o + 24 - 40, o + h // 2 - lt.height // 2))
    return c

# ---------- day-part strip ----------
PARTS = [("الصبح", S_MORN), ("العصر", S_AFT), ("الليل", S_NIGHT)]
def strip(f, t, a):
    if a <= 0.01: return
    cur = sum(1 for _, s in PARTS if t >= s - 0.05) - 1
    for k, (lab, s) in enumerate(PARTS):
        x = CX + 320 - k * 320
        on = k == cur
        im = pill(lab, 44, fill=BLUE if on else DNAVY, border=(0, 212, 255, 230 if on else 90), col=WHITE if on else GRAY,
                  font=AR_BLACK if on else AR)
        place(f, im, x, 300, a * clamp(pop(t, s - 0.1) * 1.4) if t < s + 0.4 else a, 1.06 if on else 0.94)
    lay, d = overlay(f)
    d.line((CX - 470, 380, CX + 470, 380), fill=(0, 212, 255, int(60 * a)), width=3)
    xp = CX + 320 - max(0, cur) * 320
    d.line((xp - 90, 380, xp + 90, 380), fill=CYAN + (int(255 * a),), width=7)
    f.alpha_composite(lay)

# ---------- hook / title (frame 0) ----------
def scene_hook(f, t):
    if t > S_MORN + 0.2: return
    out = 1 - prog(t, S_MORN - 0.35, 0.35)
    place(f, pill("● نشرة اليوم", 42, col=CYAN), CX, 250, out)
    place(f, text_img("نشرة الرسائل", AR_BLACK, 150, WHITE), CX, 440, out)
    place(f, text_img("شنو ينتظر محلك اليوم؟", AR_BLACK, 66, CYAN, glow=10), CX, 610, out)
    bob = math.sin(t * 2.0) * 10
    place(f, title_icon(), CX, 1040 + bob, out)
    brackets(f, CX, 1040, 680, -1.0, t, out=out)
    place(f, pill("الصبح  ·  العصر  ·  الليل", 40, col=WHITE, border=(169, 184, 204, 120)), CX, 1420,
          out * clamp(pop(t, T("الرسائل")) * 1.4))

# ---------- forecast card (morning / afternoon) ----------
CARD_Y = 880
def scene_day(f, t):
    if t < S_MORN - 0.1 or t > S_NIGHT + 0.3: return
    a_in = ease_out(prog(t, S_MORN, 0.4)); a = a_in * (1 - prog(t, S_NIGHT - 0.2, 0.4))
    if a <= 0.01: return
    card = rounded(940, 900, 56, (9, 24, 52), border=(0, 212, 255, 130))
    place(f, card, CX, CARD_Y + (1 - a_in) * 300, a)
    aft = t >= S_AFT - 0.05
    # sky
    place(f, sun(150), CX + 260, 640, a * (1 - 0.6 * prog(t, S_AFT, 0.6)))
    drift = math.sin(t * 0.9) * 18
    place(f, cloud(380), CX - 40 + drift, 680, a)
    if aft: place(f, cloud(300, (200, 214, 236)), CX + 230 - drift, 720, a * clamp(pop(t, S_AFT) * 1.4))
    if not aft:
        # two gentle question bubbles
        for k, (txt, st) in enumerate([("عدكم قياس XL؟", T("سؤال")), ("توصلون للبصرة؟", T("القياس"))]):
            if t < st - 0.1: continue
            p = pop(t, st - 0.1)
            place(f, cust_bubble(txt, 40), CX + (150 if k == 0 else -130), 940 + k * 130 + math.sin(t * 2 + k) * 6,
                  a * clamp(p * 1.4), 0.85 + 0.15 * p)
        place(f, level_bar(1, "خفيفة"), CX, 1230, a * clamp(pop(t, T("خفيفة،")) * 1.4))
    else:
        # shower of message bubbles from the three platforms
        lay, d = overlay(f)
        for k in range(16):
            ph = ((t - S_AFT) * 0.9 + (k * 0.618) % 1) % 1
            x = CX - 330 + (k * 97) % 640; y = 800 + ph * 230
            al = int(220 * a * math.sin(ph * math.pi))
            d.rounded_rectangle((x - 22, y - 14, x + 22, y + 14), 12, fill=(CYAN if k % 3 else WHITE) + (al,))
        f.alpha_composite(lay)
        for k, (kind, w) in enumerate([("m", "ماسنجر"), ("i", "وإنستغرام"), ("w", "وواتساب.")]):
            st = T(w) - 0.1
            if t < st: continue
            p = pop(t, st)
            place(f, platform_icon(kind, 130), CX + 260 - k * 260, 1130, a * clamp(p * 1.4), 0.8 + 0.2 * p)
        place(f, level_bar(3, "زخات"), CX, 1270, a * clamp(pop(t, T("زخات")) * 1.4))

# ---------- night storm ----------
def scene_night(f, t):
    if t < S_NIGHT - 0.2 or t > S_SOL + 0.3: return
    a = ease_out(prog(t, S_NIGHT - 0.1, 0.4)) * (1 - prog(t, S_SOL - 0.2, 0.4))
    if a <= 0.01: return
    lay, d = overlay(f)
    d.rectangle((0, 0, W, H), fill=(2, 5, 14, int(120 * a)))
    for k in range(18):   # stars
        x = (k * 173) % W; y = 420 + (k * 89) % 300; tw = 0.5 + 0.5 * math.sin(t * 2.2 + k)
        d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=WHITE + (int(120 * tw * a),))
    f.alpha_composite(lay)
    place(f, moon(110), CX + 380, 470, a * 0.9)
    # flash
    for fl in (T("عاصفة") + 0.05, T("قوية") + 0.1):
        k = t - fl
        if 0 < k < 0.35:
            lay, d = overlay(f); d.rectangle((0, 0, W, H), fill=(200, 220, 255, int(70 * (1 - k / 0.35) * a))); f.alpha_composite(lay)
    shake = math.sin(t * 40) * 6 * clamp(1 - abs(t - T("عاصفة") - 0.2) / 0.5)
    pile_mode = t >= S_PILE - 0.05
    cy = 600 if not pile_mode else 520
    place(f, cloud(460, (120, 136, 170), dark=True), CX - 90 + shake, cy, a)
    place(f, cloud(380, (96, 110, 146), dark=True), CX + 170 - shake, cy + 40, a)
    if t > T("عاصفة") - 0.1:
        place(f, bolt(130), CX + 40, cy + 230, a * (0.6 + 0.4 * abs(math.sin(t * 7))) * clamp(pop(t, T("عاصفة") - 0.1) * 1.4))
    # phone + piling bubbles
    py = 1130
    place(f, phone_big(), CX, py, a * clamp(pop(t, S_NIGHT + 0.2) * 1.4))
    if not pile_mode:
        lay, d = overlay(f)
        for k in range(22):
            ph = ((t - S_NIGHT) * 1.3 + (k * 0.618) % 1) % 1
            x = CX - 360 + (k * 131) % 720; y = 780 + ph * 520
            al = int(230 * a * math.sin(ph * math.pi))
            d.rounded_rectangle((x - 26, y - 16, x + 26, y + 16), 14, fill=(CYAN if k % 2 else WHITE) + (al,))
        f.alpha_composite(lay)
    n = 0
    if t > S_NIGHT + 0.6: n = min(12, int((t - S_NIGHT - 0.6) / 0.28) + 1)
    msgs = ["عدكم توصيل؟", "شكد يطول الطلب؟", "أكو لون أسود؟", "مفتوحين باچر؟", "أريد أطلب", "وين موقعكم؟"]
    for k in range(min(n, 6)):
        st = S_NIGHT + 0.6 + k * 0.28
        p = pop(t, st)
        yy = py + 195 - k * 76
        place(f, cust_bubble(msgs[k], 24), CX + (22 if k % 2 else -22), yy, a * clamp(p * 1.4) * (0.55 if t > S_LOSE and k == 3 else 1), 0.8 + 0.2 * p)
    if n:
        place(f, badge_n(n), CX + 215, py - 290, a, 1 + 0.12 * max(0, 1 - ((t - S_NIGHT - 0.6) % 0.28) / 0.18))
    if t > S_NIGHT + 0.3:
        place(f, level_bar(5, "عاصفة"), CX, 380, a * clamp(pop(t, S_NIGHT + 0.3) * 1.4))
    if pile_mode:
        p = pop(t, S_PILE)
        place(f, sun(90), CX - 380, 470, a * clamp(p * 1.4))
        place(f, pill("الصبح… كلها متراكمة", 34, col=GRAY, border=(169, 184, 204, 120)), CX - 250, 790, a * clamp(pop(t, T("متراكمة،") - 0.1) * 1.4))
    if t > T("زبونها") - 0.15:
        k = t - (T("زبونها") - 0.15); p = ease_out(clamp(k / 0.9))
        place(f, mini_chat(110, (169, 184, 204)), CX + 300 + p * 260, 900 - p * 40, a * (1 - p * 0.7))
        place(f, pill("راح لغيرك", 34, col=(255, 160, 170), fill=(60, 20, 40), border=(255, 90, 110, 220)),
              CX + 300, 1010, a * clamp(pop(t, T("يروح") - 0.1) * 1.4))

# ---------- solution: bot under the umbrella ----------
def scene_sol(f, t):
    if t < S_SOL - 0.15 or t > S_FEAT + 0.3: return
    a = ease_out(prog(t, S_SOL - 0.1, 0.4)) * (1 - prog(t, S_FEAT - 0.2, 0.4))
    if a <= 0.01: return
    place(f, cloud(420, (120, 136, 170), dark=True), CX - 120, 400, a * 0.7)
    place(f, cloud(340, (96, 110, 146), dark=True), CX + 200, 430, a * 0.7)
    # rain that bounces off the umbrella and turns into blue replies
    lay, d = overlay(f)
    for k in range(14):
        ph = ((t - S_SOL) * 1.4 + k * 0.071) % 1
        x = CX - 380 + (k * 59) % 760; y = 520 + ph * 200
        al = int(200 * a * math.sin(ph * math.pi))
        d.line((x, y, x - 8, y + 30), fill=(169, 200, 255, al), width=5)
    f.alpha_composite(lay)
    q = ease_back(prog(t, S_SOL, 0.5))
    place(f, umbrella(560), CX, 820, a * clamp(q * 1.5), 0.8 + 0.2 * q)
    bq = ease_back(prog(t, S_SOL + 0.25, 0.5)); by = 1070
    place(f, bot_icon(), CX, by, a * clamp(bq * 1.5), 0.36 * (0.8 + 0.2 * bq))
    bot_eyes(f, CX, by, 0.36 * (0.8 + 0.2 * bq), t, a * clamp(bq * 1.5))
    brackets(f, CX, 900, 700, S_SOL + 0.2, t, out=a)
    if t > T("موظف") - 0.1:
        p = pop(t, T("موظف") - 0.1)
        place(f, text_img("موظف مبيعات ذكي", AR_BLACK, 84, CYAN, glow=10), CX, 1345, a * clamp(p * 1.4), 0.9 + 0.1 * p)
    if t > T("نيكسو.") - 0.15:
        p = pop(t, T("نيكسو.") - 0.15)
        place(f, text_img("NEXO", EN, 56, WHITE, rtl=False), CX, 1450, a * clamp(p * 1.4))
    for k in range(3):   # replies flying out sideways
        st = S_SOL + 0.6 + k * 0.35
        if t < st: continue
        kk = t - st; p = ease_out(clamp(kk / 0.6))
        side = -1 if k % 2 == 0 else 1
        place(f, check_dot(True, 30), CX + side * (200 + 160 * p), 1000 - k * 70, a * clamp(1.4 * p))

# ---------- features ----------
def scene_feat(f, t):
    if t < S_FEAT - 0.1 or t > S_SITE + 0.2: return
    a = ease_out(prog(t, S_FEAT, 0.35)) * (1 - prog(t, S_SITE - 0.25, 0.3))
    if a <= 0.01: return
    q = ease_back(prog(t, S_FEAT, 0.5)); by = 560
    place(f, bot_icon(), CX, by, a * clamp(q * 1.5), 0.42 * (0.8 + 0.2 * q))
    bot_eyes(f, CX, by, 0.42 * (0.8 + 0.2 * q), t, a * clamp(q * 1.5))
    brackets(f, CX, by, 300, S_FEAT, t, out=a)
    feats = [(T("بثانية،"), "يرد بثانية", 860, CX + 220), (T("يجاوب"), "يجاوب الأسئلة", 860, CX - 220),
             (T("يعرض"), "يعرض المنتجات", 1000, CX + 220), (T("ويثبّت"), "يثبّت الطلب", 1000, CX - 220)]
    for st, txt, y, x in feats:
        if t < st - 0.1: continue
        p = pop(t, st - 0.1)
        place(f, pill(txt, 44, col=WHITE), x, y, a * clamp(p * 1.4), 0.85 + 0.15 * p)
    if t > T("ليل") - 0.1:
        p = pop(t, T("ليل") - 0.1)
        place(f, pill("ليل ونهار 24/7", 46, fill=BLUE, border=(0, 212, 255, 230), col=WHITE, font=AR_BLACK), CX, 1150, a * clamp(p * 1.4), 0.85 + 0.15 * p)
        place(f, moon(70), CX + 330, 500, a * clamp(pop(t, T("ونهار.") - 0.1) * 1.4))
        place(f, sun(80), CX - 330, 500, a * clamp(p * 1.4))
    if t > T("زبائنك", S_FEAT) - 0.1:
        p = pop(t, T("زبائنك", S_FEAT) - 0.1)
        cb = cust_bubble("أريد قياس L", 36)
        place(f, cb, CX + 430 - (cb.width - 80) / 2, 1290, a * clamp(p * 1.4) * (1 - prog(t, T("ليل") - 0.3, 0.3)), 0.85 + 0.15 * p)
    if t > T("بثانية،") + 0.2:
        p = pop(t, T("بثانية،") + 0.2)
        bb = bot_bubble("موجود عيوني، أثبّتلك الطلب؟ ✓", 34)
        place(f, bb, CX - 430 + (bb.width - 80) / 2, 1290 + 120 * prog(t, T("ليل") - 0.3, 0.3), a * clamp(p * 1.4) * (1 - prog(t, T("ليل") - 0.3, 0.3)), 0.85 + 0.15 * p)

# ---------- website ----------
def scene_site(f, t):
    if t < S_SITE - 0.1 or t > S_TMR + 0.2: return
    a = ease_out(prog(t, S_SITE, 0.35)) * (1 - prog(t, S_TMR - 0.25, 0.3))
    p = ease_back(prog(t, S_SITE, 0.5))
    place(f, pill("وإذا تريد", 38, col=GRAY, border=(169, 184, 204, 120)), CX, 420, a * clamp(p * 1.4))
    place(f, site_card(1), CX, 900, a * clamp(p * 1.4), 0.78 * (0.85 + 0.15 * p))
    if t > T("موقع") - 0.1:
        q = pop(t, T("موقع") - 0.1)
        place(f, pill("+ موقع احترافي", 50, fill=BLUE, border=(0, 212, 255, 230), col=WHITE, font=AR_BLACK), CX, 1360, a * clamp(q * 1.4), 0.85 + 0.15 * q)

# ---------- tomorrow: clear sky ----------
def scene_tmr(f, t):
    if t < S_TMR - 0.1 or t > S_SEND + 0.2: return
    a = ease_out(prog(t, S_TMR, 0.35)) * (1 - prog(t, S_SEND - 0.25, 0.3))
    if a <= 0.01: return
    p = ease_back(prog(t, S_TMR, 0.5))
    place(f, pill("توقعات باچر", 44, fill=BLUE, border=(0, 212, 255, 230), col=WHITE, font=AR_BLACK), CX, 330, a * clamp(p * 1.4))
    card = rounded(940, 820, 56, (9, 30, 66), border=(0, 212, 255, 160))
    place(f, card, CX, 860, a * clamp(p * 1.4), 0.92 + 0.08 * p)
    sp = ease_back(prog(t, T("سماء") - 0.1, 0.5))
    place(f, sun(260), CX, 640 - 20 * sp, a * clamp(sp * 1.4), 0.8 + 0.2 * sp + 0.02 * math.sin(t * 3))
    if t > T("صافية،") - 0.1:
        q = pop(t, T("صافية،") - 0.1)
        place(f, text_img("سماء صافية", AR_BLACK, 80, WHITE), CX, 830, a * clamp(q * 1.4), 0.9 + 0.1 * q)
    rows = [("عدكم توصيل؟", "إي نوصل ✓"), ("أكو لون أسود؟", "موجود ✓")]
    for k, (qq, rr) in enumerate(rows):
        st = T("وكل", S_TMR) - 0.1 + k * 0.45
        if t < st: continue
        q = pop(t, st)
        y = 980 + k * 120
        place(f, cust_bubble(qq, 32), CX + 220, y, a * clamp(q * 1.4), 0.85 + 0.15 * q)
        if t > st + 0.3:
            r = pop(t, st + 0.3)
            place(f, bot_bubble(rr, 32), CX - 230, y, a * clamp(r * 1.4), 0.85 + 0.15 * r)
    if t > T("بوقتها.") - 0.1:
        q = pop(t, T("بوقتها.") - 0.1)
        place(f, pill("كل رسالة تنرد بوقتها", 40, col=CYAN), CX, 1360, a * clamp(q * 1.4), 0.85 + 0.15 * q)

# ---------- send ----------
def scene_send(f, t):
    if t < S_SEND - 0.1 or t > T_OUT + 0.4: return
    out = 1 - prog(t, T_OUT - 0.2, 0.3)
    btn = rounded(600, 130, 65, BLUE, grad=(BLUE, (0, 160, 255))).copy()
    bt = text_img("راسلنا هسه", AR, 64, WHITE); btn.alpha_composite(bt, ((btn.width - bt.width) // 2, (btn.height - bt.height) // 2))
    place(f, btn, CX, 620, clamp(pop(t, S_SEND) * 1.4) * out, 1 + 0.03 * math.sin(t * 6))
    place(f, text_img("WhatsApp  07751027553", EN_SB, 54, WHITE, rtl=False), CX, 790, ease_out(prog(t, T("الواتساب،") - 0.1, 0.3)) * out)
    k = t - T("ودزّ")
    if k > 0:
        pp = ease_back(prog(t, T("ودزّ"), 0.4))
        x = CX - 160 + k * 120; y = 1040 - math.sin(k * 2.0) * 50; s = 110 * (0.6 + 0.4 * pp)
        lay, d = overlay(f); al = int(255 * clamp(pp * 1.5) * out)
        pts = [(x + s, y - s * 0.3), (x - s, y - s * 0.05), (x - s * 0.35, y + s * 0.15), (x - s * 0.2, y + s * 0.7)]
        d.polygon([pts[0], pts[1], pts[2]], fill=WHITE + (al,)); d.polygon([pts[0], pts[2], pts[3]], fill=CYAN + (al,))
        for j in range(4):
            tx = x - s - 40 - j * 50; ty = y + 20 + j * 18
            d.ellipse((tx - 8, ty - 8, tx + 8, ty + 8), fill=CYAN + (int(al * (1 - j / 4)),))
        f.alpha_composite(lay)
    place(f, pill("دزّه لصاحب محل تعرفه", 50), CX, 1260, ease_out(prog(t, T("لصاحب"), 0.3)) * out)

# ---------- outro ----------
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
    ws = [("خلّي", False, T_OUT + 0.6), ("سماء", True, T_OUT + 0.8), ("محلك", False, T_OUT + 1.0), ("صافية", True, T_OUT + 1.25)]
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
    r = ease_out(prog(t, T_OUT + 3.0, 0.5))
    place(f, pill("دزّه لصاحب محل تعرفه", 40, col=CYAN), CX, 1810, r)

def frame(i):
    t = i / FPS
    f = background(t)
    scene_hook(f, t)
    strip(f, t, ease_out(prog(t, S_MORN, 0.4)) * (1 - prog(t, S_NIGHT - 0.2, 0.4)))
    scene_day(f, t); scene_night(f, t); scene_sol(f, t)
    scene_feat(f, t); scene_site(f, t); scene_tmr(f, t)
    scene_send(f, t); scene_outro(f, t)
    if t < T_OUT: captions(f, t)
    return f.convert("RGB")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        for ts in sys.argv[1:]: frame(int(round(float(ts) * FPS))).save(f"p_{ts}.png")
        sys.exit()
    out = os.environ.get("OUT", "v13.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out],
                         stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait()
