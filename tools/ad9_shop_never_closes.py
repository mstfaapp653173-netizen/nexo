"""Reel 9 — concept 8: موقعك هو محلك اللي ما يسكّر (shop shutter goes down at 10 PM while the customer is still awake
searching → the website is a second shop that never closes → guided tour that maps shop parts to site sections:
الواجهة = home page, الرفوف = products, العنوان = map, الكاشير = WhatsApp order button → found on Google →
the AI sales employee answers → 24-hour clock over the open shop → send prompt → outro).
Usage: python3 ad9_shop_never_closes.py [t1 t2 ...]  (preview frames) | no args -> v9.mp4 (OUT env)"""
import sys, os, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter
from style_ad import (background, brackets, word_img, blurred, bot_icon, bot_eyes,
                      gradient, text_img, rounded, place, ease_out, ease_back, prog, clamp,
                      NAVY, DNAVY, BLUE, CYAN, PURPLE, WHITE, GRAY, AR, EN, EN_SB, W, H, FPS)
from render import AR_BLACK, AR_REG
from ad4_step_chat import pill, cust_bubble, bot_bubble, overlay, pop, typing
from ad3_night_story import moon, zzz, night_tint, stars, clock_face

DUR = 44.0
N = int(DUR * FPS)
CX = W // 2
TY = 1560

# phrase timings from silencedetect on the (pause-tightened) voice, ends 39.56
SEG = [(0.0, 1.34), (1.53, 4.74), (4.92, 6.73), (6.89, 8.05), (8.24, 10.18), (10.36, 12.79), (12.97, 13.55),
       (13.73, 16.11), (16.27, 16.88), (17.08, 19.25), (19.43, 19.94), (20.13, 22.69), (22.88, 23.54), (23.72, 25.86),
       (26.05, 27.85), (28.01, 28.85), (29.05, 30.00), (30.18, 33.25), (33.44, 36.24), (36.43, 39.56)]
TEXT = [["مساء الخير صاحب المحل،"], ["الساعة عشرة بالليل", "نزّلت الشتر ورحت للبيت."], ["بس زبونك بعده صاحي بالبيت،"],
        ["ويدوّر على محلك."], ["هنا يجي موقعك الاحترافي:"], ["محلك الثاني", "اللي ما يسكّر أبد."], ["الواجهة:"],
        ["اسمك وشعارك", "بشكل يفتح النفس."], ["الرفوف:"], ["كل منتجاتك", "بالصور والتفاصيل."], ["العنوان:"],
        ["خريطة توصل الزبون", "لباب محلك."], ["والكاشير:"], ["زر واتساب", "يثبّت الطلب بضغطة."],
        ["ومن يدوّر بگوگل", "على شغلتك،"], ["يلگى محلك."], ["وإذا سأل سؤال،"],
        ["موظف المبيعات الذكي من نيكسو", "يجاوبه بثانية."], ["خلي محلك مفتوح للزبائن", "أربعة وعشرين ساعة."],
        ["دزّ هذا الفيديو لصاحب محل", "تعرفه، وراسلنا هسه."]]
ACCENT = {"صاحب", "المحل،", "عشرة", "بالليل", "الشتر", "صاحي", "محلك.", "موقعك", "الاحترافي:", "الثاني", "يسكّر",
          "أبد.", "الواجهة:", "وشعارك", "الرفوف:", "منتجاتك", "بالصور", "العنوان:", "خريطة", "لباب", "والكاشير:",
          "واتساب", "بضغطة.", "بگوگل", "يلگى", "موظف", "المبيعات", "الذكي", "نيكسو", "بثانية.", "مفتوح", "وعشرين",
          "ساعة.", "دزّ", "محل", "هسه."}
VO_END = 39.56
T_OUT = 39.65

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

S_HOME, S_SITE, S_FRONT, S_SHELF, S_MAP, S_CASH = SEG[2][0], SEG[4][0], SEG[6][0], SEG[8][0], SEG[10][0], SEG[12][0]
S_GOOG, S_ASK, S_OPEN, S_SEND = SEG[14][0], SEG[16][0], SEG[18][0], SEG[19][0]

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

