"""Reel 12 — fresh angle after the 10-concept rotation: "اختبار سريع: محلك يحتاج موظف مبيعات ذكي؟"
Presented as a swipeable quiz app: 3 yes/no question cards (repeated questions / night messages seen late /
busy and forgot to reply), each answered "إي" with a tap ripple, the card flies away and a score tracker fills.
Result screen "3 من 3 → محلك يحتاج موظف مبيعات ذكي" → bot reveal in brackets → feature pills (reply in a second,
answers questions, confirms orders, day and night) → optional website → send prompt → outro.
Voice sped up 1.12x (atempo); word timings = ElevenLabs alignment / 1.12.
Usage: python3 ad12_quiz.py [t1 t2 ...]  (preview frames) | no args -> v12.mp4 (OUT env)"""
import sys, os, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from functools import lru_cache
from PIL import Image, ImageDraw
from style_ad import (background, brackets, word_img, blurred, bot_icon, bot_eyes, site_card,
                      gradient, text_img, rounded, place, ease_out, ease_back, prog, clamp,
                      NAVY, DNAVY, BLUE, CYAN, PURPLE, WHITE, GRAY, AR, EN, EN_SB, W, H, FPS)
from render import AR_BLACK, AR_REG
from ad4_step_chat import pill, cust_bubble, bot_bubble, overlay, pop
from ad3_night_story import moon, shirt
from ad11_order_tracking import sun, check_dot, shop

DUR = 44.0
N = int(DUR * FPS)
CX = W // 2
TY = 1600
SPEED = 1.12

_RAW = [("هلا", 0), ("بيك!", 0.32), ("خلّي", 0.96), ("نسوي", 1.28), ("اختبار", 1.64), ("صغير", 1.92), ("لمحلك،", 2.32),
        ("ثلاث", 3.36), ("أسئلة", 3.6), ("بس،", 4.08), ("وجاوب", 4.6), ("بصراحة.", 5.04), ("السؤال", 6.0), ("الأول:", 6.4),
        ("زبائنك", 7.2), ("يسألون", 7.88), ("نفس", 8.36), ("الأسئلة", 8.56), ("كل", 9.16), ("يوم،", 9.4), ("مرة", 9.92),
        ("ورا", 10.12), ("مرة؟", 10.32), ("السؤال", 11.12), ("الثاني:", 11.52), ("تجيك", 12.32), ("رسائل", 12.68),
        ("بالليل", 13.16), ("وإنت", 13.48), ("نايم،", 13.84), ("وتشوفها", 14.36), ("الصبح", 14.827), ("متأخر؟", 15.2),
        ("السؤال", 16.16), ("الثالث:", 16.56), ("انشغلت", 17.44), ("بالمحل", 17.96), ("ونسيت", 18.56), ("ترد", 19.12),
        ("على", 19.36), ("زبون", 19.6), ("كان", 20.0), ("يريد", 20.24), ("يطلب؟", 20.48), ("إذا", 21.24), ("جاوبت", 21.52),
        ("إي", 22.0), ("ولو", 22.48), ("على", 22.84), ("سؤال", 23.12), ("واحد،", 23.36), ("فمحلك", 24.08), ("يحتاج", 24.68),
        ("موظف", 25.28), ("مبيعات", 25.56), ("ذكي", 26.16), ("من", 26.64), ("نيكسو.", 26.88), ("يرد", 27.6), ("على", 27.92),
        ("زبائنك", 28.08), ("بثانية،", 28.68), ("يجاوب", 29.4), ("الأسئلة،", 29.84), ("ويثبّت", 30.56), ("الطلب،", 31.04),
        ("ليل", 31.84), ("ونهار.", 32.08), ("وإذا", 32.76), ("تريد،", 33.04), ("نسويلك", 33.64), ("موقع", 34.24),
        ("احترافي", 34.48), ("هم.", 35.04), ("راسلنا", 35.52), ("هسه", 36.0), ("على", 36.24), ("الواتساب،", 36.44),
        ("ودزّ", 37.24), ("الفيديو", 37.52), ("لصاحب", 37.92), ("محل", 38.36), ("تعرفه.", 38.64)]
