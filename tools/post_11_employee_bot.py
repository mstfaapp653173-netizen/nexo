"""Image post 11 — idea 11: employee vs AI sales bot (teammates, no prices) | layout: big centered icon in brackets
(bot icon in cyan corner brackets at the centre, "employee alone" chips on the left, "with the bot" chips on the right,
dashed connectors into the brackets, a reassurance card underneath)."""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
from render import text_img, gradient, rounded, place, NAVY, DNAVY, BLUE, CYAN, PURPLE, WHITE, GRAY, AR, AR_BLACK, AR_REG, EN, EN_SB
from style_ad import bot_icon

W, H = 1080, 1350
OUT = sys.argv[1] if len(sys.argv) > 1 else "nexo-post.jpg"
MUTE = (130, 142, 162)

def ov():
    l = Image.new("RGBA", (W, H), (0, 0, 0, 0)); return l, ImageDraw.Draw(l)

# ---------- full-bleed background: radial glow behind the centre icon + concentric rings ----------
f = gradient(W, H, (5, 11, 30), (8, 16, 44), (12, 8, 40)).convert("RGBA")
l, d = ov()
for cx, cy, r, col, a in [(540, 650, 420, BLUE, 120), (540, 650, 220, CYAN, 60), (100, 1250, 320, PURPLE, 70), (1000, 120, 300, PURPLE, 50)]:
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (a,))
f.alpha_composite(l.filter(ImageFilter.GaussianBlur(140)))
l, d = ov()
for r in (300, 420, 560, 720):
    d.ellipse((540 - r, 650 - r, 540 + r, 650 + r), outline=CYAN + (22,), width=2)
random.seed(11)
for _ in range(26):
    x, y = random.uniform(0, W), random.uniform(0, H); r = random.uniform(2, 5)
    d.ellipse((x - r, y - r, x + r, y + r), fill=CYAN + (int(random.uniform(40, 100)),))
f.alpha_composite(l)

def chip(txt, fill, col, border=None, size=30, font=AR, h_pad=56):
    tx = text_img(txt, font, size, col)
    c = rounded(tx.width - 80 + h_pad, size + 36, (size + 36) // 2, fill, border=border, shadow=False).copy()
    c.alpha_composite(tx, ((c.width - tx.width) // 2, (c.height - tx.height) // 2)); return c

def vis_w(img): bb = img.getchannel("A").getbbox(); return bb[2] - bb[0]

# ---------- header ----------
place(f, text_img("NEXO", EN, 42, WHITE, rtl=False), 112, 74)
hc = chip("موظف مبيعات ذكي لمحلك", DNAVY, CYAN, border=(0, 212, 255, 200), size=28)
place(f, hc, W - 64 - vis_w(hc) / 2, 74)
place(f, text_img("موظفك يحتاج راحة…", AR_BLACK, 80, WHITE), W / 2, 195)
place(f, text_img("والبوت يكمّل عنه", AR_BLACK, 96, CYAN, glow=12), W / 2, 305)

# ---------- centre icon in brackets ----------
CX, CY, S = 540, 650, 360
disc = Image.new("RGBA", (S + 80, S + 80), (0, 0, 0, 0)); dd = ImageDraw.Draw(disc)
dd.ellipse((40, 40, 40 + S, 40 + S), fill=(10, 30, 70, 255), outline=(0, 212, 255, 140), width=4)
place(f, disc, CX, CY)
bot = bot_icon(); bot = bot.resize((int(bot.width * 0.5), int(bot.height * 0.5)), Image.LANCZOS)
place(f, bot, CX, CY - 6)
l, d = ov()
for sx in (-1, 1):
    ex = CX + sx * 35; ey = CY - 6 + 16
    d.ellipse((ex - 15, ey - 15, ex + 15, ey + 15), fill=CYAN + (255,))
# corner brackets
hb = 225; L = 70
for sx in (-1, 1):
    for sy in (-1, 1):
        x0, y0 = CX + sx * hb, CY + sy * hb
        d.line((x0, y0, x0 - sx * L, y0), fill=CYAN + (255,), width=8)
        d.line((x0, y0, x0, y0 - sy * L), fill=CYAN + (255,), width=8)
f.alpha_composite(l.filter(ImageFilter.GaussianBlur(6))); f.alpha_composite(l)
# online badge under the icon
ob = chip("متصل الآن · 24/7", BLUE, WHITE, border=(0, 212, 255, 230), size=28)
place(f, ob, CX, CY + 180)

# ---------- side columns ----------
LEFT = ["دوامه يخلص", "يرد وحدة وحدة", "يتعب من التكرار"]
RIGHT = ["يرد بثانية", "ويا الكل سوا", "نفس الصبر دايماً"]
YS = [600, 700, 800]
place(f, text_img("الموظف وحده", AR_BLACK, 34, MUTE), 160, 505)
place(f, text_img("ويا البوت", AR_BLACK, 38, CYAN), 920, 505)
for txt, y in zip(LEFT, YS):
    c = chip(txt, (30, 36, 50), (200, 206, 216), border=(130, 142, 162, 140), size=28, h_pad=48)
    place(f, c, 160, y)
for txt, y in zip(RIGHT, YS):
    c = chip(txt, (10, 34, 76), WHITE, border=(0, 212, 255, 220), size=28, h_pad=48)
    place(f, c, 920, y)

# ---------- reassurance card ----------
cw, ch = 940, 170
card = rounded(cw, ch, 44, (8, 22, 50), border=(0, 212, 255, 150)).copy(); o = 40
t1 = text_img("البوت يساعد موظفك… ما يعوّضه", AR_BLACK, 46, WHITE)
t2 = text_img("هو يجاوب الأسئلة المكررة، وموظفك يتفرّغ للزبون اللي گدامه", AR_REG, 28, GRAY)
card.alpha_composite(t1, (o + cw // 2 - t1.width // 2, o + 58 - t1.height // 2))
card.alpha_composite(t2, (o + cw // 2 - t2.width // 2, o + 122 - t2.height // 2))
place(f, card, W / 2, 1000)

# ---------- footer ----------
btn = rounded(500, 96, 48, BLUE, grad=(BLUE, (0, 170, 255))).copy()
bt = text_img("راسلنا وجرّب البوت بمحلك", AR, 34, WHITE)
btn.alpha_composite(bt, ((btn.width - bt.width) // 2, (btn.height - bt.height) // 2))
place(f, btn, W / 2, 1150)
place(f, text_img("WhatsApp  07751027553   ·   nexodeveloper.net", EN_SB, 30, GRAY, rtl=False), W / 2, 1238)
place(f, text_img("ماسنجر · إنستغرام · واتساب", AR_REG, 26, (130, 145, 170)), W / 2, H - 40)

f.convert("RGB").save(OUT, quality=93)
print("ok", OUT)
