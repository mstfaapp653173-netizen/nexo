"""Reel 6 — concept 5: شنو الفرق بين صفحة فيسبوك وموقع؟ (souk-stall vs own-shop metaphor, 3 numbered differences
with a big counter dial, then the two halves snap together like puzzle pieces).
Usage: python3 ad6_page_vs_site.py [t1 t2 ...]  (preview frames) | no args -> v6.mp4 (OUT env)"""
import sys, os, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from functools import lru_cache
from PIL import Image, ImageDraw
from style_ad import (background, brackets, word_img, blurred, site_card, bot_icon, bot_eyes, chat_icon,
                      gradient, text_img, rounded, place, ease_out, ease_back, prog, clamp,
                      NAVY, DNAVY, BLUE, CYAN, PURPLE, WHITE, GRAY, AR, EN, EN_SB, W, H, FPS)
from render import AR_BLACK, AR_REG
from ad4_step_chat import pill, cust_bubble, bot_bubble, dot_img, overlay, pop

DUR = 44.0
N = int(DUR * FPS)
CX = W // 2
TY = 1540
DIM = (110, 122, 140)

# phrase timings from silencedetect on the voice (voice sped to 1.1x, starts at 0.0)
SEG = [(0.0, 0.57), (0.83, 2.15), (2.36, 3.32), (3.48, 4.42), (4.84, 5.38), (5.66, 6.39), (6.72, 8.78),
       (9.12, 10.33), (10.54, 12.19), (12.54, 15.70), (16.06, 16.68), (16.88, 18.26), (18.50, 19.45),
       (19.74, 20.39), (20.58, 22.13), (22.33, 24.19), (24.51, 25.19), (25.38, 28.15), (28.44, 28.93),
       (29.12, 30.22), (30.58, 33.46), (33.67, 35.42), (35.64, 36.85), (37.17, 38.85), (38.95, 40.00)]
TEXT = [["هلا بيك،"], ["عندك صفحة فيسبوك حلوة"], ["وتگول بنفسك:"], ["ليش أحتاج موقع؟"], ["سؤال حلو،"],
        ["خلّي أوضحلك."], ["الصفحة مثل بسطية", "بسوق مزدحم،"], ["الناس تمر وتشوفك،"], ["بس المنشورات", "تنزل وتضيع."],
        ["الموقع هو محلك الخاص،", "باسمك وبعنوانك."], ["أول فرق:"], ["الزبون يلگاك من گوگل،"], ["مو بس من الفيسبوك."],
        ["ثاني فرق:"], ["منتجاتك مرتبة بأقسام،"], ["والزبون يطلب بسهولة", "من موبايله."], ["ثالث فرق:"],
        ["شكل احترافي يطمّن الزبون", "ويخلّيه يثق بيك."], ["والأحلى؟"], ["الاثنين يكملون بعض:"],
        ["الصفحة ويا موظف مبيعات ذكي", "يرد بثانية،"], ["والموقع يجيب", "زبائن جدد."], ["ونيكسو تسوّيلك الاثنين."],
        ["دزّ هذا الفيديو", "لصاحب محل تعرفه،"], ["وراسلنا هسه."]]
ACCENT = {"صفحة", "فيسبوك", "موقع؟", "حلو،", "بسطية", "مزدحم،", "وتضيع.", "الموقع", "محلك", "الخاص،", "وبعنوانك.",
          "أول", "ثاني", "ثالث", "فرق:", "گوگل،", "بأقسام،", "بسهولة", "احترافي", "يثق", "والأحلى؟", "الاثنين",
          "موظف", "مبيعات", "ذكي", "بثانية،", "جدد.", "ونيكسو", "دزّ", "تعرفه،", "هسه."}
VO_END = 40.0
T_OUT = 39.05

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
    if i + 1 < len(LINE_T) and LINE_T[i + 1][0] - L[0] > 4.2: L[1] = L[0] + 4.0

def T(word, after=0.0):
    for s, e, rows in LINE_T:
        for row in rows:
            for w, a, t in row:
                if w == word and t >= after: return t
    raise KeyError(word)

S_STALL, S_SHOP = SEG[6][0], SEG[9][0]
D1, D2, D3 = SEG[10][0], SEG[13][0], SEG[16][0]
S_BOTH, S_SEND = SEG[18][0], SEG[23][0]