WT = [(w, round(t / SPEED, 3)) for w, t in _RAW]
LAYOUT = [[2], [2, 3], [3, 2], [2], [2, 2], [2, 3], [2], [2, 3], [3], [2], [2, 2], [2, 3], [3, 4], [2], [3, 2],
          [2, 2], [2], [2], [2], [2, 4], [2, 2], [2, 3]]
ACCENT = {"بيك!", "اختبار", "ثلاث", "أسئلة", "بصراحة.", "الأول:", "نفس", "الأسئلة", "مرة؟", "الثاني:", "بالليل",
          "نايم،", "متأخر؟", "الثالث:", "ونسيت", "يطلب؟", "إي", "واحد،", "يحتاج", "موظف", "مبيعات", "ذكي", "نيكسو.",
          "بثانية،", "الأسئلة،", "الطلب،", "ليل", "ونهار.", "موقع", "احترافي", "هسه", "الواتساب،", "ودزّ", "لصاحب", "محل"}
VO_END = 39.36 / SPEED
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

Q1 = T("السؤال"); Q2 = T("السؤال", Q1 + 1); Q3 = T("السؤال", Q2 + 1)
TAPS = [T("مرة؟"), T("متأخر؟"), T("يطلب؟")]
S_RES = T("إذا"); S_BOT = T("موظف"); S_FEAT = T("يرد"); S_SITE = T("وإذا"); S_SEND = T("راسلنا")
QSTART = [Q1, Q2, Q3]; QEND = [Q2, Q3, S_RES]

