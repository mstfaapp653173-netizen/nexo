"""Reel 10 — concept 9: أسئلة الزبائن المتكررة والبوت يجاوبها, presented as a game: "بنگو أسئلة الزبائن".
Title card (frame 0) → 3x3 bingo board of the questions every shop gets → each spoken question lights up → "repeated"
badges day and night + the owner pasting the same answer → the AI sales employee daubs every cell in a second →
reply in the shop's tone, product photos, order confirmed → BINGO! full board + confetti → free time (tea) →
send prompt → outro.
Usage: python3 ad10_bingo_faq.py [t1 t2 ...]  (preview frames) | no args -> v10.mp4 (OUT env)"""
import sys, os, math, subprocess, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter
from style_ad import (background, brackets, word_img, blurred, bot_icon, bot_eyes,
                      gradient, text_img, rounded, place, ease_out, ease_back, prog, clamp,
                      NAVY, DNAVY, BLUE, CYAN, PURPLE, WHITE, GRAY, AR, EN, EN_SB, W, H, FPS)
from render import AR_BLACK, AR_REG
from ad4_step_chat import pill, cust_bubble, bot_bubble, overlay, pop, typing
from ad3_night_story import moon, tea_glass, steam, shirt

DUR = 44.0
N = int(DUR * FPS)
CX = W // 2
TY = 1580
DIM = (110, 122, 140)

# word timings straight from the ElevenLabs alignment (voice = 35.32 s)
WT = [("هلا", 0.0), ("بيك", 0.32), ("صاحب", 0.48), ("المحل،", 0.8), ("خلّي", 1.6), ("نلعب", 1.8), ("لعبة", 2.12),
      ("صغيرة", 2.4), ("سوه.", 2.84), ("هاي", 3.44), ("لوحة", 3.6), ("بنگو،", 4.0), ("بيها", 4.72), ("الأسئلة", 4.96),
      ("اللي", 5.41), ("تجيك", 5.64), ("كل", 6.0), ("يوم", 6.28), ("على", 6.48), ("الصفحة.", 6.6), ("عدكم", 7.44),
      ("توصيل؟", 7.72), ("وين", 8.52), ("موقعكم؟", 8.72), ("شنو", 9.6), ("أوقات", 9.81), ("الدوام؟", 10.16),
      ("متوفر", 10.84), ("بلون", 11.36), ("ثاني؟", 11.6), ("شلون", 12.24), ("أطلب؟", 12.52), ("نفس", 13.36),
      ("الأسئلة", 13.6), ("كل", 14.24), ("يوم", 14.44), ("وحتى", 14.72), ("بنص", 15.32), ("الليل،", 15.6),
      ("وإنت", 16.2), ("تكتب", 16.48), ("نفس", 16.92), ("الجواب", 17.12), ("وتعيده.", 17.56), ("هسه", 18.48),
      ("شوف", 18.76), ("موظف", 19.16), ("المبيعات", 19.48), ("الذكي", 20.0), ("من", 20.4), ("نيكسو:", 20.56),
      ("يجاوب", 21.32), ("كل", 21.84), ("سؤال", 22.0), ("بثانية", 22.4), ("وبدون", 23.04), ("ملل،", 23.52),
      ("بأسلوب", 24.04), ("محلك،", 24.52), ("ويراوي", 25.24), ("الصور،", 25.6), ("ويثبّت", 26.2), ("الطلب.", 26.72),
      ("بنگو!", 27.56), ("اللوحة", 28.24), ("كلها", 28.72), ("انمسحت،", 29.0), ("وإنت", 29.72), ("فاضي", 30.04),
      ("لشغلك.", 30.36), ("دزّ", 31.2), ("هذا", 31.4), ("الفيديو", 31.6), ("لصاحب", 31.96), ("محل", 32.4),
      ("يعرف", 32.72), ("هاي", 33.12), ("الأسئلة", 33.31), ("زين،", 33.84), ("وراسلنا", 34.24), ("هسه.", 34.8)]
