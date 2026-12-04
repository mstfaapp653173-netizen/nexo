"""Image post 12 — idea 12: FAQ card (common questions about the AI sales employee, answered) |
layout: accordion list (stacked FAQ rows like an app help screen: first row expanded with a chat-style answer,
the rest show the question + a short answer line, chevrons on the left, numbered tabs on the right)."""
import os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
from render import text_img, gradient, rounded, place, NAVY, DNAVY, BLUE, CYAN, PURPLE, WHITE, GRAY, AR, AR_BLACK, AR_REG, EN, EN_SB

W, H = 1080, 1350
OUT = sys.argv[1] if len(sys.argv) > 1 else "nexo-post.jpg"

def ov():
    l = Image.new("RGBA", (W, H), (0, 0, 0, 0)); return l, ImageDraw.Draw(l)

def vis_w(img): bb = img.getchannel("A").getbbox(); return bb[2] - bb[0]

# ---------- full-bleed background: soft vertical light streaks + glow ----------
f = gradient(W, H, (5, 12, 32), (6, 18, 46), (10, 8, 38)).convert("RGBA")
l, d = ov()
for cx, cy, r, col, a in [(980, 180, 360, BLUE, 90), (80, 700, 380, PURPLE, 60), (900, 1250, 360, CYAN, 45)]:
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (a,))
f.alpha_composite(l.filter(ImageFilter.GaussianBlur(150)))
l, d = ov()
for x in range(-200, W + 200, 90):
    d.line((x, 0, x + 260, H), fill=CYAN + (10,), width=2)
random.seed(12)
for _ in range(24):
    x, y = random.uniform(0, W), random.uniform(0, H); r = random.uniform(2, 5)
    d.ellipse((x - r, y - r, x + r, y + r), fill=CYAN + (int(random.uniform(40, 100)),))
f.alpha_composite(l)

def chip(txt, fill, col, border=None, size=28, font=AR, h_pad=56):
    tx = text_img(txt, font, size, col)
    c = rounded(tx.width - 80 + h_pad, size + 36, (size + 36) // 2, fill, border=border, shadow=False).copy()
    c.alpha_composite(tx, ((c.width - tx.width) // 2, (c.height - tx.height) // 2)); return c

# ---------- header ----------
place(f, text_img("NEXO", EN, 42, WHITE, rtl=False), 112, 74)
hc = chip("أسئلة وأجوبة", DNAVY, CYAN, border=(0, 212, 255, 200))
place(f, hc, W - 64 - vis_w(hc) / 2, 74)
place(f, text_img("تسأل عن موظف المبيعات الذكي؟", AR_BLACK, 56, WHITE), W / 2, 175)
place(f, text_img("هاي أكثر الأسئلة تجينا", AR_BLACK, 76, CYAN, glow=12), W / 2, 268)

# ---------- accordion ----------
X0, X1 = 60, W - 60
RW = X1 - X0
FAQ = [("يحچي ويا زبائني بأسلوب محلي؟", "إي، نجهّزه على أسلوب كلامك ويرد على زبائنك بنفس روحك"),
       ("على أي منصات يشتغل؟", "ماسنجر، إنستغرام، وواتساب"),
       ("يعرض منتجاتي ويثبّت الطلب؟", "إي، يعرض منتجاتك ويثبّت الطلب ويّا الزبون"),
       ("لازم أفهم بالتقنية؟", "لا، إحنا نجهّزه ونجرّبه ويّاك قبل لا يشتغل"),
       ("يرد بالليل والعطل؟", "إي، يرد بثانية ليل ونهار 24/7")]

def row_shell(h, active):
    fill = (10, 32, 72) if active else (8, 22, 48)
    border = (0, 212, 255, 220) if active else (0, 212, 255, 70)
    return rounded(RW, h, 34, fill, border=border, shadow=active).copy()

def num_tab(n, active):
    s = 64; im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    dd.ellipse((0, 0, s - 1, s - 1), fill=(BLUE if active else (16, 40, 80)) + (255,), outline=CYAN + (200,), width=3)
    tx = text_img(str(n), EN, 30, WHITE, rtl=False); im.alpha_composite(tx, (s // 2 - tx.width // 2, s // 2 - tx.height // 2 - 1))
    return im

def chevron(c, x, y, up):
    dd = ImageDraw.Draw(c); k = 13
    pts = [(x - k, y + 6), (x, y - 7), (x + k, y + 6)] if up else [(x - k, y - 6), (x, y + 7), (x + k, y - 6)]
    dd.line(pts, fill=CYAN + (255,), width=6, joint="curve")

y = 352
o = 40
for i, (q, a) in enumerate(FAQ):
    active = i == 0
    h = 244 if active else 122
    c = row_shell(h, active)
    # number tab (right) + question
    qy = 58 if active else 46
    c.alpha_composite(num_tab(i + 1, active), (o + RW - 30 - 64, o + qy - 32))
    qt = text_img(q, AR_BLACK, 38, WHITE)
    c.alpha_composite(qt, (o + RW - 116 - qt.width + 40, o + qy - qt.height // 2))
    chevron(c, o + 50, o + qy, active)
    if active:
        # expanded answer as a bot bubble
        at = text_img(a, AR, 30, WHITE)
        bw = at.width - 80 + 60
        bb = rounded(bw, 74, 37, BLUE, grad=(BLUE, (0, 150, 255)), shadow=False).copy()
        bb.alpha_composite(at, ((bb.width - at.width) // 2, (bb.height - at.height) // 2))
        c.alpha_composite(bb, (o + RW - 30 - bw - 40, o + 138 - 77))
        tag = text_img("موظف المبيعات الذكي · متصل الآن", AR_REG, 24, CYAN)
        c.alpha_composite(tag, (o + RW - 36 - tag.width + 40, o + 214 - tag.height // 2))
    else:
        at = text_img(a, AR_REG, 27, GRAY)
        c.alpha_composite(at, (o + RW - 116 - at.width + 40, o + 92 - at.height // 2))
    # keep everything inside the row
    f.alpha_composite(c, (X0 - o, y - o))
    y += h + 16

# ---------- footer ----------
fy = y + 52
btn = rounded(560, 96, 48, BLUE, grad=(BLUE, (0, 170, 255))).copy()
bt = text_img("عندك سؤال ثاني؟ راسلنا", AR, 36, WHITE)
btn.alpha_composite(bt, ((btn.width - bt.width) // 2, (btn.height - bt.height) // 2))
place(f, btn, W / 2, fy)
place(f, text_img("WhatsApp  07751027553   ·   nexodeveloper.net", EN_SB, 30, GRAY, rtl=False), W / 2, fy + 80)
print("footer bottom", fy + 110)

f.convert("RGB").save(OUT, quality=93)
print("ok", OUT)
