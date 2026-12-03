"""Reel 11 — concept 10: كيف تبدي ويا NEXO بـ 3 خطوات, presented as a parcel-tracking screen:
"your order: an AI sales employee" travels by delivery van along a route with 4 stops.
Title card (frame 0: parcel in brackets + "3 خطوات") → route appears, van drives to stop 1 (WhatsApp chat with NEXO)
→ stop 2 (shop profile card filling in: products / customer questions / tone) → stop 3 (bot connects to Messenger,
Instagram, WhatsApp + test chat + optional website) → delivered to the shop: the employee is ready (reply in a second,
shows products, confirms orders, day and night) → send prompt → outro.
Voice was sped up 1.2x (atempo) to leave room for the end card; word timings below are the ElevenLabs alignment / 1.2.
Usage: python3 ad11_order_tracking.py [t1 t2 ...]  (preview frames) | no args -> v11.mp4 (OUT env)"""
import sys, os, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter
from style_ad import (background, brackets, word_img, blurred, bot_icon, bot_eyes, site_card,
                      gradient, text_img, rounded, place, ease_out, ease_back, prog, clamp,
                      NAVY, DNAVY, BLUE, CYAN, PURPLE, WHITE, GRAY, AR, EN, EN_SB, W, H, FPS)
from render import AR_BLACK, AR_REG
from ad4_step_chat import pill, cust_bubble, bot_bubble, overlay, pop
from ad3_night_story import moon, shirt

DUR = 44.0
N = int(DUR * FPS)
CX = W // 2
TY = 1580
SPEED = 1.2

_RAW = [("هلا", 0), ("بصاحب", 0.28), ("المحل!", 0.76), ("تريد", 1.52), ("موظف", 2.04), ("مبيعات", 2.32), ("ذكي", 2.88),
        ("لمحلك،", 3.24), ("بس", 4.24), ("متعرف", 4.56), ("منين", 5.04), ("تبدي؟", 5.32), ("سهلة،", 6.16), ("تابع", 6.88),
        ("ويانا", 7.12), ("الطلب", 7.4), ("خطوة", 7.92), ("بخطوة.", 8.32), ("الخطوة", 9.28), ("الأولى:", 9.68),
        ("راسلنا", 10.48), ("على", 10.88), ("الواتساب،", 11.0), ("وگلّنا", 11.72), ("بكلمتين", 12.12), ("شنو", 12.8),
        ("تبيع.", 13.08), ("الخطوة", 13.84), ("الثانية:", 14.24), ("نتعرّف", 15.0), ("على", 15.52), ("محلك،", 15.68),
        ("منتجاتك،", 16.76), ("أسئلة", 17.48), ("زبائنك", 17.84), ("المتكررة،", 18.44), ("وحتى", 19.44), ("أسلوب", 20.04),
        ("كلامك", 20.32), ("ويا", 20.68), ("الناس.", 20.88), ("الخطوة", 21.6), ("الثالثة:", 22.04), ("نجهّز", 22.88),
        ("البوت", 23.36), ("على", 23.8), ("ماسنجر", 23.96), ("وإنستغرام", 24.64), ("وواتساب،", 25.36), ("ونجرّبه", 26.32),
        ("ويّاك", 26.92), ("قبل", 27.4), ("لا", 27.56), ("يشتغل،", 27.68), ("ونصمّملك", 28.4), ("موقع", 29.2),
        ("احترافي", 29.44), ("إذا", 29.96), ("تحتاج.", 30.24), ("وهنا", 31.16), ("الطلب", 31.76), ("وصل", 32.4),
        ("لباب", 32.64), ("محلك!", 33.0), ("موظفك", 33.76), ("صار", 34.28), ("جاهز،", 34.44), ("يرد", 35.16),
        ("بثانية،", 35.56), ("يعرض", 36.2), ("منتجاتك،", 36.8), ("ويثبّت", 37.44), ("الطلبات", 37.92), ("ليل", 38.56),
        ("ونهار.", 38.88), ("راسلنا", 39.68), ("هسه", 40.08), ("وخلّي", 40.48), ("نبدي", 40.96), ("سوا،", 41.24),
        ("ودزّ", 41.88), ("الفيديو", 42.16), ("لصاحب", 42.64), ("محل", 43.08), ("تعرفه.", 43.44)]
