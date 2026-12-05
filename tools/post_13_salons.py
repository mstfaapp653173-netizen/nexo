"""Image post 13 — idea 13: industry card: salons (hands busy with the client, the bot answers and books) |
layout: booking-app day schedule (time column + appointment slots, some marked "ثبّته البوت ✓") with an overlapping
chat panel beside it, scissors badge in the board header, feature chip row and CTA footer."""
import os, sys, random, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
from render import text_img, gradient, rounded, place, NAVY, DNAVY, BLUE, CYAN, PURPLE, WHITE, GRAY, AR, AR_BLACK, AR_REG, EN, EN_SB

W, H = 1080, 1350
OUT = sys.argv[1] if len(sys.argv) > 1 else "nexo-post.jpg"

def ov():
    l = Image.new("RGBA", (W, H), (0, 0, 0, 0)); return l, ImageDraw.Draw(l)

def vis_w(img): bb = img.getchannel("A").getbbox(); return bb[2] - bb[0]

# ---------- full-bleed background ----------
f = gradient(W, H, (6, 14, 36), (5, 11, 26), (14, 8, 40)).convert("RGBA")
l, d = ov()
for cx, cy, r, col, a in [(120, 160, 340, PURPLE, 70), (1000, 620, 380, BLUE, 80), (200, 1250, 340, CYAN, 40)]:
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (a,))
f.alpha_composite(l.filter(ImageFilter.GaussianBlur(150)))
l, d = ov()
for k in range(9):   # soft concentric arcs, full bleed
    r = 260 + k * 120
    d.ellipse((W + 80 - r, -120 - r, W + 80 + r, -120 + r), outline=CYAN + (14,), width=2)
random.seed(13)
for _ in range(22):
    x, y = random.uniform(0, W), random.uniform(0, H); r = random.uniform(2, 4.5)
    d.ellipse((x - r, y - r, x + r, y + r), fill=CYAN + (int(random.uniform(40, 100)),))
f.alpha_composite(l)