# display lines: lists of word counts per row, grouped per segment
LAYOUT = [[4], [2, 3], [3], [4, 4], [2], [2], [3], [3], [2], [4, 3], [4, 1], [4, 3], [4, 2], [2], [2], [2], [1],
          [3, 3], [5, 4], [2]]
ACCENT = {"صاحب", "المحل،", "نلعب", "بنگو،", "الأسئلة", "توصيل؟", "موقعكم؟", "الدوام؟", "ثاني؟", "أطلب؟", "نفس",
          "بنص", "الليل،", "الجواب", "موظف", "المبيعات", "الذكي", "نيكسو:", "بثانية", "ملل،", "محلك،", "الصور،",
          "الطلب.", "بنگو!", "انمسحت،", "فاضي", "دزّ", "لصاحب", "محل", "هسه."}
VO_END = 35.36
T_OUT = 35.55

SEGS = []   # [start, end, rows]
i = 0
for rows in LAYOUT:
    rr = []
    for n in rows:
        rr.append([(w, w in ACCENT, t) for w, t in WT[i:i + n]]); i += n
    SEGS.append([rr[0][0][2], None, rr])
assert i == len(WT)
for k, S in enumerate(SEGS):
    S[1] = (SEGS[k + 1][0] - 0.03) if k + 1 < len(SEGS) else VO_END
SEG = [(s[0], s[1]) for s in SEGS]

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

S_BOARD, S_Q, S_REP, S_COPY, S_BOT, S_ANS = SEG[2][0], SEG[4][0], SEG[9][0], SEG[10][0], SEG[11][0], SEG[12][0]
S_TONE, S_PICS, S_ORDER, S_BINGO, S_FREE, S_SEND = SEG[13][0], SEG[14][0], SEG[15][0], SEG[16][0], T("وإنت", 29), SEG[18][0]

# ---------- bingo board ----------
# cell index: row-major, index 0 = top-right (RTL reading order)
CELLS = [("عدكم", "توصيل؟"), ("وين", "موقعكم؟"), ("شنو أوقات", "الدوام؟"),
         ("القياسات", "متوفرة؟"), ("متوفر بلون", "ثاني؟"), ("عدكم", "صور؟"),
         ("شلون", "أطلب؟"), ("أكو", "ضمان؟"), ("الدفع عند", "الاستلام؟")]
SPOKEN = {0: T("عدكم"), 1: T("وين"), 2: T("شنو"), 4: T("متوفر"), 6: T("شلون")}
CW, CH, GAP = 290, 210, 22
BW, BH = 3 * CW + 2 * GAP, 3 * CH + 2 * GAP
DAUB0, DAUB_STEP = T("يجاوب") - 0.05, 0.27
ORDER = [0, 1, 2, 5, 4, 3, 6, 7, 8]
def daub_t(k): return DAUB0 + ORDER.index(k) * DAUB_STEP