WT = [(w, round(t / SPEED, 3)) for w, t in _RAW]
LAYOUT = [[3], [2, 3], [4], [3, 3], [2], [3], [4], [2], [3], [4], [2, 3], [2], [3], [3], [2, 3], [3, 2], [3, 2], [3],
          [2], [2], [4], [2, 3], [2, 3]]
ACCENT = {"المحل!", "موظف", "مبيعات", "ذكي", "تبدي؟", "سهلة،", "خطوة", "بخطوة.", "الأولى:", "راسلنا", "الواتساب،",
          "تبيع.", "الثانية:", "محلك،", "منتجاتك،", "أسئلة", "أسلوب", "الثالثة:", "البوت", "ماسنجر", "وإنستغرام",
          "وواتساب،", "ونجرّبه", "موقع", "احترافي", "وصل", "جاهز،", "بثانية،", "الطلبات", "ليل", "ونهار.", "هسه",
          "ودزّ", "لصاحب", "محل"}
VO_END = 36.72
T_OUT = 36.9

SEGS = []
i = 0
for rows in LAYOUT:
    rr = []
    for n in rows:
        rr.append([(w, w in ACCENT, t) for w, t in WT[i:i + n]]); i += n
    SEGS.append([rr[0][0][2], None, rr])
assert i == len(WT)
for k, S in enumerate(SEGS):
    S[1] = (SEGS[k + 1][0] - 0.03) if k + 1 < len(SEGS) else VO_END

def T(word, after=0.0):
    for w, t in WT:
        if w == word and t >= after: return t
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

S_TRACK = T("سهلة،")
S1 = T("الخطوة"); S2 = T("الخطوة", S1 + 1); S3 = T("الخطوة", S2 + 1)
S_DEL = T("وهنا"); S_SEND = T("راسلنا", S_DEL)
S_SITE = T("ونصمّملك"); S_TEST = T("ونجرّبه")