# ---------- small icons ----------
@lru_cache(None)
def qmark_card(s=360):
    """quiz card icon for the title: tilted back card + front card with a big ? and two answer chips"""
    im = Image.new("RGBA", (s + 200, s + 200), (0, 0, 0, 0)); o = 100
    back = rounded(int(s * 0.78), s, 40, (16, 40, 86), border=(0, 212, 255, 120), shadow=False).rotate(12, resample=Image.BICUBIC, expand=True)
    im.alpha_composite(back, ((im.width - back.width) // 2 + 40, (im.height - back.height) // 2))
    front = gradient(int(s * 0.78), s, BLUE, PURPLE).convert("RGBA")
    m = Image.new("L", front.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, front.width, front.height), 40, fill=255)
    front.putalpha(m)
    q = text_img("؟", AR_BLACK, int(s * 0.62), WHITE)
    front.alpha_composite(q, (front.width // 2 - q.width // 2, int(s * 0.36) - q.height // 2))
    d = ImageDraw.Draw(front); bw = int(s * 0.3); by = int(s * 0.78)
    for k, (lab, fill) in enumerate([("إي", CYAN), ("لا", (255, 255, 255))]):
        x0 = front.width - 22 - bw - k * (bw + 16)
        d.rounded_rectangle((x0, by, x0 + bw, by + 62), 31, fill=fill + (255,) if k == 0 else (255, 255, 255, 60))
        tx = text_img(lab, AR_BLACK, 34, NAVY if k == 0 else WHITE)
        front.alpha_composite(tx, (x0 + bw // 2 - tx.width // 2, by + 31 - tx.height // 2))
    fr = front.rotate(-6, resample=Image.BICUBIC, expand=True)
    im.alpha_composite(fr, ((im.width - fr.width) // 2 - 20, (im.height - fr.height) // 2))
    return im

@lru_cache(None)
def phone_mini(w=230, h=400):
    im = rounded(w, h, 40, (12, 30, 62), border=(0, 212, 255, 160), shadow=False).copy(); d = ImageDraw.Draw(im); o = 40
    d.rounded_rectangle((o + w // 2 - 40, o + 14, o + w // 2 + 40, o + 26), 6, fill=NAVY + (255,))
    for k in range(3):
        y = o + 60 + k * 100
        d.rounded_rectangle((o + 18, y, o + w - 18, y + 80), 20, fill=(26, 48, 86, 255))
        d.ellipse((o + w - 70, y + 16, o + w - 26, y + 60), fill=BLUE + (255,))
        d.rounded_rectangle((o + 30, y + 22, o + w - 90, y + 36), 7, fill=(169, 184, 204, 140))
        d.rounded_rectangle((o + 60, y + 48, o + w - 90, y + 60), 6, fill=(169, 184, 204, 80))
    return im

@lru_cache(None)
def badge_num(n):
    s = 84; im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((4, 4, s - 4, s - 4), fill=(255, 70, 90, 255), outline=NAVY + (255,), width=5)
    tx = text_img(str(n), EN, 38, WHITE, rtl=False); im.alpha_composite(tx, (s // 2 - tx.width // 2, s // 2 - tx.height // 2 - 2))
    return im

@lru_cache(None)
def answer_btn(label, state):
    """state: 'idle' | 'on' | 'dim'"""
    w, h = 340, 120
    if state == "on":
        b = rounded(w, h, 60, CYAN, grad=(CYAN, (0, 150, 255)), shadow=False).copy(); col = NAVY
    elif state == "dim":
        b = rounded(w, h, 60, (16, 26, 44), border=(90, 110, 140, 120), shadow=False).copy(); col = (110, 124, 146)
    else:
        b = rounded(w, h, 60, (16, 36, 72), border=(0, 212, 255, 200), shadow=False).copy(); col = WHITE
    txt = label + ("  ✓" if state == "on" else "")
    tx = text_img(txt, AR_BLACK, 54, col)
    b.alpha_composite(tx, ((b.width - tx.width) // 2, (b.height - tx.height) // 2 - 2))
    return b

# ---------- score tracker (top) ----------
def tracker(f, t, a):
    if a <= 0.01: return
    n_done = sum(1 for k in range(3) if t >= TAPS[k] + 0.15)
    cur = min(2, sum(1 for s in QSTART if t >= s - 0.05) - 1)
    lab = f"سؤال {cur + 1} من 3" if t < S_RES - 0.1 else "خلص الاختبار"
    place(f, pill(lab, 36, col=CYAN), CX + 250, 330, a)
    for k in range(3):
        x = CX - 360 + k * 120
        on = k < n_done
        im = check_dot(on, 36)
        sc = 1.0
        if on: sc = 0.8 + 0.2 * pop(t, TAPS[k] + 0.15)
        elif k == cur: sc = 1 + 0.07 * math.sin(t * 6)
        place(f, im, x, 330, a, sc)

# ---------- question cards ----------
CW, CH = 920, 900
CARD_Y = 900

@lru_cache(None)
def card_base(q):
    c = rounded(CW, CH, 56, (9, 24, 52), border=(0, 212, 255, 140)).copy(); o = 40
    lines = [("زبائنك يسألون نفس الأسئلة", "كل يوم؟"),
             ("تجيك رسائل بالليل", "وتشوفها الصبح متأخر؟"),
             ("انشغلت ونسيت ترد", "على زبون يريد يطلب؟")][q]
    t1 = text_img(lines[0], AR_BLACK, 56, WHITE); t2 = text_img(lines[1], AR_BLACK, 56, CYAN)
    for tx, y in ((t1, 560), (t2, 645)):
        sc = min(1.0, (CW - 60) / (tx.width - 80))
        if sc < 1: tx = tx.resize((int(tx.width * sc), int(tx.height * sc)), Image.BICUBIC)
        c.alpha_composite(tx, (o + CW // 2 - tx.width // 2, o + y - tx.height // 2))
    tag = pill(f"السؤال {q + 1}", 34, fill=BLUE, border=(0, 212, 255, 230), col=WHITE, font=AR_BLACK)
    c.alpha_composite(tag, (o + CW - 40 - tag.width + 40, o + 70 - tag.height // 2))
    d = ImageDraw.Draw(c)
    d.line((o + 60, o + 490, o + CW - 60, o + 490), fill=(0, 212, 255, 50), width=3)
    return c

def illus(c, q, lt):
    """dynamic illustration in card coords (centre x = 40+CW/2), lt = time since card start"""
    ox = 40 + CW // 2
    if q == 0:
        for k in range(3):
            p = pop(lt, 0.5 + k * 0.45)
            b = cust_bubble("عدكم توصيل؟", 40)
            x = ox + 170 - k * 120; y = 200 + k * 100
            place(c, b, x, y, clamp(p * 1.4), 0.85 + 0.15 * p)
            if lt > 0.75 + k * 0.45:
                tg = pill("مكرر", 26, fill=(60, 20, 40), border=(255, 90, 110, 220), col=(255, 160, 170))
                place(c, tg, x - (b.width - 80) / 2 - tg.width / 2 + 20, y, clamp(pop(lt, 0.75 + k * 0.45) * 1.4))
    elif q == 1:
        place(c, moon(120), ox + 300, 190, clamp(pop(lt, 0.3) * 1.4))
        lay, d = overlay(c)
        for k in range(14):
            x = 80 + (k * 137) % (CW - 80); y = 120 + (k * 71) % 300
            tw = 0.5 + 0.5 * math.sin(lt * 2.4 + k)
            d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=WHITE + (int(150 * tw),))
        c.alpha_composite(lay)
        place(c, phone_mini(), ox, 300, clamp(pop(lt, 0.15) * 1.4))
        n = min(9, max(0, int((lt - 0.6) / 0.35) + 1)) if lt > 0.6 else 0
        if n: place(c, badge_num(n), ox + 120, 120, 1, 1 + 0.12 * max(0, 1 - ((lt - 0.6) % 0.35) / 0.2))
        if lt > 2.7:
            p = pop(lt, 2.7)
            place(c, sun(80), ox - 290, 200, clamp(p * 1.4))
            place(c, pill("شفتها الصبح…", 30, col=GRAY, border=(169, 184, 204, 120)), ox - 280, 330, clamp(p * 1.4))
    else:
        place(c, shop(), ox - 200, 300, clamp(pop(lt, 0.15) * 1.4), 0.5)
        lay, d = overlay(c)
        for k in range(3):
            ph = (lt * 0.9 + k / 3) % 1
            place(c, text_img("!", EN, 60, (255, 200, 90), rtl=False), ox - 330 + k * 60, 150 - ph * 30, math.sin(ph * math.pi))
        if lt > 0.8:
            p = pop(lt, 0.8)
            cb = cust_bubble("أريد أطلب هاي القطعة", 34)
            place(c, cb, ox + 210, 220, clamp(p * 1.4), 0.85 + 0.15 * p)
        if lt > 2.0:
            p = pop(lt, 2.0)
            place(c, pill("بدون رد…", 30, col=(255, 160, 170), fill=(60, 20, 40), border=(255, 90, 110, 220)), ox + 230, 330, clamp(p * 1.4))
        if lt > 2.9:
            p = pop(lt, 2.9)
            place(c, pill("راح لغيرك", 30, col=GRAY, border=(169, 184, 204, 120)), ox + 230, 420, clamp(p * 1.4))

def card_layer(q, t):
    c = card_base(q).copy()
    illus(c, q, t - QSTART[q])
    o = 40; by = o + 790
    tap = TAPS[q]
    on = t >= tap + 0.05
    place(c, answer_btn("إي", "on" if on else "idle"), o + CW // 2 + 200, by, 1, (0.92 + 0.08 * pop(t, tap + 0.05)) if on else 1)
    place(c, answer_btn("لا", "dim" if on else "idle"), o + CW // 2 - 200, by)
    # tap ripple + finger dot
    k = t - tap
    if -0.45 < k < 0.7:
        fx = o + CW // 2 + 230; fy = by + 30
        appr = ease_out(clamp((k + 0.45) / 0.45))
        lay, d = overlay(c)
        x = fx + (1 - appr) * 160; y = fy + (1 - appr) * 140
        al = int(255 * (1 - prog(t, tap + 0.4, 0.3)))
        d.ellipse((x - 34, y - 34, x + 34, y + 34), fill=(255, 255, 255, int(al * 0.85)), outline=CYAN + (al,), width=5)
        if k > 0:
            r = 40 + k * 260
            d.ellipse((fx - r, fy - r, fx + r, fy + r), outline=CYAN + (int(255 * (1 - k / 0.7)),), width=8)
        c.alpha_composite(lay)
    return c

def scene_cards(f, t):
    for q in range(3):
        s, e = QSTART[q], QEND[q]
        if t < s - 0.1 or t > e + 0.5: continue
        p_in = ease_out(prog(t, s - 0.05, 0.4))
        out = prog(t, e - 0.2, 0.5)
        c = card_layer(q, t)
        y = CARD_Y + (1 - p_in) * 500
        x = CX + ease_out(out) * 1100 * (1 if q % 2 == 0 else -1)
        ang = -ease_out(out) * 18 * (1 if q % 2 == 0 else -1)
        a = clamp(p_in * 1.4) * (1 - out ** 3)
        if abs(ang) > 0.2: c = c.rotate(ang, resample=Image.BICUBIC, expand=True)
        place(f, c, x, y, a, 0.94 + 0.06 * p_in)
        # next card peeking behind (stack look) while card is active
        if q < 2 and out < 0.01 and p_in > 0.99:
            pass

def card_stack(f, t):
    """two ghost cards behind the active one (drawn before it)"""
    if t < Q1 - 0.1 or t > S_RES + 0.3: return
    remaining = 3 - sum(1 for k in range(3) if t >= QEND[k] - 0.2)
    a = ease_out(prog(t, Q1, 0.4)) * (1 - prog(t, S_RES - 0.2, 0.4))
    for j in range(min(2, remaining - 1)):
        g = rounded(CW - 60 * (j + 1), 120, 50, (12, 30, 64), border=(0, 212, 255, 70), shadow=False)
        place(f, g, CX, CARD_Y + CH / 2 - 20 + 34 * (j + 1), a * (0.8 - 0.25 * j))

# ---------- hook / title card (frame 0) ----------
def scene_hook(f, t):
    if t > Q1 + 0.2: return
    out = 1 - prog(t, Q1 - 0.35, 0.35)
    place(f, pill("اختبار سريع لصاحب المحل", 42, col=CYAN), CX, 250, out)
    place(f, text_img("ثلاث أسئلة", AR_BLACK, 160, WHITE), CX, 440, out)
    place(f, text_img("محلك يحتاج موظف مبيعات ذكي؟", AR_BLACK, 64, CYAN, glow=10), CX, 620, out)
    bob = math.sin(t * 2.0) * 10
    place(f, qmark_card(380), CX, 1030 + bob, out)
    brackets(f, CX, 1030, 640, -1.0, t, out=out)
    # answer hint chips
    if t > T("وجاوب") - 0.1:
        p = pop(t, T("وجاوب") - 0.1)
        place(f, pill("جاوب بصراحة", 42, col=WHITE), CX, 1420, out * clamp(p * 1.4), 0.85 + 0.15 * p)

# ---------- result ----------
def scene_result(f, t):
    if t < S_RES - 0.1 or t > S_FEAT + 0.2: return
    a = ease_out(prog(t, S_RES, 0.35)) * (1 - prog(t, S_FEAT - 0.25, 0.3))
    if a <= 0.01: return
    p = ease_back(prog(t, S_RES, 0.5))
    rc = rounded(900, 640, 56, (9, 24, 52), border=(0, 212, 255, 180))
    place(f, rc, CX, 840, a * clamp(p * 1.4), 0.9 + 0.1 * p)
    place(f, pill("النتيجة", 38, fill=BLUE, border=(0, 212, 255, 230), col=WHITE, font=AR_BLACK), CX, 590, a * clamp(p * 1.4))
    # three "إي" chips filling
    for k in range(3):
        st = S_RES + 0.25 + k * 0.22
        q = pop(t, st)
        place(f, answer_btn("إي", "on"), CX + 300 - k * 300, 720, a * clamp(q * 1.4), 0.62 * (0.8 + 0.2 * q))
    if t > T("واحد،") - 0.2:
        q = pop(t, T("واحد،") - 0.2)
        place(f, pill("ولو «إي» وحدة تكفي", 36, col=GRAY, border=(169, 184, 204, 120)), CX, 840, a * clamp(q * 1.4))
    if t > T("فمحلك") - 0.1:
        q = pop(t, T("فمحلك") - 0.1)
        place(f, text_img("محلك يحتاج", AR_BLACK, 70, WHITE), CX, 960, a * clamp(q * 1.4), 0.9 + 0.1 * q)
    if t > S_BOT - 0.1:
        q = pop(t, S_BOT - 0.1)
        place(f, text_img("موظف مبيعات ذكي", AR_BLACK, 78, CYAN, glow=10), CX, 1060, a * clamp(q * 1.4), 0.9 + 0.1 * q)
    # bot reveal above the card
    if t > T("نيكسو.") - 0.3:
        q = ease_back(prog(t, T("نيكسو.") - 0.3, 0.5))
        by = 1340
        place(f, bot_icon(), CX, by, a * clamp(q * 1.5), 0.36 * (0.8 + 0.2 * q))
        bot_eyes(f, CX, by, 0.36 * (0.8 + 0.2 * q), t, a * clamp(q * 1.5))
        brackets(f, CX, by, 250, T("نيكسو.") - 0.3, t, out=a)
        place(f, text_img("NEXO", EN, 44, WHITE, rtl=False), CX + 250, by, a * clamp(q * 1.4))

# ---------- features ----------
def scene_feat(f, t):
    if t < S_FEAT - 0.1 or t > S_SITE + 0.2: return
    a = ease_out(prog(t, S_FEAT, 0.35)) * (1 - prog(t, S_SITE - 0.25, 0.3))
    if a <= 0.01: return
    q = ease_back(prog(t, S_FEAT, 0.5)); by = 560
    place(f, bot_icon(), CX, by, a * clamp(q * 1.5), 0.42 * (0.8 + 0.2 * q))
    bot_eyes(f, CX, by, 0.42 * (0.8 + 0.2 * q), t, a * clamp(q * 1.5))
    brackets(f, CX, by, 300, S_FEAT, t, out=a)
    feats = [(T("بثانية،"), "يرد بثانية", 860, CX + 210), (T("يجاوب"), "يجاوب الأسئلة", 860, CX - 230),
             (T("ويثبّت"), "يثبّت الطلب", 1010, CX + 210), (T("ليل"), "ليل ونهار 24/7", 1010, CX - 230)]
    for st, txt, y, x in feats:
        if t < st - 0.1: continue
        p = pop(t, st - 0.1)
        place(f, pill(txt, 44, col=WHITE), x, y, a * clamp(p * 1.4), 0.85 + 0.15 * p)
    # mini chat proof
    if t > T("زبائنك", S_FEAT) - 0.1:
        p = pop(t, T("زبائنك", S_FEAT) - 0.1)
        cb = cust_bubble("عدكم توصيل؟", 36)
        place(f, cb, CX + 430 - (cb.width - 80) / 2, 1170, a * clamp(p * 1.4), 0.85 + 0.15 * p)
    if t > T("بثانية،") + 0.2:
        p = pop(t, T("بثانية،") + 0.2)
        bb = bot_bubble("إي عيوني، نوصل لباب البيت ✓", 36)
        place(f, bb, CX - 430 + (bb.width - 80) / 2, 1290, a * clamp(p * 1.4), 0.85 + 0.15 * p)
    if t > T("ليل") - 0.1:
        place(f, moon(70), CX + 330, 500, a * clamp(pop(t, T("ونهار.") - 0.1) * 1.4))
        place(f, sun(80), CX - 330, 500, a * clamp(pop(t, T("ليل") - 0.1) * 1.4))

# ---------- website ----------
def scene_site(f, t):
    if t < S_SITE - 0.1 or t > S_SEND + 0.2: return
    a = ease_out(prog(t, S_SITE, 0.35)) * (1 - prog(t, S_SEND - 0.25, 0.3))
    p = ease_back(prog(t, S_SITE, 0.5))
    place(f, pill("وإذا تريد", 38, col=GRAY, border=(169, 184, 204, 120)), CX, 420, a * clamp(p * 1.4))
    place(f, site_card(0), CX, 900, a * clamp(p * 1.4), 0.78 * (0.85 + 0.15 * p))
    if t > T("موقع") - 0.1:
        q = pop(t, T("موقع") - 0.1)
        place(f, pill("+ موقع احترافي", 50, fill=BLUE, border=(0, 212, 255, 230), col=WHITE, font=AR_BLACK), CX, 1360, a * clamp(q * 1.4), 0.85 + 0.15 * q)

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
    ws = [("جاوبت", False, T_OUT + 0.6), ("إي؟", True, T_OUT + 0.8), ("موظفك", False, T_OUT + 1.0), ("ينتظرك", True, T_OUT + 1.25)]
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
    scene_hook(f, t)
    tracker(f, t, ease_out(prog(t, Q1, 0.4)) * (1 - prog(t, S_FEAT - 0.25, 0.3)))
    card_stack(f, t); scene_cards(f, t)
    scene_result(f, t); scene_feat(f, t); scene_site(f, t)
    scene_send(f, t); scene_outro(f, t)
    if t < T_OUT: captions(f, t)
    return f.convert("RGB")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        for ts in sys.argv[1:]: frame(int(round(float(ts) * FPS))).save(f"p_{ts}.png")
        sys.exit()
    out = os.environ.get("OUT", "v12.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out],
                         stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait()