@lru_cache(None)
def cell_img(k, state):
    """state 0 idle (dim), 1 lit (asked), 2 daubed (answered)"""
    l1, l2 = CELLS[k]
    if state == 2:
        c = rounded(CW, CH, 34, BLUE, grad=(BLUE, (0, 160, 255)), border=(0, 212, 255, 255), shadow=False).copy()
    elif state == 1:
        c = rounded(CW, CH, 34, (12, 32, 68), border=(0, 212, 255, 255), shadow=False).copy()
    else:
        c = rounded(CW, CH, 34, DNAVY, border=(169, 184, 204, 90), shadow=False).copy()
    o = 40; col = WHITE if state else GRAY
    rows_ = [(l1, 78, AR, 40), (l2, 138, AR_BLACK, 46)] if state < 2 else [(l1, 104, AR, 36), (l2, 158, AR_BLACK, 42)]
    for txt, yy, fnt, sz in rows_:
        tx = text_img(txt, fnt, sz, col if txt != l2 or state != 1 else CYAN)
        if tx.width - 80 > CW - 30: tx = tx.resize((int(tx.width * (CW - 30) / (tx.width - 80) * 0.98), tx.height))
        c.alpha_composite(tx, (o + CW // 2 - tx.width // 2, o + yy - tx.height // 2))
    if state == 2:
        d = ImageDraw.Draw(c)
        cx, cy = o + CW // 2, o + 40
        d.ellipse((cx - 24, cy - 24, cx + 24, cy + 24), fill=WHITE + (255,))
        d.line((cx - 12, cy + 1, cx - 3, cy + 10, cx + 13, cy - 9), fill=BLUE + (255,), width=7, joint="curve")
    return c

@lru_cache(None)
def stamp(r=118):
    im = Image.new("RGBA", (2 * r + 20, 2 * r + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((10, 10, 10 + 2 * r, 10 + 2 * r), fill=CYAN + (120,))
    return im.filter(ImageFilter.GaussianBlur(3))

def cell_pos(k, bx, by, sc):
    r, c = divmod(k, 3)
    x = bx + (BW / 2 - CW / 2 - c * (CW + GAP)) * sc
    y = by + (-BH / 2 + CH / 2 + r * (CH + GAP)) * sc
    return x, y

def board(f, t, bx, by, sc, a):
    if a <= 0.01: return
    # base plate
    plate = rounded(BW + 60, BH + 60, 56, (6, 16, 34), border=(0, 212, 255, 110))
    place(f, plate, bx, by, a, sc)
    for k in range(9):
        st = S_BOARD + 0.1 + k * 0.07
        pa = ease_back(prog(t, st, 0.35))
        if pa <= 0.01: continue
        state = 0
        if k in SPOKEN and t >= SPOKEN[k] - 0.1: state = 1
        if t >= daub_t(k): state = 2
        x, y = cell_pos(k, bx, by, sc)
        s = sc * (0.8 + 0.2 * pa)
        if state == 1 and t < S_REP:
            s *= 1 + 0.06 * ease_back(prog(t, SPOKEN[k] - 0.1, 0.3)) * (1 - prog(t, SPOKEN[k] + 0.4, 0.4))
        if state == 2:
            s *= 1 + 0.08 * math.sin(math.pi * prog(t, daub_t(k), 0.3))
        place(f, cell_img(k, state), x, y, a * clamp(pa * 1.4), s)
        # dauber splash
        if state == 2 and t < daub_t(k) + 0.45:
            q = prog(t, daub_t(k), 0.45)
            place(f, stamp(), x, y, a * (1 - q), sc * (0.5 + 0.9 * q))
        # repeated badge
        if S_REP <= t < S_BOT - 0.2 and state < 2:
            rp = pop(t, S_REP + 0.05 + k * 0.06)
            blink = 0.75 + 0.25 * math.sin(t * 7 + k)
            place(f, rep_badge(), x - CW * sc * 0.28, y - CH * sc * 0.5, a * clamp(rp * 1.4) * blink, sc * (0.8 + 0.2 * rp))

@lru_cache(None)
def rep_badge():
    return pill("مكرر", 26, border=(255, 120, 140, 220), fill=(70, 24, 40), col=(255, 190, 200))

@lru_cache(None)
def mini_board(s=300):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    g = s // 3; m = 12
    for k in range(9):
        r, c = divmod(k, 3)
        filled = k in (0, 4, 8)
        d.rounded_rectangle((c * g + m // 2, r * g + m // 2, (c + 1) * g - m // 2, (r + 1) * g - m // 2), 16,
                            fill=(BLUE if filled else DNAVY) + (255,), outline=(CYAN if filled else GRAY) + (255,), width=5)
        if filled:
            cx, cy = c * g + g // 2, r * g + g // 2
            d.line((cx - 20, cy, cx - 6, cy + 16, cx + 22, cy - 16), fill=WHITE + (255,), width=10, joint="curve")
        else:
            q = text_img("؟", AR_BLACK, 52, GRAY)
            im.alpha_composite(q, (c * g + g // 2 - q.width // 2, r * g + g // 2 - q.height // 2 - 4))
    return im

# ---------- hook / title card (frame 0) ----------
def scene_hook(f, t):
    if t > S_BOARD + 0.1: return
    out = 1 - prog(t, S_BOARD - 0.3, 0.3)
    place(f, pill("لعبة صغيرة لصاحب المحل", 42, col=CYAN), CX, 250, out)
    place(f, text_img("بنگو", AR_BLACK, 210, CYAN, glow=14), CX, 450, out)
    place(f, text_img("أسئلة الزبائن", AR_BLACK, 112, WHITE), CX, 640, out)
    wob = math.sin(t * 2.0) * 2.5
    mb = mini_board(420).rotate(wob, resample=Image.BICUBIC, expand=True)
    place(f, mb, CX, 1030, out)
    brackets(f, CX, 1030, 600, -1.0, t, out=out)
    # floating question chips (already visible on frame 0)
    for k, (txt, x, y) in enumerate([("عدكم توصيل؟", CX + 300, 790), ("شلون أطلب؟", CX - 310, 1300), ("وين موقعكم؟", CX + 290, 1290)]):
        fl = math.sin(t * 2.4 + k * 1.7) * 8
        place(f, cust_bubble(txt, 34), x, y + fl, out)

# ---------- board phase: questions + repetition ----------
def board_geom(t):
    """board centre / scale across the whole video"""
    bx, by, sc = CX, 860, 0.9
    # shrink up for the bot phase
    p = ease_out(prog(t, S_BOT - 0.2, 0.6))
    by = by + (690 - by) * p; sc = sc + (0.72 - sc) * p
    # back to centre for bingo
    q = ease_out(prog(t, S_BINGO - 0.15, 0.4))
    by = by + (820 - by) * q; sc = sc + (0.86 - sc) * q
    return bx, by, sc

def scene_board(f, t):
    if t < S_BOARD - 0.2 or t > S_FREE + 0.3: return
    a = ease_out(prog(t, S_BOARD - 0.15, 0.3)) * (1 - prog(t, S_FREE - 0.1, 0.35))
    bx, by, sc = board_geom(t)
    # header (before bot)
    ha = a * (1 - prog(t, S_BOT - 0.3, 0.3))
    if ha > 0.01:
        place(f, text_img("بنگو أسئلة الزبائن", AR_BLACK, 66, WHITE), CX, 400, ha)
        # day / night chip during repetition
        if t > S_REP - 0.1:
            night = ease_out(prog(t, T("بنص") - 0.1, 0.4))
            place(f, pill("الصبح", 36, col=WHITE), CX - 330, 280, ha * pop(t, S_REP) * (1 - night))
            place(f, pill("نص الليل", 36, col=CYAN), CX - 330, 280, ha * night)
            place(f, moon(70), CX - 470, 280, ha * night)
    board(f, t, bx, by, sc, a)
    # owner copy-pasting the same answer
    if S_COPY - 0.2 < t < S_BOT + 0.1:
        ca = ease_out(prog(t, S_COPY - 0.2, 0.3)) * (1 - prog(t, S_BOT - 0.25, 0.3))
        for j in range(3):
            st = S_COPY + 0.15 + j * 0.55
            if t > st:
                p = pop(t, st)
                b = cust_bubble("إي عدنا توصيل…", 32)
                place(f, b, CX - 200 + j * 30, 1240 + j * 82, ca * clamp(p * 1.4) * (0.6 + 0.2 * j), 0.85 + 0.15 * p)
        if t > S_COPY + 0.5:
            place(f, pill("نسخ ولصق…", 36, border=(255, 120, 140, 220), fill=(70, 24, 40), col=(255, 190, 200)),
                  CX + 290, 1320, ca * pop(t, S_COPY + 0.5))

# ---------- bot phase ----------
def scene_bot(f, t):
    if t < S_BOT - 0.3 or t > S_BINGO + 0.1: return
    a = ease_out(prog(t, S_BOT - 0.2, 0.4)) * (1 - prog(t, S_BINGO - 0.25, 0.25))
    q = ease_back(prog(t, S_BOT + 0.1, 0.5))
    bx, bys = CX + 330, 250
    place(f, bot_icon(), bx, bys, a * clamp(q * 1.5), 0.36 * (0.8 + 0.2 * q))
    bot_eyes(f, bx, bys, 0.36 * (0.8 + 0.2 * q), t, a * clamp(q * 1.5))
    place(f, text_img("موظف المبيعات الذكي", AR_BLACK, 50, WHITE), CX - 110, 225, a * clamp(q * 1.5))
    place(f, text_img("NEXO", EN, 38, CYAN, rtl=False), CX - 110, 292, a * clamp(q * 1.5))
    if t > T("بثانية") - 0.1:
        p = pop(t, T("بثانية") - 0.1)
        place(f, pill("بثانية", 44, col=CYAN), CX - 360, 300, a * clamp(p * 1.5) * (1 - prog(t, S_TONE - 0.2, 0.3)), 0.85 + 0.15 * p)
    # lower area: conversation in the shop's tone → photos → order
    la = a
    if t > S_TONE - 0.15:
        p = pop(t, S_TONE - 0.15)
        cb = cust_bubble("عدكم توصيل؟", 40)
        place(f, cb, CX + 470 - cb.width / 2 + 40, 1100, la * clamp(p * 1.4), 0.85 + 0.15 * p)
    if t > S_TONE + 0.25:
        p = pop(t, S_TONE + 0.25)
        bb = bot_bubble("هلا عيوني، إي نوصل لباب البيت ✓", 40)
        sc = min(1.0, 940 / (bb.width - 80))
        place(f, bb, CX - 470 + (bb.width - 80) * sc / 2, 1225, la * clamp(p * 1.4) * (1 - prog(t, S_PICS - 0.1, 0.25)), sc * (0.85 + 0.15 * p))
    if t > S_PICS - 0.1:
        pa = la * (1 - prog(t, S_ORDER - 0.1, 0.25))
        grads = [(BLUE, CYAN), (PURPLE, BLUE), (CYAN, PURPLE)]
        for j in range(3):
            p = pop(t, S_PICS - 0.1 + j * 0.12)
            place(f, photo_tile(j), CX + 230 - j * 230 - 0, 1240, pa * clamp(p * 1.4), 0.85 + 0.15 * p)
    if t > S_ORDER - 0.1:
        p = pop(t, S_ORDER - 0.1)
        place(f, bot_bubble("تم تثبيت طلبك ✓", 46), CX - 120, 1240, la * clamp(p * 1.4), 0.85 + 0.15 * p)

@lru_cache(None)
def photo_tile(j):
    grads = [(BLUE, CYAN), (PURPLE, BLUE), (CYAN, PURPLE)]
    tl = gradient(200, 160, *grads[j]).convert("RGBA")
    m = Image.new("L", tl.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 200, 160), 24, fill=255)
    sh = shirt(110, WHITE); tl.alpha_composite(sh, (100 - 55, 80 - 55))
    tl.putalpha(m)
    return tl

# ---------- bingo! ----------
CONF = [(random.Random(k).uniform(-1, 1), random.Random(k + 99).uniform(0.4, 1.0), random.Random(k + 7).choice([CYAN, WHITE, BLUE, PURPLE]),
         random.Random(k + 3).uniform(0, 6.28)) for k in range(46)]

def scene_bingo(f, t):
    if t < S_BINGO - 0.1 or t > S_SEND + 0.1: return
    a = 1 - prog(t, S_SEND - 0.3, 0.3)
    bx, by, sc = board_geom(t)
    # glowing win lines over the board (rows)
    if t < S_FREE + 0.2:
        la = ease_out(prog(t, S_BINGO + 0.05, 0.3)) * (1 - prog(t, S_FREE - 0.1, 0.3))
        lay, d = overlay(f)
        for r in range(3):
            y = by + (-BH / 2 + CH / 2 + r * (CH + GAP)) * sc
            L = (BW / 2 + 10) * sc * ease_out(prog(t, S_BINGO + 0.05 + r * 0.12, 0.3))
            d.line((CX + BW / 2 * sc, y, CX + BW / 2 * sc - 2 * L, y), fill=CYAN + (int(200 * la),), width=12)
        f.alpha_composite(lay.filter(ImageFilter.GaussianBlur(4))); f.alpha_composite(lay)
        p = ease_back(prog(t, S_BINGO, 0.4))
        lay, d = overlay(f)
        d.rounded_rectangle((CX - 420, by - 170, CX + 420, by + 170), 80, fill=NAVY + (int(200 * la * clamp(p * 1.5)),))
        f.alpha_composite(lay.filter(ImageFilter.GaussianBlur(18)))
        bg = text_img("بنگو!", AR_BLACK, 230, WHITE, glow=18).rotate(-6, resample=Image.BICUBIC, expand=True)
        place(f, bg, CX, by, la * clamp(p * 1.5), 0.6 + 0.4 * p)
        # confetti
        k0 = t - S_BINGO
        if k0 > 0:
            lay, d = overlay(f)
            for j, (vx, vy, col, ph) in enumerate(CONF):
                x = CX + vx * 520 * min(1, k0 * 1.6) + math.sin(k0 * 3 + ph) * 20
                y = by - 120 - vy * 700 * k0 + 900 * k0 * k0 * 0.55
                s = 9 + j % 3 * 3
                d.rectangle((x - s, y - s / 2, x + s, y + s / 2), fill=col + (int(255 * la * clamp(2.6 - k0)),))
            f.alpha_composite(lay)
    # free time
    if t > S_FREE - 0.15:
        q = ease_back(prog(t, S_FREE - 0.1, 0.5))
        place(f, tea_glass(), CX, 900, a * clamp(q * 1.5), 1.25 * (0.8 + 0.2 * q))
        steam(f, CX, 760, t, a * clamp(q * 1.5))
        brackets(f, CX, 880, 560, S_FREE, t, out=a)
        place(f, pill("فاضي لشغلك", 54, col=CYAN), CX, 1290, a * pop(t, T("فاضي")))
        place(f, mini_board(150), CX + 330, 560, a * pop(t, S_FREE + 0.3))

# ---------- send + outro ----------
def scene_send(f, t):
    if t < S_SEND - 0.1 or t > T_OUT + 0.4: return
    out = 1 - prog(t, T_OUT - 0.2, 0.3)
    p = ease_back(prog(t, S_SEND, 0.45))
    k = t - S_SEND
    x = CX - 140 + k * 100; y = 840 - math.sin(k * 2.0) * 60
    s = 150 * (0.6 + 0.4 * p)
    lay, d = overlay(f); al = int(255 * clamp(p * 1.5) * out)
    pts = [(x + s, y - s * 0.3), (x - s, y - s * 0.05), (x - s * 0.35, y + s * 0.15), (x - s * 0.2, y + s * 0.7)]
    d.polygon([pts[0], pts[1], pts[2]], fill=WHITE + (al,)); d.polygon([pts[0], pts[2], pts[3]], fill=CYAN + (al,))
    for j in range(4):
        tx = x - s - 40 - j * 50; ty = y + 20 + j * 18
        d.ellipse((tx - 8, ty - 8, tx + 8, ty + 8), fill=CYAN + (int(al * (1 - j / 4)),))
    f.alpha_composite(lay)
    place(f, mini_board(300), CX, 440, clamp(p * 1.5) * out)
    place(f, pill("دزّه لصاحب محل تعرفه", 50), CX, 1200, ease_out(prog(t, T("لصاحب"), 0.3)) * out)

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
    ws = [("زبونك", True, T_OUT + 0.6), ("يسأل،", False, T_OUT + 0.8), ("والجواب", False, T_OUT + 1.0), ("جاهز", True, T_OUT + 1.2),
          ("بثانية", True, T_OUT + 1.4)]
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
    # the end card holds ~8 s: a gentle send reminder appears later
    r = ease_out(prog(t, T_OUT + 3.5, 0.5))
    place(f, pill("دزّه لصاحب محل تعرفه", 40, col=CYAN), CX, 1810, r)

def frame(i):
    t = i / FPS
    f = background(t)
    scene_hook(f, t); scene_board(f, t); scene_bot(f, t); scene_bingo(f, t); scene_send(f, t); scene_outro(f, t)
    if t < T_OUT: captions(f, t)
    return f.convert("RGB")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        for ts in sys.argv[1:]: frame(int(round(float(ts) * FPS))).save(f"p_{ts}.png")
        sys.exit()
    out = os.environ.get("OUT", "v10.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out],
                         stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait()