# ---------- storefront ----------
@lru_cache(None)
def storefront(q, lit=True):
    """q = shutter position 0..20 (0 open, 20 fully down). lit = warm-lit window when open."""
    w, h = 560, 520
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # building
    d.rounded_rectangle((30, 110, w - 30, h - 10), 26, fill=(14, 30, 60, 255), outline=WHITE + (255,), width=6)
    # awning
    for k in range(8):
        x0 = 20 + k * 65; col = CYAN if k % 2 == 0 else WHITE
        d.rectangle((x0, 60, x0 + 65, 130), fill=col + (255,))
        d.pieslice((x0, 100, x0 + 65, 160), 0, 180, fill=col + (255,))
    # sign board
    d.rounded_rectangle((150, 4, w - 150, 64), 18, fill=BLUE + (255,))
    st = text_img("محلك", AR, 36, WHITE); im.alpha_composite(st, (w // 2 - st.width // 2, 34 - st.height // 2))
    # window + door
    wx0, wy0, wx1, wy1 = 70, 190, w - 70, h - 40
    if lit:
        g = gradient(wx1 - wx0, wy1 - wy0, (0, 120, 255), (0, 212, 255)).convert("RGBA")
        m = Image.new("L", g.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, g.width, g.height), 14, fill=255)
        im.paste(g, (wx0, wy0), m)
        # shelves silhouette inside
        for r in range(3):
            yy = wy0 + 60 + r * 85
            d.line((wx0 + 20, yy + 40, wx1 - 20, yy + 40), fill=WHITE + (200,), width=5)
            for k in range(5):
                xx = wx0 + 40 + k * 78
                d.rounded_rectangle((xx, yy, xx + 46, yy + 38), 6, fill=WHITE + (150 + 20 * (k % 2),))
    else:
        d.rounded_rectangle((wx0, wy0, wx1, wy1), 14, fill=(20, 34, 60, 255))
    # shutter
    sh = int((wy1 - wy0) * q / 20)
    if sh > 0:
        d.rectangle((wx0 - 6, wy0 - 6, wx1 + 6, wy0 + sh), fill=(52, 64, 86, 255))
        for k in range(0, sh, 22):
            d.line((wx0, wy0 + k + 12, wx1, wy0 + k + 12), fill=(90, 104, 128, 255), width=5)
        d.rectangle((wx0 - 10, wy0 + sh - 8, wx1 + 10, wy0 + sh + 4), fill=(140, 152, 172, 255))
    return im

def shop_sign(open_):
    return pill("مفتوح" if open_ else "مسكّر", 44, border=(0, 212, 255, 230) if open_ else (169, 184, 204, 200),
                fill=DNAVY if open_ else (22, 32, 52), col=CYAN if open_ else GRAY)

# ---------- hook / title card (frame 0) ----------
def scene_hook(f, t):
    if t > S_HOME + 0.1: return
    out = 1 - prog(t, S_HOME - 0.35, 0.3)
    nt = ease_out(prog(t, SEG[1][0], 0.6))
    night_tint(f, nt * out); stars(f, t, nt * out)
    place(f, pill("موقعك = محلك", 44, col=CYAN), CX, 230, out)
    place(f, text_img("محلك اللي", AR_BLACK, 132, WHITE), CX, 380, out)
    place(f, text_img("ما يسكّر", AR_BLACK, 150, CYAN, glow=12), CX, 540, out)
    q = int(round(20 * ease_out(prog(t, T("نزّلت") - 0.1, 1.0))))
    sy = 1010 + math.sin(t * 2.2) * 5
    place(f, storefront(q, True), CX, sy, out, 0.95)
    brackets(f, CX, 1000, 660, -1.0, t, out=out)
    closed = t > T("نزّلت") + 0.7
    place(f, shop_sign(not closed), CX - 190, 1340, out * (pop(t, T("نزّلت") + 0.7) if closed else 1.0))
    place(f, pill("10:00 PM", 46, font=EN, rtl=False, col=CYAN), CX + 190, 1340, out * pop(t, SEG[1][0]))
    place(f, moon(130), CX + 300, 720, out * nt)

# ---------- customer awake at home, searching ----------
def scene_home(f, t):
    if t < S_HOME - 0.3 or t > S_SITE + 0.1: return
    a = ease_out(prog(t, S_HOME - 0.2, 0.4)) * (1 - prog(t, S_SITE - 0.3, 0.3))
    night_tint(f, a); stars(f, t, a)
    place(f, moon(120), CX + 330, 330, a)
    # person silhouette with phone glow
    lay, d = overlay(f); A = int(255 * a); px, py = CX + 250, 760
    d.ellipse((px - 60, py - 220, px + 60, py - 100), fill=GRAY + (A,))
    d.rounded_rectangle((px - 95, py - 85, px + 95, py + 140), 70, fill=GRAY + (A,))
    f.alpha_composite(lay)
    g = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((40, 40, 260, 260), fill=CYAN + (90,))
    place(f, g.filter(ImageFilter.GaussianBlur(40)), px - 120, py - 120, a)
    place(f, pill("صاحي 11:30 PM", 36, col=CYAN, font=AR), px, py + 230, a * pop(t, S_HOME + 0.3))
    # phone with search
    ph = rounded(440, 720, 60, DNAVY, border=(0, 212, 255, 160))
    pa = a * ease_out(prog(t, S_HOME + 0.1, 0.4))
    place(f, ph, CX - 170, 880, pa)
    sb = rounded(360, 70, 35, (14, 32, 62), border=(169, 184, 204, 140), shadow=False).copy(); sd = ImageDraw.Draw(sb)
    sd.ellipse((40 + 300, 40 + 20, 40 + 330, 40 + 50), outline=CYAN + (255,), width=5)
    sd.line((40 + 318, 40 + 46, 40 + 306, 40 + 58), fill=CYAN + (255,), width=5)
    q = "محل مفتوح هسه؟"
    n = int(len(q) * clamp((t - S_HOME - 0.4) / 1.2))
    if n:
        tx = text_img(q[:n], AR, 30, WHITE); sb.alpha_composite(tx, (40 + 285 - tx.width + 40, 40 + 35 - tx.height // 2))
    place(f, sb, CX - 170, 630, pa)
    if S_HOME + 1.6 < t < SEG[3][0] - 0.1:
        typing(f, CX - 170, 900, t, pa)
    # result: the shop is closed
    if t > SEG[3][0] - 0.1:
        p = pop(t, SEG[3][0] - 0.1)
        place(f, storefront(20, False), CX - 170, 930, pa * clamp(p * 1.5), 0.55 * (0.85 + 0.15 * p))
        place(f, shop_sign(False), CX - 170, 1130, pa * clamp(p * 1.5))
        if t > SEG[3][0] + 0.5:
            place(f, text_img("؟", AR_BLACK, 120, GRAY), CX + 40, 560, pa * pop(t, SEG[3][0] + 0.5))

# ---------- website content (tall, scrolled inside a phone) ----------
SW, SH_ = 520, 1800
SEC = {"front": (0, 470), "shelf": (470, 960), "map": (960, 1360), "cash": (1360, 1800)}
OFFS = {"intro": 0, "front": 0, "shelf": 420, "map": 760, "cash": 940}
VW, VH = 520, 860

@lru_cache(None)
def site_long():
    im = Image.new("RGBA", (SW, SH_), (9, 22, 46, 255)); d = ImageDraw.Draw(im)
    # top bar
    d.rectangle((0, 0, SW, 90), fill=(12, 30, 62, 255))
    d.ellipse((SW - 76, 18, SW - 22, 72), fill=BLUE + (255,))
    lg = text_img("م", AR_BLACK, 30, WHITE); im.alpha_composite(lg, (SW - 49 - lg.width // 2, 45 - lg.height // 2))
    nm = text_img("محلك", AR, 32, WHITE); im.alpha_composite(nm, (SW - 92 - nm.width + 40, 45 - nm.height // 2))
    for k in range(3): d.rounded_rectangle((26, 30 + k * 13, 66, 36 + k * 13), 3, fill=GRAY + (255,))
    # hero
    g = gradient(SW - 40, 340, BLUE, PURPLE).convert("RGBA")
    m = Image.new("L", g.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, g.width, g.height), 26, fill=255)
    im.paste(g, (20, 110), m)
    for txt, fnt, sz, y in [("أهلاً بيك بمحلنا", AR_REG, 30, 175), ("اسم محلك", AR_BLACK, 64, 250)]:
        tx = text_img(txt, fnt, sz, WHITE); im.alpha_composite(tx, (SW // 2 - tx.width // 2, y - tx.height // 2))
    d.rounded_rectangle((SW // 2 - 140, 330, SW // 2 + 140, 400), 35, fill=WHITE + (255,))
    bt = text_img("شوف المنتجات", AR, 30, BLUE); im.alpha_composite(bt, (SW // 2 - bt.width // 2, 365 - bt.height // 2))
    # products
    tt = text_img("منتجاتنا", AR_BLACK, 40, WHITE); im.alpha_composite(tt, (SW - 30 - tt.width + 40, 510 - tt.height // 2))
    grads = [(BLUE, CYAN), (PURPLE, BLUE), (CYAN, PURPLE), (BLUE, PURPLE)]
    for k in range(4):
        cx0 = 30 + (k % 2) * 240; cy0 = 560 + (k // 2) * 200
        tile = gradient(220, 180, *grads[k]).convert("RGBA")
        mm = Image.new("L", tile.size, 0); ImageDraw.Draw(mm).rounded_rectangle((0, 0, 220, 180), 20, fill=255)
        td = ImageDraw.Draw(tile)
        if k == 0:
            u = 13; ox, oy = 45, 20
            td.polygon([(ox + 4 * u, oy + 1 * u), (ox + 1.5 * u, oy + 2 * u), (ox + 0.2 * u, oy + 4.4 * u), (ox + 2 * u, oy + 5 * u), (ox + 2.4 * u, oy + 4.2 * u),
                        (ox + 2.4 * u, oy + 9.6 * u), (ox + 7.6 * u, oy + 9.6 * u), (ox + 7.6 * u, oy + 4.2 * u), (ox + 8 * u, oy + 5 * u), (ox + 9.8 * u, oy + 4.4 * u),
                        (ox + 8.5 * u, oy + 2 * u), (ox + 6 * u, oy + 1 * u)], fill=WHITE + (235,))
        elif k == 1:
            td.rounded_rectangle((60, 60, 160, 150), 14, fill=WHITE + (235,)); td.arc((80, 25, 140, 90), 180, 360, fill=WHITE + (235,), width=10)
        elif k == 2:
            td.ellipse((60, 30, 160, 130), outline=WHITE + (235,), width=12); td.rectangle((95, 130, 125, 160), fill=WHITE + (235,))
        else:
            td.polygon([(40, 140), (110, 40), (180, 140)], fill=WHITE + (235,)); td.ellipse((140, 40, 175, 75), fill=WHITE + (235,))
        tile.putalpha(mm); im.alpha_composite(tile, (cx0, cy0))
    for k in range(2): d.rounded_rectangle((60 + k * 60, 925, SW - 60, 941), 8, fill=(169, 184, 204, 90))
    # map
    tt = text_img("موقعنا", AR_BLACK, 40, WHITE); im.alpha_composite(tt, (SW - 30 - tt.width + 40, 1000 - tt.height // 2))
    mp = Image.new("RGBA", (SW - 60, 280), (22, 40, 72, 255)); md = ImageDraw.Draw(mp)
    for k in range(-2, 8): md.line((k * 80, 0, k * 80 + 120, 280), fill=(60, 84, 124, 255), width=14)
    for k in range(4): md.line((0, 30 + k * 75, SW, 10 + k * 75), fill=(60, 84, 124, 255), width=10)
    md.line((0, 170, SW, 120), fill=(0, 102, 255, 200), width=18)
    mm = Image.new("L", mp.size, 0); ImageDraw.Draw(mm).rounded_rectangle((0, 0, mp.width, mp.height), 22, fill=255)
    mp.putalpha(mm); im.alpha_composite(mp, (30, 1050))
    px, py = SW // 2 + 30, 1170
    d.ellipse((px - 34, py - 90, px + 34, py - 22), fill=CYAN + (255,)); d.polygon([(px - 28, py - 46), (px + 28, py - 46), (px, py)], fill=CYAN + (255,))
    d.ellipse((px - 13, py - 69, px + 13, py - 43), fill=NAVY + (255,))
    # cashier
    tt = text_img("اطلب بسهولة", AR_BLACK, 40, WHITE); im.alpha_composite(tt, (SW - 30 - tt.width + 40, 1410 - tt.height // 2))
    d.rounded_rectangle((40, 1470, SW - 40, 1570), 50, fill=BLUE + (255,))
    bt = text_img("اطلب عبر واتساب", AR, 38, WHITE); im.alpha_composite(bt, (SW // 2 + 20 - bt.width // 2, 1520 - bt.height // 2))
    d.ellipse((80, 1494, 132, 1546), outline=WHITE + (255,), width=5); d.polygon([(84, 1550), (92, 1534), (100, 1544)], fill=WHITE + (255,))
    for k in range(2): d.rounded_rectangle((80 + k * 50, 1610 + k * 36, SW - 80, 1626 + k * 36), 8, fill=(169, 184, 204, 80))
    oc = text_img("مفتوح 24/7", AR, 34, CYAN); im.alpha_composite(oc, (SW // 2 - oc.width // 2, 1730 - oc.height // 2))
    return im

PX, PY = CX, 900          # phone centre
@lru_cache(None)
def phone_frame():
    pw, ph = VW + 40, VH + 120
    return rounded(pw, ph, 66, (4, 10, 24), border=(0, 212, 255, 190))

def site_phone(f, t, a, off, hi=None, hi_a=0.0, sc=1.0):
    if a <= 0.01: return
    view = site_long().crop((0, int(off), VW, int(off) + VH))
    m = Image.new("L", view.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, VW, VH), 34, fill=255); view.putalpha(m)
    fr = phone_frame().copy(); fr.alpha_composite(view, (40 + 20, 40 + 60))
    fd = ImageDraw.Draw(fr); fd.rounded_rectangle((40 + (VW + 40) // 2 - 50, 40 + 22, 40 + (VW + 40) // 2 + 50, 40 + 36), 7, fill=(40, 54, 80, 255))
    if hi and hi_a > 0.01:
        y0, y1 = SEC[hi]; y0 = max(y0 - off, 0) + 40 + 60; y1 = min(y1 - off, VH) + 40 + 60
        lay = Image.new("RGBA", fr.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle((40 + 12, y0 + 4, 40 + VW + 28, y1 - 4), 30, outline=CYAN + (int(255 * hi_a),), width=8)
        fr.alpha_composite(lay.filter(ImageFilter.GaussianBlur(5))); fr.alpha_composite(lay)
    place(f, fr, PX, PY, a, sc)

def cur_off(t):
    keys = [(S_FRONT, "front"), (S_SHELF, "shelf"), (S_MAP, "map"), (S_CASH, "cash")]
    off = 0.0
    for st, k in keys:
        prev = off; off = prev + (OFFS[k] - prev) * ease_out(prog(t, st - 0.25, 0.6))
    return off

def cur_sec(t):
    s = None
    for st, k in [(S_FRONT, "front"), (S_SHELF, "shelf"), (S_MAP, "map"), (S_CASH, "cash")]:
        if t >= st - 0.1: s = (k, st)
    return s

@lru_cache(None)
def addr_bar(n):
    txt = "yourshop.com"[:n]
    b = rounded(600, 90, 45, (12, 30, 62), border=(0, 212, 255, 220), shadow=False).copy(); d = ImageDraw.Draw(b); o = 40
    d.rounded_rectangle((o + 34, o + 42, o + 66, o + 68), 6, fill=CYAN + (255,))
    d.arc((o + 38, o + 22, o + 62, o + 52), 180, 360, fill=CYAN + (255,), width=5)
    if txt:
        tx = text_img(txt, EN_SB, 40, WHITE, rtl=False); b.alpha_composite(tx, (o + 90 - 40, o + 45 - tx.height // 2))
    return b

LABEL = {"front": ("الواجهة", "الصفحة الرئيسية"), "shelf": ("الرفوف", "صفحة المنتجات"),
         "map": ("العنوان", "خريطة لباب محلك"), "cash": ("الكاشير", "زر الطلب")}

@lru_cache(None)
def label_card(k, idx):
    a_, b_ = LABEL[k]
    t1 = text_img(a_, AR_BLACK, 56, WHITE); t2 = text_img(b_, AR, 40, CYAN)
    eq = text_img("=", EN, 54, GRAY, rtl=False)
    w = (t1.width - 80) + (t2.width - 80) + (eq.width - 80) + 200
    c = rounded(w, 110, 55, DNAVY, border=(0, 212, 255, 200), shadow=False).copy(); o = 40
    nb = Image.new("RGBA", (76, 76), (0, 0, 0, 0)); nd = ImageDraw.Draw(nb); nd.ellipse((0, 0, 75, 75), fill=BLUE + (255,))
    nn = text_img(str(idx), EN, 40, WHITE, rtl=False); nb.alpha_composite(nn, (38 - nn.width // 2, 36 - nn.height // 2))
    x = o + w - 20 - 76; c.alpha_composite(nb, (x, o + 17))
    x -= 20 + t1.width - 40; c.alpha_composite(t1, (x, o + 55 - t1.height // 2 - 4))
    x -= eq.width - 80 + 10; c.alpha_composite(eq, (x - 40 + 0, o + 55 - eq.height // 2 - 4))
    x -= 10 + t2.width - 80; c.alpha_composite(t2, (x - 40, o + 55 - t2.height // 2))
    return c

def scene_site(f, t):
    if t < S_SITE - 0.3 or t > S_GOOG + 0.1: return
    a = ease_out(prog(t, S_SITE - 0.2, 0.4)) * (1 - prog(t, S_GOOG - 0.3, 0.3))
    # address bar typing (intro only)
    ia = 1 - prog(t, S_FRONT - 0.3, 0.3)
    if ia > 0.01:
        n = int(12 * clamp((t - S_SITE - 0.1) / 1.0))
        place(f, addr_bar(n), CX, 290, a * ia)
    pa = ease_back(prog(t, S_SITE + 0.6, 0.6))
    if pa <= 0.01: return
    sec = cur_sec(t)
    hi_a = ease_out(prog(t, sec[1], 0.3)) if sec else 0.0
    site_phone(f, t, a * clamp(pa * 1.5), cur_off(t), sec[0] if sec else None, hi_a, 0.9 + 0.1 * pa)
    # "never closes" neon sticker (intro)
    if t > SEG[5][0] - 0.1 and ia > 0.01:
        p = pop(t, SEG[5][0] - 0.1)
        st = pill("مفتوح دائماً", 50, col=CYAN).rotate(-8, resample=Image.BICUBIC, expand=True)
        place(f, st, CX + 300, 390, a * ia * clamp(p * 1.5), 0.85 + 0.15 * p)
        place(f, moon(90), CX - 330, 520, a * ia * clamp(p * 1.5))
    # section label cards
    if sec:
        k, st = sec; idx = ["front", "shelf", "map", "cash"].index(k) + 1
        p = pop(t, st - 0.05)
        place(f, label_card(k, idx), CX, 300, a * clamp(p * 1.5), 0.9 + 0.1 * p)
    # cashier: tap on the button + confirmation toast
    if t > T("بضغطة.") - 0.15:
        tp = t - (T("بضغطة.") - 0.15)
        by = PY - VH / 2 + (1520 - OFFS["cash"]) + 0
        lay, d = overlay(f)
        r = 30 + tp * 90; al = int(200 * a * clamp(1 - tp / 0.8))
        d.ellipse((CX + 60 - r, by - r, CX + 60 + r, by + r), outline=WHITE + (al,), width=6)
        d.ellipse((CX + 60 - 26, by - 26, CX + 60 + 26, by + 26), fill=WHITE + (int(170 * a * clamp(1 - tp / 1.2)),))
        f.alpha_composite(lay)
        if tp > 0.3:
            p = pop(t, T("بضغطة.") + 0.15)
            place(f, bot_bubble("تم استلام طلبك ✓", 40), CX, 1395, a * clamp(p * 1.5), 0.85 + 0.15 * p)

# ---------- Google search ----------
@lru_cache(None)
def search_bar(n):
    q = "محل قريب عليّ"
    b = rounded(820, 110, 55, WHITE, shadow=False).copy(); d = ImageDraw.Draw(b); o = 40
    d.ellipse((o + 730, o + 30, o + 772, o + 72), outline=BLUE + (255,), width=6)
    d.line((o + 762, o + 66, o + 748, o + 82), fill=BLUE + (255,), width=6)
    if n:
        tx = text_img(q[:n], AR, 44, NAVY); b.alpha_composite(tx, (o + 710 - tx.width + 40, o + 55 - tx.height // 2))
    return b

@lru_cache(None)
def result_card(mine):
    w, h = 820, 170
    c = rounded(w, h, 30, (12, 30, 62) if mine else (18, 28, 48), border=(0, 212, 255, 230) if mine else (90, 104, 128, 120)).copy()
    d = ImageDraw.Draw(c); o = 40
    if mine:
        d.ellipse((o + w - 110, o + 35, o + w - 30, o + 115), fill=BLUE + (255,))
        lg = text_img("م", AR_BLACK, 40, WHITE); c.alpha_composite(lg, (o + w - 70 - lg.width // 2, o + 75 - lg.height // 2))
        t1 = text_img("اسم محلك", AR_BLACK, 46, WHITE); c.alpha_composite(t1, (o + w - 130 - t1.width + 40, o + 58 - t1.height // 2))
        t2 = text_img("yourshop.com", EN_SB, 30, CYAN, rtl=False); c.alpha_composite(t2, (o + w - 130 - t2.width + 40, o + 112 - t2.height // 2))
        oc = pill("مفتوح 24/7", 30, col=CYAN); c.alpha_composite(oc, (o + 20 - 0, o + h // 2 - oc.height // 2))
    else:
        d.ellipse((o + w - 100, o + 45, o + w - 40, o + 105), fill=(60, 74, 100, 255))
        d.rounded_rectangle((o + 260, o + 50, o + w - 130, o + 72), 11, fill=(120, 132, 152, 140))
        d.rounded_rectangle((o + 360, o + 98, o + w - 130, o + 116), 9, fill=(120, 132, 152, 90))
    return c

def scene_google(f, t):
    if t < S_GOOG - 0.3 or t > S_ASK + 0.1: return
    a = ease_out(prog(t, S_GOOG - 0.2, 0.4)) * (1 - prog(t, S_ASK - 0.3, 0.3))
    place(f, text_img("بحث", AR_BLACK, 80, WHITE), CX, 300, a)
    n = int(13 * clamp((t - S_GOOG - 0.1) / 1.1))
    place(f, search_bar(n), CX, 470, a)
    for k in range(3):
        st = S_GOOG + 1.2 + k * 0.2
        if t > st:
            p = ease_out(prog(t, st, 0.35)); mine = (k == 0)
            sc = 1.0
            if mine and t > SEG[15][0]: sc = 1 + 0.05 * ease_back(prog(t, SEG[15][0], 0.4))
            place(f, result_card(mine), CX, 680 + k * 200 + (1 - p) * 60, a * p, sc)
    if t > SEG[15][0] + 0.1:
        p = pop(t, SEG[15][0] + 0.1)
        place(f, pill("لگاك! ✓", 48, col=CYAN), CX, 1300, a * clamp(p * 1.5), 0.85 + 0.15 * p)
    if t > S_GOOG + 1.4:
        place(f, text_img("مثال توضيحي", AR_REG, 26, (120, 135, 160)), CX, 1400, a * 0.9)

# ---------- the AI sales employee answers ----------
def scene_bot(f, t):
    if t < S_ASK - 0.3 or t > S_OPEN + 0.1: return
    a = ease_out(prog(t, S_ASK - 0.2, 0.4)) * (1 - prog(t, S_OPEN - 0.3, 0.3))
    q = ease_back(prog(t, S_ASK, 0.5))
    place(f, bot_icon(), CX, 480, a * clamp(q * 1.5), 0.5 * (0.8 + 0.2 * q))
    bot_eyes(f, CX, 480, 0.5 * (0.8 + 0.2 * q), t, a * clamp(q * 1.5))
    brackets(f, CX, 480, 360, S_ASK + 0.1, t, out=a)
    p = pop(t, S_ASK + 0.2)
    b = cust_bubble("تفتحون يوم الجمعة؟", 44)
    place(f, b, CX + 400 - b.width / 2 + 40, 800, a * clamp(p * 1.5), 0.85 + 0.15 * p)
    rt = T("يجاوبه") - 0.2
    if t < rt and t > S_ASK + 0.6: typing(f, CX - 300, 950, t, a)
    if t > rt:
        p = pop(t, rt)
        bb = bot_bubble("إي نفتح، وتگدر تطلب هسه ✓", 44)
        place(f, bb, CX - 400 + bb.width / 2 - 40, 950, a * clamp(p * 1.5), 0.85 + 0.15 * p)
    if t > T("بثانية.") - 0.1:
        p = pop(t, T("بثانية.") - 0.1)
        place(f, pill("بثانية", 56, col=CYAN), CX, 1170, a * clamp(p * 1.5), 0.85 + 0.15 * p)
    place(f, text_img("NEXO", EN, 40, WHITE, rtl=False), CX, 700, a * clamp(q * 1.5))

# ---------- open 24 hours ----------
def scene_open(f, t):
    if t < S_OPEN - 0.3 or t > S_SEND + 0.1: return
    a = ease_out(prog(t, S_OPEN - 0.2, 0.4)) * (1 - prog(t, S_SEND - 0.3, 0.3))
    hrs = 10 + (t - S_OPEN) * 7.0
    day = 0.5 + 0.5 * math.sin((hrs - 6) / 24 * 2 * math.pi - math.pi / 2)
    clock_face(f, CX, 520, 210, hrs, a * ease_out(prog(t, S_OPEN, 0.4)))
    place(f, moon(90), CX - 300, 430, a * (1 - day))
    lay, d = overlay(f); A = int(255 * a * day)
    sx, sy = CX + 300, 430
    d.ellipse((sx - 40, sy - 40, sx + 40, sy + 40), fill=WHITE + (A,))
    for k in range(8):
        an = k * math.pi / 4
        d.line((sx + 55 * math.cos(an), sy + 55 * math.sin(an), sx + 75 * math.cos(an), sy + 75 * math.sin(an)), fill=WHITE + (A,), width=8)
    f.alpha_composite(lay)
    q = ease_back(prog(t, S_OPEN + 0.2, 0.5))
    place(f, storefront(0, True), CX, 1010, a * clamp(q * 1.5), 0.62 * (0.85 + 0.15 * q))
    if t > T("مفتوح") - 0.1:
        p = pop(t, T("مفتوح") - 0.1)
        place(f, pill("مفتوح 24 ساعة", 56, col=CYAN), CX, 1330, a * clamp(p * 1.5), 0.85 + 0.15 * p)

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
    place(f, storefront(0, True), CX, 420, clamp(p * 1.5) * out, 0.42)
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
    ws = [("محلك", True, T_OUT + 0.6), ("مفتوح", False, T_OUT + 0.8), ("أونلاين،", False, T_OUT + 1.0), ("ليل", True, T_OUT + 1.2),
          ("ونهار", True, T_OUT + 1.4)]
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
    scene_hook(f, t); scene_home(f, t); scene_site(f, t); scene_google(f, t); scene_bot(f, t)
    scene_open(f, t); scene_send(f, t); scene_outro(f, t)
    if t < T_OUT: captions(f, t)
    return f.convert("RGB")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        for ts in sys.argv[1:]: frame(int(round(float(ts) * FPS))).save(f"p_{ts}.png")
        sys.exit()
    out = os.environ.get("OUT", "v9.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out],
                         stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait()