def captions(f, t, y=TY):
    for s, e, rows in LINE_T:
        if t < s - 0.06 or t > e or s >= T_OUT: continue
        out = 1 - prog(t, e - 0.18, 0.18)
        size = 92 if len(rows) == 1 else 82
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
def page_icon(s=300):
    """Generic social page: header bar + avatar + stacked posts (no brand logo)."""
    w, h = s, int(s * 1.25)
    c = rounded(w, h, 40, DNAVY, border=(169, 184, 204, 170)).copy(); d = ImageDraw.Draw(c); o = 40
    d.rounded_rectangle((o + 20, o + 20, o + w - 20, o + 70), 20, fill=(30, 50, 90, 255))
    d.ellipse((o + 30, o + 90, o + 100, o + 160), fill=BLUE + (255,))
    d.rounded_rectangle((o + 115, o + 105, o + w - 40, o + 125), 10, fill=(169, 184, 204, 140))
    for k in range(3):
        y = o + 185 + k * 62
        d.rounded_rectangle((o + 30, y, o + w - 30, y + 46), 14, fill=(26, 40, 70, 255))
    return c

@lru_cache(None)
def globe_icon(s=300):
    w, h = s, int(s * 1.25)
    c = rounded(w, h, 40, DNAVY, border=(0, 212, 255, 220)).copy(); d = ImageDraw.Draw(c); o = 40
    cx, cy, r = o + w / 2, o + h / 2 - 10, w * 0.32
    lw = 10
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=CYAN + (255,), width=lw)
    d.ellipse((cx - r * 0.45, cy - r, cx + r * 0.45, cy + r), outline=CYAN + (255,), width=lw)
    d.line((cx - r, cy, cx + r, cy), fill=CYAN + (255,), width=lw)
    d.arc((cx - r * 0.95, cy - r * 1.35, cx + r * 0.95, cy - r * 0.15), 30, 150, fill=CYAN + (255,), width=6)
    d.arc((cx - r * 0.95, cy + r * 0.15, cx + r * 0.95, cy + r * 1.35), 210, 330, fill=CYAN + (255,), width=6)
    return c

@lru_cache(None)
def stall():
    """Small souk stall: striped awning on poles + low table with boxes."""
    w, h = 460, 420
    im = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0)); d = ImageDraw.Draw(im); o = 40
    for k in range(6):
        col = (169, 184, 204) if k % 2 == 0 else (70, 90, 125)
        x0 = o + 20 + k * 70
        d.polygon([(x0, o + 30), (x0 + 70, o + 30), (x0 + 70, o + 100), (x0, o + 100)], fill=col + (255,))
        d.pieslice((x0, o + 70, x0 + 70, o + 130), 0, 180, fill=col + (255,))
    d.rectangle((o + 30, o + 100, o + 44, o + h), fill=(169, 184, 204, 255))
    d.rectangle((o + w - 44, o + 100, o + w - 30, o + h), fill=(169, 184, 204, 255))
    d.rectangle((o + 10, o + 280, o + w - 10, o + 310), fill=(169, 184, 204, 255))
    for k in range(4):
        x0 = o + 60 + k * 92
        d.rounded_rectangle((x0, o + 220, x0 + 70, o + 280), 8, fill=(40, 60, 95, 255), outline=(169, 184, 204, 200), width=3)
    return im

def person(d, x, y, a, col=GRAY, s=1.0):
    A = int(255 * a)
    d.ellipse((x - 22 * s, y - 92 * s, x + 22 * s, y - 48 * s), fill=col + (A,))
    d.rounded_rectangle((x - 34 * s, y - 40 * s, x + 34 * s, y + 40 * s), int(30 * s), fill=col + (A,))

@lru_cache(None)
def post_card(k):
    w, h = 300, 120
    c = rounded(w, h, 22, (26, 40, 70), border=(169, 184, 204, 110), shadow=False).copy(); d = ImageDraw.Draw(c); o = 40
    d.ellipse((o + w - 76, o + 18, o + w - 22, o + 72), fill=[BLUE, PURPLE, CYAN][k % 3] + (255,))
    d.rounded_rectangle((o + 24, o + 26, o + w - 96, o + 44), 9, fill=(169, 184, 204, 150))
    d.rounded_rectangle((o + 70, o + 60, o + w - 96, o + 76), 8, fill=(169, 184, 204, 80))
    return c