# ---------- icons ----------
@lru_cache(None)
def parcel(s=360):
    im = Image.new("RGBA", (s + 80, int(s * 1.05) + 80), (0, 0, 0, 0)); d = ImageDraw.Draw(im); o = 40
    lid = int(s * 0.22)
    body = gradient(s, int(s * 0.8), BLUE, PURPLE).convert("RGBA")
    m = Image.new("L", body.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, body.width, body.height), 26, fill=255)
    im.paste(body, (o, o + lid), m)
    d.rounded_rectangle((o - 14, o, o + s + 14, o + lid + 10), 20, fill=(0, 150, 255, 255))
    d.rectangle((o + s // 2 - 26, o, o + s // 2 + 26, o + lid + int(s * 0.8)), fill=CYAN + (255,))
    # label
    lx, ly = o + s // 2 - 120, o + lid + int(s * 0.36)
    d.rounded_rectangle((lx, ly, lx + 240, ly + 110), 18, fill=WHITE + (255,))
    tx = text_img("NEXO", EN, 52, NAVY, rtl=False)
    im.alpha_composite(tx, (lx + 120 - tx.width // 2, ly + 55 - tx.height // 2 - 2))
    return im

@lru_cache(None)
def van(s=1.0):
    w, h = int(190 * s), int(110 * s)
    im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im); o = 10
    # cab on the LEFT (driving left)
    d.rounded_rectangle((o, o + 30 * s, o + 70 * s, o + 86 * s), 16 * s, fill=WHITE + (255,))
    d.rounded_rectangle((o + 12 * s, o + 40 * s, o + 52 * s, o + 62 * s), 7 * s, fill=CYAN + (255,))
    d.rounded_rectangle((o + 58 * s, o, o + w - o, o + 86 * s), 16 * s, fill=WHITE + (255,))
    d.rectangle((o + 70 * s, o + 34 * s, o + w - 20 * s, o + 52 * s), fill=BLUE + (255,))
    for cx in (o + 42 * s, o + w - 46 * s):
        d.ellipse((cx - 19 * s, o + 70 * s, cx + 19 * s, o + 108 * s), fill=NAVY + (255,), outline=GRAY + (255,), width=int(5 * s))
    return im

@lru_cache(None)
def pin(kind, n):
    s = 120; im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = s // 2
    if kind == "done":
        d.ellipse((c - 34, c - 34, c + 34, c + 34), fill=CYAN + (255,))
        d.line((c - 16, c, c - 4, c + 13, c + 17, c - 13), fill=NAVY + (255,), width=9, joint="curve")
    elif kind == "active":
        d.ellipse((c - 48, c - 48, c + 48, c + 48), fill=(0, 212, 255, 60))
        d.ellipse((c - 34, c - 34, c + 34, c + 34), fill=BLUE + (255,), outline=CYAN + (255,), width=5)
        tx = text_img(str(n), EN, 38, WHITE, rtl=False); im.alpha_composite(tx, (c - tx.width // 2, c - tx.height // 2 - 2))
    else:
        d.ellipse((c - 30, c - 30, c + 30, c + 30), fill=DNAVY + (255,), outline=(90, 110, 140, 255), width=4)
        tx = text_img(str(n), EN, 32, GRAY, rtl=False); im.alpha_composite(tx, (c - tx.width // 2, c - tx.height // 2 - 2))
    return im

@lru_cache(None)
def flag_pin(done):
    s = 120; im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = s // 2
    d.ellipse((c - 34, c - 34, c + 34, c + 34), fill=(CYAN if done else DNAVY) + (255,), outline=(CYAN if done else (90, 110, 140)) + (255,), width=4)
    # little shop
    col = NAVY if done else GRAY
    d.polygon([(c - 20, c - 6), (c + 20, c - 6), (c + 16, c - 18), (c - 16, c - 18)], fill=col + (255,))
    d.rectangle((c - 16, c - 6, c + 16, c + 18), outline=col + (255,), width=5)
    d.rectangle((c - 5, c + 4, c + 5, c + 18), fill=col + (255,))
    return im

@lru_cache(None)
def shop(s=1.0):
    w, h = int(520 * s), int(470 * s)
    im = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0)); d = ImageDraw.Draw(im); o = 40
    d.rounded_rectangle((o + 20, o + 120, o + w - 20, o + h), 30, fill=DNAVY + (255,), outline=(0, 212, 255, 200), width=5)
    # awning stripes
    n = 6; sw = (w) / n
    for k in range(n):
        col = BLUE if k % 2 == 0 else WHITE
        d.rectangle((o + k * sw, o + 40, o + (k + 1) * sw, o + 120), fill=col + (255,))
        d.pieslice((o + k * sw, o + 90, o + (k + 1) * sw, o + 150), 0, 180, fill=col + (255,))
    d.rounded_rectangle((o, o, o + w, o + 50), 18, fill=(0, 150, 255, 255))
    tx = text_img("محلك", AR_BLACK, 38, WHITE); im.alpha_composite(tx, (o + w // 2 - tx.width // 2, o + 25 - tx.height // 2))
    # window with bot face
    wx0, wy0, wx1, wy1 = o + 60, o + 190, o + 300, o + 390
    d.rounded_rectangle((wx0, wy0, wx1, wy1), 24, fill=(12, 34, 72, 255), outline=CYAN + (255,), width=4)
    bx, by = (wx0 + wx1) // 2, (wy0 + wy1) // 2 + 6
    d.rounded_rectangle((bx - 70, by - 50, bx + 70, by + 50), 40, fill=WHITE + (255,))
    d.rounded_rectangle((bx - 50, by - 28, bx + 50, by + 24), 22, fill=NAVY + (255,))
    d.ellipse((bx - 32, by - 12, bx - 12, by + 8), fill=CYAN + (255,)); d.ellipse((bx + 12, by - 12, bx + 32, by + 8), fill=CYAN + (255,))
    d.line((bx, by - 50, bx, by - 72), fill=WHITE + (255,), width=6); d.ellipse((bx - 9, by - 86, bx + 9, by - 68), fill=CYAN + (255,))
    # door
    d.rounded_rectangle((o + 340, o + 210, o + 460, o + h), 18, fill=(12, 34, 72, 255), outline=CYAN + (255,), width=4)
    d.ellipse((o + 352, o + 330, o + 366, o + 344), fill=CYAN + (255,))
    return im

@lru_cache(None)
def sun(s=90):
    im = Image.new("RGBA", (s + 40, s + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = (s + 40) // 2
    for k in range(8):
        a = k * math.pi / 4
        d.line((c + math.cos(a) * s * 0.36, c + math.sin(a) * s * 0.36, c + math.cos(a) * s * 0.52, c + math.sin(a) * s * 0.52),
               fill=(255, 210, 90, 255), width=7)
    d.ellipse((c - s * 0.26, c - s * 0.26, c + s * 0.26, c + s * 0.26), fill=(255, 210, 90, 255))
    return im

@lru_cache(None)
def check_dot(on, r=34):
    im = Image.new("RGBA", (2 * r + 10, 2 * r + 10), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = r + 5
    if on:
        d.ellipse((c - r, c - r, c + r, c + r), fill=CYAN + (255,))
        d.line((c - r * 0.45, c, c - r * 0.1, c + r * 0.35, c + r * 0.5, c - r * 0.35), fill=NAVY + (255,), width=9, joint="curve")
    else:
        d.ellipse((c - r, c - r, c + r, c + r), outline=(90, 110, 140, 255), width=5)
    return im

# ---------- hook / title card (frame 0) ----------
def scene_hook(f, t):
    if t > S_TRACK + 0.2: return
    out = 1 - prog(t, S_TRACK - 0.3, 0.35)
    place(f, pill("طلب جديد لصاحب المحل", 42, col=CYAN), CX, 250, out)
    place(f, text_img("3 خطوات", AR_BLACK, 190, CYAN, glow=14), CX, 450, out)
    place(f, text_img("وموظفك الذكي يوصل لمحلك", AR_BLACK, 70, WHITE), CX, 630, out)
    bob = math.sin(t * 2.2) * 10
    place(f, parcel(380), CX, 1010 + bob, out)
    brackets(f, CX, 1010, 600, -1.0, t, out=out)
    # tracking chip + van on a small dashed road
    lay, d = overlay(f)
    for x in range(140, 940, 44):
        d.line((x, 1385, x + 22, 1385), fill=(169, 184, 204, int(150 * out)), width=5)
    f.alpha_composite(lay)
    vx = 860 - (t % 6) * 40
    place(f, van(0.9), vx, 1345, out)
    place(f, pill("تتبّع طلبك", 34, col=WHITE, border=(169, 184, 204, 150)), 290, 1300, out)

# ---------- route (persistent tracker at the top) ----------
PX = [920, 653, 386, 140]
RY = 330
LABELS = ["راسلنا", "نتعرّف", "نجهّز", "وصل"]
STOPS = [S1, S2, S3, S_DEL]

def van_x(t):
    x = 1160 + (PX[0] - 1160) * ease_out(prog(t, S_TRACK, 1.0))
    for k in range(1, 4):
        p = ease_out(prog(t, STOPS[k] - 0.1, 0.9))
        if p > 0: x = x + (PX[k] - x) * p
    return x

def scene_route(f, t):
    if t < S_TRACK - 0.1 or t > S_SEND + 0.2: return
    a = ease_out(prog(t, S_TRACK, 0.4)) * (1 - prog(t, S_SEND - 0.2, 0.3))
    if a <= 0.01: return
    A = int(255 * a)
    plate = rounded(1000, 230, 50, (6, 16, 34), border=(0, 212, 255, 90), shadow=False)
    place(f, plate, CX, RY + 10, a)
    lay, d = overlay(f)
    vx = van_x(t)
    for x in range(PX[3], PX[0], 34):
        d.line((x, RY, x + 18, RY), fill=(90, 110, 140, A), width=6)
    d.line((vx, RY, PX[0], RY), fill=CYAN + (A,), width=7)
    f.alpha_composite(lay)
    for k, x in enumerate(PX):
        reached = t >= STOPS[k] + 0.6
        if k == 3: im = flag_pin(reached)
        elif reached and (k + 1 < 4 and t >= STOPS[k + 1]): im = pin("done", k + 1)
        elif reached or (t >= STOPS[k] - 0.1): im = pin("active", k + 1)
        else: im = pin("todo", k + 1)
        sc = 1.0
        if k < 3 and STOPS[k] <= t < (STOPS[k + 1] if k < 3 else 99): sc += 0.08 * math.sin(t * 5)
        place(f, im, x, RY, a, sc)
        lb = text_img(LABELS[k], AR, 30, CYAN if t >= STOPS[k] else GRAY)
        place(f, lb, x, RY + 72, a)
    bump = abs(math.sin(t * 12)) * 3 if any(STOPS[k] - 0.1 < t < STOPS[k] + 0.8 for k in range(4)) else 0
    place(f, van(0.62), vx, RY - 68 - bump, a)
    place(f, text_img("طلبك: موظف مبيعات ذكي", AR, 40, WHITE), CX, 490, a * (1 - prog(t, S_TRACK + 3.0, 0.3)) if t < S1 + 0.2 else 0)

def step_tag(f, t, n, title, s0, s1):
    a = ease_out(prog(t, s0, 0.3)) * (1 - prog(t, s1 - 0.25, 0.25))
    p = pop(t, s0)
    place(f, pill(f"الخطوة {n}", 40, fill=BLUE, border=(0, 212, 255, 230), col=WHITE, font=AR_BLACK), CX + 320, 530, a * clamp(p * 1.4), 0.85 + 0.15 * p)
    place(f, text_img(title, AR_BLACK, 62, WHITE), CX - 120, 530, a * clamp(p * 1.4))

# ---------- intro between hook and step 1: parcel shrinks to route ----------
def scene_intro(f, t):
    if t < S_TRACK - 0.2 or t > S1 + 0.2: return
    a = ease_out(prog(t, S_TRACK, 0.3)) * (1 - prog(t, S1 - 0.2, 0.25))
    place(f, parcel(380), CX, 900, a, 0.9)
    brackets(f, CX, 900, 560, S_TRACK, t, out=a)
    place(f, pill("خطوة بخطوة", 46, col=CYAN), CX, 1290, a * pop(t, T("خطوة")))

# ---------- step 1: chat with NEXO on WhatsApp ----------
@lru_cache(None)
def chat_card():
    cw, ch = 900, 640
    c = rounded(cw, ch, 50, DNAVY, border=(0, 212, 255, 150)).copy(); d = ImageDraw.Draw(c); o = 40
    d.rounded_rectangle((o, o, o + cw, o + 120), 50, fill=(12, 30, 62, 255))
    d.rectangle((o, o + 70, o + cw, o + 120), fill=(12, 30, 62, 255))
    d.line((o, o + 120, o + cw, o + 120), fill=(0, 212, 255, 90), width=3)
    ax, ay = o + cw - 85, o + 60
    d.ellipse((ax - 40, ay - 40, ax + 40, ay + 40), fill=BLUE + (255,))
    tx = text_img("N", EN, 44, WHITE, rtl=False); c.alpha_composite(tx, (ax - tx.width // 2, ay - tx.height // 2 - 2))
    nm = text_img("NEXO", EN, 40, WHITE, rtl=False); c.alpha_composite(nm, (ax - 70 - nm.width + 40, ay - 22 - nm.height // 2 + 22 - 22))
    st = text_img("واتساب  07751027553", AR_REG, 26, CYAN); c.alpha_composite(st, (ax - 70 - st.width + 40, ay + 24 - st.height // 2))
    return c

def scene_step1(f, t):
    if t < S1 - 0.1 or t > S2 + 0.1: return
    step_tag(f, t, 1, "راسلنا", S1, S2)
    a = ease_out(prog(t, S1 + 0.1, 0.35)) * (1 - prog(t, S2 - 0.25, 0.25))
    place(f, chat_card(), CX, 1010, a, 0.9 + 0.1 * ease_out(prog(t, S1 + 0.1, 0.35)))
    R = CX + 450 - 30; L = CX - 450 + 30
    msgs = [(T("راسلنا", S1), "c", "هلا نيكسو، عندي محل", 840),
            (T("بكلمتين"), "c", "أبيع ملابس رجالية", 960),
            (T("تبيع.") + 0.25, "b", "هلا بيك! خلّي نبدي ✓", 1100)]
    for st, kind, txt, y in msgs:
        if t < st: continue
        p = pop(t, st)
        b = cust_bubble(txt, 40) if kind == "c" else bot_bubble(txt, 40)
        x = R - (b.width - 80) / 2 if kind == "c" else L + (b.width - 80) / 2
        place(f, b, x, y, a * clamp(p * 1.4), 0.85 + 0.15 * p)

# ---------- step 2: shop profile ----------
@lru_cache(None)
def row_card():
    return rounded(900, 170, 40, DNAVY, border=(0, 212, 255, 110), shadow=False)

@lru_cache(None)
def mini_tile(j):
    grads = [(BLUE, CYAN), (PURPLE, BLUE), (CYAN, PURPLE)]
    tl = gradient(96, 96, *grads[j]).convert("RGBA")
    m = Image.new("L", tl.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 96, 96), 20, fill=255)
    sh = shirt(64, WHITE); tl.alpha_composite(sh, (48 - 32, 48 - 32)); tl.putalpha(m)
    return tl

def scene_step2(f, t):
    if t < S2 - 0.1 or t > S3 + 0.1: return
    step_tag(f, t, 2, "نتعرّف على محلك", S2, S3)
    a = ease_out(prog(t, S2 + 0.1, 0.35)) * (1 - prog(t, S3 - 0.25, 0.25))
    rows = [(T("منتجاتك،"), "منتجاتك", 760), (T("أسئلة"), "أسئلة زبائنك", 965), (T("أسلوب"), "أسلوب كلامك", 1170)]
    for k, (st, label, y) in enumerate(rows):
        ra = a * clamp(ease_out(prog(t, S2 + 0.2 + k * 0.12, 0.35)) * 1.2)
        if ra <= 0.01: continue
        place(f, row_card(), CX, y, ra)
        lb = text_img(label, AR_BLACK, 46, WHITE if t >= st else GRAY)
        place(f, lb, CX + 410 - (lb.width - 80) / 2, y, ra)
        on = t >= st + 0.15
        p = pop(t, st + 0.15) if on else 1
        place(f, check_dot(on), CX - 395, y, ra, (0.8 + 0.2 * p) if on else 1)
        if t >= st:
            q = pop(t, st)
            if k == 0:
                for j in range(3):
                    qq = pop(t, st + j * 0.1)
                    place(f, mini_tile(j), CX - 250 + j * 112, y, ra * clamp(qq * 1.4), 0.8 + 0.2 * qq)
            elif k == 1:
                for j, txt in enumerate(["توصيل؟", "القياس؟"]):
                    qq = pop(t, st + 0.1 + j * 0.15)
                    place(f, cust_bubble(txt, 28), CX - 230 + j * 170, y, ra * clamp(qq * 1.4), 0.8 + 0.2 * qq)
            else:
                place(f, bot_bubble("هلا عيوني، تدلل", 30), CX - 160, y, ra * clamp(q * 1.4), 0.8 + 0.2 * q)

# ---------- step 3: setup bot + test + optional website ----------
@lru_cache(None)
def platform_icon(kind, s=170):
    im = Image.new("RGBA", (s + 40, s + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im); o = 20
    g = gradient(s, s, *{"m": (BLUE, PURPLE), "i": (PURPLE, CYAN), "w": (BLUE, CYAN)}[kind]).convert("RGBA")
    m = Image.new("L", (s, s), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, s, s), 44, fill=255)
    im.paste(g, (o, o), m)
    c = o + s / 2
    if kind == "m":   # bubble with zigzag
        d.ellipse((c - 52, c - 48, c + 52, c + 44), fill=WHITE + (255,))
        d.polygon([(c - 30, c + 30), (c - 40, c + 62), (c - 5, c + 38)], fill=WHITE + (255,))
        d.line([(c - 32, c + 8), (c - 10, c - 14), (c + 8, c + 4), (c + 32, c - 18)], fill=BLUE + (255,), width=9)
    elif kind == "i":  # camera
        d.rounded_rectangle((c - 50, c - 50, c + 50, c + 50), 28, outline=WHITE + (255,), width=10)
        d.ellipse((c - 24, c - 24, c + 24, c + 24), outline=WHITE + (255,), width=10)
        d.ellipse((c + 26, c - 38, c + 38, c - 26), fill=WHITE + (255,))
    else:              # phone in bubble
        d.ellipse((c - 52, c - 52, c + 52, c + 52), outline=WHITE + (255,), width=10)
        d.polygon([(c - 44, c + 30), (c - 56, c + 58), (c - 24, c + 46)], fill=WHITE + (255,))
        d.rounded_rectangle((c - 20, c - 26, c + 20, c + 26), 10, fill=WHITE + (255,))
    return im

PLAT = {k: platform_icon(k, 150) for k in "miw"}

def scene_step3(f, t):
    if t < S3 - 0.1 or t > S_DEL + 0.1: return
    step_tag(f, t, 3, "نجهّز البوت", S3, S_DEL)
    a = ease_out(prog(t, S3 + 0.1, 0.35)) * (1 - prog(t, S_SITE - 0.15, 0.3))
    if a > 0.01:
        q = ease_back(prog(t, S3 + 0.2, 0.5))
        by = 790
        place(f, bot_icon(), CX, by, a * clamp(q * 1.5), 0.42 * (0.8 + 0.2 * q))
        bot_eyes(f, CX, by, 0.42 * (0.8 + 0.2 * q), t, a * clamp(q * 1.5))
        brackets(f, CX, by, 300, S3 + 0.2, t, out=a)
        ky = 1060
        for j, (k, w) in enumerate([("m", "ماسنجر"), ("i", "وإنستغرام"), ("w", "وواتساب،")]):
            st = T(w); x = CX + 300 - j * 300
            if t < st - 0.05: continue
            p = pop(t, st - 0.05)
            lay, d = overlay(f)
            L = ease_out(prog(t, st, 0.3))
            d.line((CX, by + 110, CX + (x - CX) * L, by + 110 + (ky - 85 - by - 110) * L), fill=CYAN + (int(200 * a),), width=5)
            f.alpha_composite(lay)
            place(f, PLAT[k], x, ky, a * clamp(p * 1.4), 0.8 + 0.2 * p)
        if t > S_TEST - 0.05:
            p = pop(t, S_TEST - 0.05)
            place(f, pill("تجربة", 32, col=CYAN), CX + 400, 1215, a * clamp(p * 1.4))
            cb = cust_bubble("عدكم توصيل؟", 36)
            place(f, cb, CX + 220 - (cb.width - 80) / 2 + 40, 1215, a * clamp(p * 1.4), 0.85 + 0.15 * p)
            if t > S_TEST + 0.6:
                p2 = pop(t, S_TEST + 0.6)
                bb = bot_bubble("إي نوصل لباب البيت ✓", 36)
                place(f, bb, CX - 430 + (bb.width - 80) / 2, 1335, a * clamp(p2 * 1.4), 0.85 + 0.15 * p2)
    # optional website
    if t > S_SITE - 0.15:
        sa = ease_out(prog(t, S_SITE - 0.1, 0.35)) * (1 - prog(t, S_DEL - 0.25, 0.25))
        p = ease_back(prog(t, S_SITE - 0.1, 0.5))
        place(f, site_card(1), CX, 950, sa * clamp(p * 1.4), 0.72 * (0.85 + 0.15 * p))
        place(f, pill("+ موقع احترافي", 44, col=WHITE), CX, 1350, sa * pop(t, T("موقع")))
        place(f, pill("إذا تحتاج", 30, col=GRAY, border=(169, 184, 204, 120)), CX + 330, 700, sa * pop(t, T("إذا")))

# ---------- delivered ----------
def scene_delivered(f, t):
    if t < S_DEL - 0.1 or t > S_SEND + 0.1: return
    a = ease_out(prog(t, S_DEL, 0.35)) * (1 - prog(t, S_SEND - 0.25, 0.25))
    p = ease_back(prog(t, S_DEL + 0.1, 0.5))
    sy = 790
    place(f, shop(), CX, sy, a * clamp(p * 1.4), 0.86 * (0.8 + 0.2 * p))
    # parcel drops into the door
    k = prog(t, T("وصل") - 0.2, 0.7)
    if 0 < k < 1:
        place(f, parcel(380), CX + 120 - 0 * k, 420 + 520 * ease_out(k), a * (1 - k ** 3), 0.32 * (1 - 0.5 * k))
    if t > T("وصل"):
        q = pop(t, T("وصل"))
        place(f, pill("تم التوصيل ✓", 40, fill=BLUE, border=(0, 212, 255, 230), col=WHITE), CX - 300, 520,
              a * clamp(q * 1.4) * (1 - prog(t, T("جاهز،") - 0.2, 0.25)), 0.85 + 0.15 * q)
    if t > T("جاهز،") - 0.1:
        q = pop(t, T("جاهز،") - 0.1)
        place(f, pill("موظفك جاهز ✓", 46, fill=BLUE, border=(0, 212, 255, 230), col=WHITE, font=AR_BLACK), CX - 270, 520, a * clamp(q * 1.4), 0.85 + 0.15 * q)
    feats = [(T("بثانية،"), "يرد بثانية", 1110), (T("يعرض"), "يعرض منتجاتك", 1225), (T("ويثبّت"), "يثبّت الطلبات", 1340)]
    for st, txt, y in feats:
        if t < st - 0.1: continue
        q = pop(t, st - 0.1)
        place(f, pill(txt, 46, col=WHITE), CX, y, a * clamp(q * 1.4), 0.85 + 0.15 * q)
    if t > T("ليل") - 0.1:
        q = pop(t, T("ليل") - 0.1)
        place(f, sun(90), CX + 340, 560, a * clamp(q * 1.4))
        place(f, moon(80), CX + 430, 620, a * clamp(pop(t, T("ونهار.") - 0.1) * 1.4))
        place(f, text_img("24/7", EN, 40, CYAN, rtl=False), CX + 390, 690, a * clamp(pop(t, T("ونهار.")) * 1.4))

# ---------- send ----------
def scene_send(f, t):
    if t < S_SEND - 0.1 or t > T_OUT + 0.4: return
    out = 1 - prog(t, T_OUT - 0.2, 0.3)
    p = ease_back(prog(t, S_SEND, 0.45))
    place(f, parcel(380), CX, 560, clamp(p * 1.5) * out, 0.55 * (0.8 + 0.2 * p))
    btn = rounded(600, 130, 65, BLUE, grad=(BLUE, (0, 160, 255))).copy()
    bt = text_img("راسلنا هسه", AR, 64, WHITE); btn.alpha_composite(bt, ((btn.width - bt.width) // 2, (btn.height - bt.height) // 2))
    place(f, btn, CX, 900, clamp(pop(t, S_SEND) * 1.4) * out, 1 + 0.03 * math.sin(t * 6))
    k = t - T("ودزّ")
    if k > 0:
        pp = ease_back(prog(t, T("ودزّ"), 0.4))
        x = CX - 160 + k * 120; y = 1130 - math.sin(k * 2.0) * 50; s = 110 * (0.6 + 0.4 * pp)
        lay, d = overlay(f); al = int(255 * clamp(pp * 1.5) * out)
        pts = [(x + s, y - s * 0.3), (x - s, y - s * 0.05), (x - s * 0.35, y + s * 0.15), (x - s * 0.2, y + s * 0.7)]
        d.polygon([pts[0], pts[1], pts[2]], fill=WHITE + (al,)); d.polygon([pts[0], pts[2], pts[3]], fill=CYAN + (al,))
        for j in range(4):
            tx = x - s - 40 - j * 50; ty = y + 20 + j * 18
            d.ellipse((tx - 8, ty - 8, tx + 8, ty + 8), fill=CYAN + (int(al * (1 - j / 4)),))
        f.alpha_composite(lay)
    place(f, pill("دزّه لصاحب محل تعرفه", 50), CX, 1310, ease_out(prog(t, T("لصاحب"), 0.3)) * out)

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
    ws = [("ثلاث", True, T_OUT + 0.6), ("خطوات…", False, T_OUT + 0.8), ("وموظفك", False, T_OUT + 1.0), ("جاهز", True, T_OUT + 1.25)]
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
    r = ease_out(prog(t, T_OUT + 3.5, 0.5))
    place(f, pill("دزّه لصاحب محل تعرفه", 40, col=CYAN), CX, 1810, r)

def frame(i):
    t = i / FPS
    f = background(t)
    scene_hook(f, t); scene_intro(f, t); scene_route(f, t)
    scene_step1(f, t); scene_step2(f, t); scene_step3(f, t); scene_delivered(f, t)
    scene_send(f, t); scene_outro(f, t)
    if t < T_OUT: captions(f, t)
    return f.convert("RGB")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        for ts in sys.argv[1:]: frame(int(round(float(ts) * FPS))).save(f"p_{ts}.png")
        sys.exit()
    out = os.environ.get("OUT", "v11.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out],
                         stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait()