def chip(txt, fill, col, border=None, size=28, font=AR, h_pad=56):
    tx = text_img(txt, font, size, col)
    c = rounded(tx.width - 80 + h_pad, size + 36, (size + 36) // 2, fill, border=border, shadow=False).copy()
    c.alpha_composite(tx, ((c.width - tx.width) // 2, (c.height - tx.height) // 2)); return c

def scissors(s=120):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); c = s / 2
    for sg in (-1, 1):   # blades crossing
        dd.line((c - sg * s * 0.06, c + s * 0.06, c + sg * s * 0.34, c - s * 0.38), fill=WHITE + (255,), width=int(s * 0.09))
        rx, ry = c - sg * s * 0.2, c + s * 0.26
        dd.ellipse((rx - s * 0.13, ry - s * 0.13, rx + s * 0.13, ry + s * 0.13), outline=WHITE + (255,), width=int(s * 0.07))
    dd.ellipse((c - s * 0.04, c + s * 0.02, c + s * 0.04, c + s * 0.1), fill=CYAN + (255,))
    return im

# ---------- header ----------
place(f, text_img("NEXO", EN, 42, WHITE, rtl=False), 112, 74)
hc = chip("لصالونات الحلاقة والتجميل", DNAVY, CYAN, border=(0, 212, 255, 200))
place(f, hc, W - 64 - vis_w(hc) / 2, 74)
place(f, text_img("إيدك مشغولة بالزبون؟", AR_BLACK, 74, WHITE), W / 2, 185)
place(f, text_img("البوت يرد ويثبّت الحجز بدالك", AR_BLACK, 58, CYAN, glow=12), W / 2, 282)

# ---------- schedule board ----------
BX0, BY0, BW, BH = 440, 370, 580, 650
o = 40
board = rounded(BW, BH, 44, (8, 22, 50), border=(0, 212, 255, 150)).copy()
bd = ImageDraw.Draw(board)
# header bar
bd.rounded_rectangle((o, o, o + BW, o + 96), 44, fill=(12, 32, 70, 255))
bd.rectangle((o, o + 50, o + BW, o + 96), fill=(12, 32, 70, 255))
bd.line((o, o + 96, o + BW, o + 96), fill=(0, 212, 255, 90), width=3)
ht = text_img("حجوزات اليوم", AR_BLACK, 36, WHITE)
board.alpha_composite(ht, (o + BW - 30 - ht.width + 40, o + 48 - ht.height // 2))
g = gradient(70, 70, BLUE, PURPLE).convert("RGBA"); m = Image.new("L", (70, 70), 0)
ImageDraw.Draw(m).ellipse((0, 0, 69, 69), fill=255); board.paste(g, (o + 22, o + 13), m)
bd.ellipse((o + 22, o + 13, o + 91, o + 82), outline=CYAN + (255,), width=3)
board.alpha_composite(scissors(52), (o + 22 + 9, o + 13 + 9))
SLOTS = [("10:00", "قص شعر", "booked"), ("11:30", "صبغة", "bot"), ("1:00", "", "free"),
         ("3:00", "تسريحة", "bot"), ("5:00", "تنظيف بشرة", "bot")]
y = o + 128
for tm, srv, kind in SLOTS:
    rh = 86
    tt = text_img(tm, EN_SB, 26, GRAY, rtl=False)
    board.alpha_composite(tt, (o + BW - 30 - tt.width + 40, y + rh // 2 - tt.height // 2))
    bd.line((o + 24, y + rh + 8, o + BW - 24, y + rh + 8), fill=(0, 212, 255, 30), width=2)
    sx0, sx1 = o + 22, o + BW - 120
    if kind == "free":
        bd.rounded_rectangle((sx0, y + 6, sx1, y + rh - 6), 22, outline=(169, 184, 204, 110), width=3)
        ft = text_img("موعد فارغ", AR_REG, 26, GRAY)
        board.alpha_composite(ft, ((sx0 + sx1) // 2 - ft.width // 2, y + rh // 2 - ft.height // 2))
    else:
        fill = (16, 40, 84, 255) if kind == "booked" else (0, 80, 200, 255)
        bd.rounded_rectangle((sx0, y + 6, sx1, y + rh - 6), 22, fill=fill)
        bd.rounded_rectangle((sx1 - 10, y + 6, sx1, y + rh - 6), 4, fill=CYAN + (255,))
        st = text_img(srv, AR, 28, WHITE)
        board.alpha_composite(st, (sx1 - 26 - st.width + 40, y + rh // 2 - st.height // 2))
        if kind == "bot":
            tg = chip("ثبّته البوت ✓", (0, 212, 255), NAVY, size=20, font=AR, h_pad=36)
            board.alpha_composite(tg, (sx0 + 14, y + rh // 2 - tg.height // 2))
    y += rh + 16
f.alpha_composite(board, (BX0 - o, BY0 - o))


# ---------- chat panel on the left ----------
def bubble(txt, incoming, size=30, maxw=None):
    tx = text_img(txt, AR, size, WHITE)
    w = tx.width - 80 + 56; h = size + 52
    if incoming:
        b = rounded(w, h, h // 2, (26, 38, 62), border=(169, 184, 204, 140), shadow=False).copy()
    else:
        b = rounded(w, h, h // 2, BLUE, grad=(BLUE, (0, 150, 255)), shadow=False).copy()
    b.alpha_composite(tx, ((b.width - tx.width) // 2, (b.height - tx.height) // 2))
    return b

PW = 360
panel = rounded(PW, 500, 40, (9, 26, 58), border=(0, 212, 255, 200)).copy()
pd = ImageDraw.Draw(panel)
pd.ellipse((o + 26, o + 24, o + 82, o + 80), fill=BLUE + (255,))
bt = text_img("N", EN, 30, WHITE, rtl=False)
panel.alpha_composite(bt, (o + 54 - bt.width // 2, o + 52 - bt.height // 2))
nm = text_img("موظف المبيعات الذكي", AR, 24, WHITE)
panel.alpha_composite(nm, (o + 96 - 40, o + 38 - nm.height // 2))
on = text_img("متصل الآن", AR_REG, 20, CYAN)
panel.alpha_composite(on, (o + 96 - 40, o + 68 - on.height // 2))
pd.line((o + 20, o + 104, o + PW - 20, o + 104), fill=(0, 212, 255, 70), width=2)
b1 = bubble("أكو موعد العصر؟", True, 26)
panel.alpha_composite(b1, (o + PW - 18 - b1.width + 40, o + 92))
b2 = bubble("إي، الساعة 5 فارغ", False, 26)
panel.alpha_composite(b2, (o + 18 - 40, o + 182))
b3 = bubble("أثبّتلك الموعد؟", False, 26)
panel.alpha_composite(b3, (o + 18 - 40, o + 266))
b4 = bubble("إي ثبّته", True, 26)
panel.alpha_composite(b4, (o + PW - 18 - b4.width + 40, o + 356))
place(f, panel, 60 + PW / 2, BY0 + BH / 2)

# ---------- feature chips ----------
feats = ["يرد بثانية", "يجاوب عن الخدمات", "يثبّت الحجز", "ليل ونهار 24/7"]
chips = [chip(t, DNAVY, WHITE, border=(0, 212, 255, 180), size=30) for t in feats]
fy = 1080
gap = 14
tot = sum(vis_w(c) for c in chips) + gap * (len(chips) - 1)
sc = min(1.0, (W - 80) / tot)
x = W / 2 + tot * sc / 2
for c in chips:
    wv = vis_w(c) * sc
    place(f, c, x - wv / 2, fy, 1, sc)
    x -= wv + gap * sc
print("chips total", tot, "scale", sc)

# ---------- footer ----------
btn = rounded(520, 96, 48, BLUE, grad=(BLUE, (0, 170, 255))).copy()
bt = text_img("راسلنا هسه", AR, 40, WHITE)
btn.alpha_composite(bt, ((btn.width - bt.width) // 2, (btn.height - bt.height) // 2))
place(f, btn, W / 2, 1195)
place(f, text_img("WhatsApp  07751027553   ·   nexodeveloper.net", EN_SB, 30, GRAY, rtl=False), W / 2, 1290)

f.convert("RGB").save(OUT, quality=93)
print("ok", OUT)