@lru_cache(None)
def addr_bar(txt="yourshop.com"):
    b = rounded(560, 84, 42, (12, 30, 62), border=(0, 212, 255, 200), shadow=False).copy(); d = ImageDraw.Draw(b); o = 40
    # lock
    d.rounded_rectangle((o + 30, o + 38, o + 62, o + 64), 6, fill=CYAN + (255,))
    d.arc((o + 34, o + 20, o + 58, o + 48), 180, 360, fill=CYAN + (255,), width=5)
    tx = text_img(txt, EN_SB, 38, WHITE, rtl=False)
    b.alpha_composite(tx, (o + 80 - 40, o + 42 - tx.height // 2))
    return b

@lru_cache(None)
def counter(n, size=230):
    """Big ring with the difference number."""
    s = size; im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((8, 8, s - 8, s - 8), fill=DNAVY + (255,), outline=CYAN + (255,), width=10)
    num = text_img(str(n), EN, int(s * 0.5), WHITE, rtl=False, glow=10)
    im.alpha_composite(num, ((s - num.width) // 2, (s - num.height) // 2 - 6))
    return im

def diff_header(f, t):
    """Top strip during the three differences: 'فرق' label + dial with number + 3 progress dots."""
    if t < D1 - 0.2 or t > S_BOTH + 0.1: return
    a = ease_out(prog(t, D1 - 0.2, 0.35)) * (1 - prog(t, S_BOTH - 0.3, 0.3))
    n = 1 if t < D2 else (2 if t < D3 else 3)
    st = [D1, D2, D3][n - 1]
    q = pop(t, st - 0.05, 0.4)
    place(f, counter(n), CX + 240, 330, a, 0.62 * (0.75 + 0.25 * q))
    place(f, text_img(["الفرق الأول", "الفرق الثاني", "الفرق الثالث"][n - 1], AR_BLACK, 74, WHITE), CX - 70, 330,
          a * clamp(q * 1.3))
    for k in range(3):
        im = dot_img("done") if k < n else dot_img("todo", k + 1)
        place(f, im, CX + 110 - k * 110, 470, a, 0.62)

# ---------- hook: page VS site ----------
def scene_hook(f, t):
    if t > S_STALL + 0.1: return
    out = 1 - prog(t, S_STALL - 0.35, 0.3)
    place(f, text_img("صفحة لو موقع؟", AR_BLACK, 124, WHITE), CX, 300, out)
    place(f, text_img("شنو الفرق؟", AR_BLACK, 100, CYAN, glow=10), CX, 450, out)
    bob = math.sin(t * 2.2) * 8
    lit_site = ease_out(prog(t, SEG[3][0], 0.4))
    place(f, page_icon(), CX + 260, 900 + bob, out, 0.95)
    place(f, globe_icon(), CX - 260, 900 - bob, out, 0.95 + 0.06 * lit_site)
    place(f, text_img("صفحة", AR, 54, WHITE), CX + 260, 1150, out)
    place(f, text_img("موقع", AR, 54, CYAN), CX - 260, 1150, out)
    vs_q = 1 + 0.06 * math.sin(t * 5)
    place(f, text_img("VS", EN, 96, WHITE, rtl=False, glow=12), CX, 900, out, vs_q)
    if t > SEG[5][0] - 0.1:
        q = pop(t, SEG[5][0] - 0.1)
        place(f, pill("خلّي أوضحلك ببساطة", 44, col=CYAN), CX, 1300, clamp(q * 1.5) * out, 0.8 + 0.2 * q)

# ---------- stall: the page ----------
def scene_stall(f, t):
    if t < S_STALL - 0.3 or t > S_SHOP + 0.1: return
    a = ease_out(prog(t, S_STALL - 0.1, 0.4)) * (1 - prog(t, S_SHOP - 0.3, 0.3))
    place(f, pill("صفحتك = بسطية بالسوق", 46, border=(169, 184, 204, 170)), CX, 330, a)
    place(f, stall(), CX, 760, a)
    # crowd walking past
    lay, d = overlay(f)
    for k in range(5):
        x = ((t - S_STALL) * 210 + k * 260) % 1400 - 160
        person(d, W - x, 1120, a * 0.85, GRAY if k % 2 else (130, 145, 170), 0.9 + 0.1 * (k % 2))
    f.alpha_composite(lay)
    # posts sliding down and fading ("تنزل وتضيع")
    st = SEG[8][0] - 0.2
    if t > st:
        for k in range(3):
            tt = t - st - k * 0.35
            if tt <= 0: continue
            y = 520 + tt * 260
            al = a * clamp(1 - (y - 520) / 700)
            place(f, post_card(k), CX + (k - 1) * 330, y, al, 0.8)
        q = pop(t, T("وتضيع.") - 0.1)
        place(f, pill("المنشور ينزل… ويضيع", 42, border=(169, 184, 204, 140), col=GRAY), CX, 1290, clamp(q * 1.5) * a)

# ---------- own shop: the website ----------
def scene_shop(f, t):
    if t < S_SHOP - 0.3 or t > D1 + 0.1: return
    a = ease_out(prog(t, S_SHOP - 0.1, 0.4)) * (1 - prog(t, D1 - 0.3, 0.3))
    place(f, pill("موقعك = محلك الخاص", 46, col=CYAN), CX, 330, a)
    q = ease_back(prog(t, S_SHOP, 0.5))
    place(f, site_card(1), CX, 860, clamp(q * 1.4) * a, 0.62 + 0.1 * q)
    brackets(f, CX, 860, 640, S_SHOP + 0.1, t, out=a)
    if t > T("باسمك") - 0.1:
        q2 = pop(t, T("باسمك") - 0.1)
        place(f, addr_bar(), CX, 1290, clamp(q2 * 1.5) * a, 0.85 + 0.15 * q2)

# ---------- difference 1: Google ----------
def scene_d1(f, t):
    if t < D1 - 0.2 or t > D2 + 0.1: return
    a = ease_out(prog(t, D1, 0.35)) * (1 - prog(t, D2 - 0.3, 0.3))
    bar = rounded(860, 110, 55, DNAVY, border=(0, 212, 255, 180), shadow=False).copy()
    qtxt = "محل ملابس ببغداد"
    nchar = int(clamp((t - D1 - 0.4) / 1.3) * len(qtxt))
    if nchar:
        tx = text_img(qtxt[:nchar], AR, 44, WHITE)
        bar.alpha_composite(tx, (bar.width - 90 - tx.width + 40, (bar.height - tx.height) // 2))
    dd = ImageDraw.Draw(bar)
    dd.ellipse((70, 38, 110, 78), outline=CYAN + (255,), width=6); dd.line((104, 72, 122, 90), fill=CYAN + (255,), width=6)
    place(f, text_img("Google", EN, 60, GRAY, rtl=False), CX, 600, a * 0.9)
    place(f, bar, CX, 710, a)
    # results: your site highlighted first
    st = T("گوگل،") - 0.1
    for k in range(3):
        q = pop(t, st + k * 0.2)
        if q <= 0.01: continue
        hi = k == 0
        r = rounded(860, 120, 26, (12, 34, 70) if hi else (20, 30, 52), border=(0, 212, 255, 230) if hi else (169, 184, 204, 70), shadow=False).copy()
        rd = ImageDraw.Draw(r); o = 40
        rd.rounded_rectangle((o + 30, o + 30, o + 400, o + 52), 11, fill=(CYAN if hi else (169, 184, 204)) + (200 if hi else 90,))
        rd.rounded_rectangle((o + 30, o + 70, o + 600, o + 88), 9, fill=(169, 184, 204, 80))
        if hi:
            tx = text_img("موقعك", AR, 40, WHITE)
            r.alpha_composite(tx, (o + 860 - 30 - tx.width + 40, o + 60 - tx.height // 2))
        place(f, r, CX, 880 + k * 150, clamp(q * 1.5) * a, 0.9 + 0.1 * q)
    if t > SEG[12][0] - 0.1:
        q = pop(t, SEG[12][0] - 0.1)
        place(f, pill("مو بس اللي يتابعك", 40, col=CYAN), CX, 1330, clamp(q * 1.5) * a, 0.8 + 0.2 * q)

# ---------- difference 2: categories + easy order ----------
CATS = ["ملابس", "أحذية", "عطور", "هدايا"]
@lru_cache(None)
def cat_tile(k):
    c = rounded(380, 150, 30, DNAVY, border=(0, 212, 255, 150), shadow=False).copy(); d = ImageDraw.Draw(c); o = 40
    g = gradient(90, 90, *[(BLUE, CYAN), (BLUE, PURPLE), (CYAN, PURPLE), (PURPLE, BLUE)][k]).convert("RGBA")
    m = Image.new("L", (90, 90), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 90, 90), 22, fill=255)
    c.paste(g, (o + 30, o + 30), m)
    tx = text_img(CATS[k], AR, 46, WHITE)
    c.alpha_composite(tx, (o + 380 - 30 - tx.width + 40, o + 75 - tx.height // 2))
    return c

def scene_d2(f, t):
    if t < D2 - 0.2 or t > D3 + 0.1: return
    a = ease_out(prog(t, D2, 0.35)) * (1 - prog(t, D3 - 0.3, 0.3))
    for k in range(4):
        q = pop(t, T("منتجاتك") + k * 0.25)
        if q <= 0.01: continue
        x = CX + (200 if k % 2 == 0 else -200); y = 690 + (k // 2) * 200
        place(f, cat_tile(k), x, y, clamp(q * 1.5) * a, 0.85 + 0.15 * q)
    st = SEG[15][0] - 0.05
    if t > st:
        q = ease_back(prog(t, st, 0.45))
        btn = rounded(520, 120, 60, BLUE, grad=(BLUE, (0, 170, 255))).copy()
        bt = text_img("اطلب هسه", AR, 56, WHITE)
        btn.alpha_composite(bt, ((btn.width - bt.width) // 2, (btn.height - bt.height) // 2))
        tap = T("بسهولة")
        press = 1 - 0.07 * math.exp(-((t - tap - 0.3) * 8) ** 2)
        place(f, btn, CX, 1150, clamp(q * 1.4) * a, (0.8 + 0.2 * q) * press)
        if t > tap + 0.3:
            q2 = pop(t, tap + 0.3)
            place(f, dot_img("done"), CX + 300, 1150, clamp(q2 * 1.5) * a, 0.8 + 0.2 * q2)

# ---------- difference 3: trust ----------
@lru_cache(None)
def shield(s=360):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); u = s / 56
    g = gradient(s, s, BLUE, CYAN).convert("RGBA")
    m = Image.new("L", (s, s), 0)
    ImageDraw.Draw(m).polygon([(28 * u, 3 * u), (49 * u, 11 * u), (47 * u, 32 * u), (28 * u, 53 * u), (9 * u, 32 * u), (7 * u, 11 * u)], fill=255)
    im.paste(g, (0, 0), m)
    d.line([(18 * u, 28 * u), (25 * u, 35 * u), (39 * u, 20 * u)], fill=WHITE + (255,), width=int(4.5 * u), joint="curve")
    return im

def scene_d3(f, t):
    if t < D3 - 0.2 or t > S_BOTH + 0.1: return
    a = ease_out(prog(t, D3, 0.35)) * (1 - prog(t, S_BOTH - 0.3, 0.3))
    q = ease_back(prog(t, D3 + 0.3, 0.5))
    pulse = 1 + 0.03 * math.sin(t * 4)
    lay, d = overlay(f)
    for k in range(3):
        rr = 240 + k * 60 + ((t * 40) % 60)
        d.ellipse((CX - rr, 870 - rr, CX + rr, 870 + rr), outline=CYAN + (int(60 * a * (1 - k / 3)),), width=4)
    f.alpha_composite(lay)
    place(f, shield(), CX, 870, clamp(q * 1.4) * a, (0.7 + 0.3 * q) * pulse)
    st = T("احترافي") - 0.1
    for k, (txt, x) in enumerate([("شكل احترافي", CX + 280), ("زبون مطمّن", CX - 280)]):
        q2 = pop(t, st + k * 0.9)
        if q2 > 0.01:
            place(f, pill(txt, 42, col=CYAN if k else WHITE), x, 600 + k * 0, clamp(q2 * 1.5) * a, 0.8 + 0.2 * q2)
    if t > T("يثق") - 0.1:
        q3 = pop(t, T("يثق") - 0.1)
        place(f, addr_bar(), CX, 1250, clamp(q3 * 1.5) * a, 0.85 + 0.15 * q3)

# ---------- both together: puzzle halves ----------
@lru_cache(None)
def half(kind):
    w, h = 400, 470
    c = rounded(w, h, 40, DNAVY, border=(0, 212, 255, 170)).copy(); o = 40
    if kind == "page":
        ic = bot_icon().resize((200, 200), Image.LANCZOS)
        c.alpha_composite(ic, (o + (w - 200) // 2, o + 40))
        t1 = text_img("صفحتك", AR_BLACK, 52, WHITE); c.alpha_composite(t1, (o + (w - t1.width) // 2, o + 260))
        t2 = text_img("+ موظف مبيعات ذكي", AR_REG, 34, CYAN); c.alpha_composite(t2, (o + (w - t2.width) // 2, o + 345))
    else:
        sc = site_card(0).resize((150, 204), Image.LANCZOS)
        c.alpha_composite(sc, (o + (w - 150) // 2, o + 20))
        t1 = text_img("موقعك", AR_BLACK, 52, WHITE); c.alpha_composite(t1, (o + (w - t1.width) // 2, o + 260))
        t2 = text_img("زبائن جدد من گوگل", AR_REG, 34, CYAN); c.alpha_composite(t2, (o + (w - t2.width) // 2, o + 345))
    return c

def scene_both(f, t):
    if t < S_BOTH - 0.2 or t > S_SEND + 0.1: return
    a = ease_out(prog(t, S_BOTH, 0.35)) * (1 - prog(t, S_SEND - 0.3, 0.3))
    join = ease_out(prog(t, SEG[19][0] + 0.3, 0.8))
    gap = 300 - 75 * join
    qa = pop(t, SEG[20][0] - 0.1); qb = pop(t, SEG[21][0] - 0.1)
    if t < SEG[20][0] - 0.1:
        qa = qb = ease_out(prog(t, S_BOTH, 0.4)) * 0.6
    place(f, half("page"), CX + gap, 840, a * max(0.45, clamp(qa)), 0.92 + 0.08 * clamp(qa))
    place(f, half("site"), CX - gap, 840, a * max(0.45, clamp(qb)), 0.92 + 0.08 * clamp(qb))
    plus = pop(t, SEG[19][0] + 0.2)
    place(f, text_img("+", EN, 120, CYAN, rtl=False, glow=10), CX, 840, clamp(plus * 1.5) * a)
    if t > SEG[22][0] - 0.1:
        q = pop(t, SEG[22][0] - 0.1)
        place(f, pill("NEXO تسوّيلك الاثنين", 50, col=WHITE, border=(0, 212, 255, 255)), CX, 1240, clamp(q * 1.5) * a, 0.8 + 0.2 * q)
    place(f, text_img("الاثنين يكملون بعض", AR_BLACK, 72, WHITE), CX, 380, a)

# ---------- send + outro ----------
def scene_send(f, t):
    if t < S_SEND - 0.1 or t > T_OUT + 0.4: return
    out = 1 - prog(t, T_OUT, 0.3)
    p = ease_back(prog(t, S_SEND, 0.45))
    k = t - S_SEND
    x = CX - 120 + k * 120; y = 880 - math.sin(k * 2.0) * 60
    s = 150 * (0.6 + 0.4 * p)
    lay, d = overlay(f); al = int(255 * clamp(p * 1.5) * out)
    pts = [(x + s, y - s * 0.3), (x - s, y - s * 0.05), (x - s * 0.35, y + s * 0.15), (x - s * 0.2, y + s * 0.7)]
    d.polygon([pts[0], pts[1], pts[2]], fill=WHITE + (al,)); d.polygon([pts[0], pts[2], pts[3]], fill=CYAN + (al,))
    for j in range(4):
        tx = x - s - 40 - j * 50; ty = y + 20 + j * 18
        d.ellipse((tx - 8, ty - 8, tx + 8, ty + 8), fill=CYAN + (int(al * (1 - j / 4)),))
    f.alpha_composite(lay)
    place(f, pill("دزّه لصاحب محل تعرفه", 50), CX, 1200, ease_out(prog(t, T("لصاحب"), 0.3)) * out)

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
    ws = [("صفحة", False, T_OUT + 0.9), ("تبيع،", True, T_OUT + 1.2), ("وموقع", False, T_OUT + 1.5), ("يجيب", False, T_OUT + 1.8), ("زبائن", True, T_OUT + 2.1)]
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
    scene_hook(f, t); scene_stall(f, t); scene_shop(f, t)
    scene_d1(f, t); scene_d2(f, t); scene_d3(f, t); diff_header(f, t)
    scene_both(f, t); scene_send(f, t); scene_outro(f, t)
    if t < T_OUT: captions(f, t)
    return f.convert("RGB")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        for ts in sys.argv[1:]: frame(int(round(float(ts) * FPS))).save(f"p_{ts}.png")
        sys.exit()
    out = os.environ.get("OUT", "v6.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out],
                         stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait()
