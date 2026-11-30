"""Image post 8 — idea 9: industry card for clothing shops | layout: chat-bubble collage (tilted customer/bot bubbles
around a central hanger + shirt in a glowing ring)."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
from render import text_img, gradient, rounded, place, NAVY, DNAVY, BLUE, CYAN, PURPLE, WHITE, GRAY, AR, AR_BLACK, AR_REG, EN, EN_SB

W, H = 1080, 1350
OUT = sys.argv[1] if len(sys.argv) > 1 else "nexo-post.jpg"
S = 3

# full-bleed background: diagonal navy->purple gradient, soft glows, faint diagonal hatch
f = gradient(W, H, (6, 14, 36), NAVY, (24, 10, 56)).convert("RGBA")
for (x, y, r, c, a) in [(540, 790, 380, BLUE, 110), (60, 250, 300, PURPLE, 70), (1040, 1180, 320, CYAN, 45)]:
    g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((x - r, y - r, x + r, y + r), fill=a)
    f.paste(Image.new("RGBA", (W, H), c + (255,)), (0, 0), g.filter(ImageFilter.GaussianBlur(140)))
l = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(l)
for k in range(-H, W, 46): d.line((k, 0, k + H, H), fill=WHITE + (7,), width=2)
f.alpha_composite(l)

# ---------- header ----------
place(f, text_img("NEXO", EN, 44, WHITE, rtl=False), 125, 78)
tag = rounded(330, 60, 30, DNAVY, border=(0, 212, 255, 200), shadow=False).copy()
tt = text_img("لأصحاب محلات الملابس", AR, 28, CYAN); tag.alpha_composite(tt, ((tag.width - tt.width) // 2, (tag.height - tt.height) // 2))
place(f, tag, W - 205, 78)

place(f, text_img("زبائنك يسألون عن", AR_BLACK, 76, WHITE), W / 2, 190)
place(f, text_img("القياس واللون؟", AR_BLACK, 96, CYAN, glow=12), W / 2, 295)
place(f, text_img("موظف المبيعات الذكي يجاوبهم بثانية، وإنت ويا زبائن المحل", AR_REG, 31, GRAY), W / 2, 390)

# ---------- centre: hanger + shirt in a ring ----------
cx, cy, R = 540, 790, 165
ring = Image.new("RGBA", (2 * R * S + 40 * S, 2 * R * S + 40 * S), (0, 0, 0, 0)); rd = ImageDraw.Draw(ring); o = 20 * S
rd.ellipse((o, o, o + 2 * R * S, o + 2 * R * S), fill=DNAVY + (255,), outline=CYAN + (255,), width=6 * S)
rd.ellipse((o + 22 * S, o + 22 * S, o + 2 * R * S - 22 * S, o + 2 * R * S - 22 * S), outline=(0, 212, 255, 70), width=2 * S)
u = 2 * R * S / 10; ox = o
# hanger
rd.arc((ox + 4.4 * u, o + 1.2 * u, ox + 5.6 * u, o + 2.4 * u), 180, 90, fill=WHITE + (255,), width=int(0.16 * u))
rd.line((ox + 5 * u, o + 2.4 * u, ox + 2.2 * u, o + 3.6 * u), fill=WHITE + (255,), width=int(0.16 * u))
rd.line((ox + 5 * u, o + 2.4 * u, ox + 7.8 * u, o + 3.6 * u), fill=WHITE + (255,), width=int(0.16 * u))
# shirt hanging below
pts = [(3.9, 3.4), (2.5, 3.9), (1.7, 5.3), (2.8, 5.8), (3.1, 5.3), (3.1, 8.5), (6.9, 8.5), (6.9, 5.3), (7.2, 5.8), (8.3, 5.3), (7.5, 3.9), (6.1, 3.4)]
pts = [(ox + x * u, o + y * u) for x, y in pts]
sh = gradient(int(2 * R * S + 40 * S), int(2 * R * S + 40 * S), BLUE, CYAN).convert("RGBA")
m = Image.new("L", sh.size, 0); ImageDraw.Draw(m).polygon(pts, fill=255)
ring.paste(sh, (0, 0), m)
rd.polygon(pts, outline=WHITE + (255,), width=int(0.08 * u))
rd.arc((ox + 3.9 * u, o + 2.8 * u, ox + 6.1 * u, o + 4.0 * u), 0, 180, fill=WHITE + (255,), width=int(0.1 * u))
ring = ring.resize((ring.width // S, ring.height // S), Image.LANCZOS)
place(f, ring, cx, cy)

# ---------- bubbles ----------
def bubble(txt, kind, size=34):
    tx = text_img(txt, AR, size, WHITE)
    w, h = tx.width - 80 + 64, size + 50
    if kind == "b":
        b = rounded(w, h, h // 2, BLUE, grad=(BLUE, (0, 160, 255))).copy()
    else:
        b = rounded(w, h, h // 2, (26, 40, 70), border=(169, 184, 204, 140)).copy()
    b.alpha_composite(tx, ((b.width - tx.width) // 2, (b.height - tx.height) // 2))
    return b

def put(img, x, y, rot):
    r = img.rotate(rot, resample=Image.BICUBIC, expand=True)
    place(f, r, x, y)

put(bubble("عدكم قياس XL؟", "c"), 250, 520, 5)
put(bubble("إي متوفر، بالأسود والأبيض", "b"), 745, 590, -4)
put(bubble("يوصل لبيتي؟", "c"), 205, 770, -5)
put(bubble("إي نوصل، وين منطقتك؟", "b", 32), 845, 815, 5)
put(bubble("عندكم موديلات جديدة؟", "c"), 290, 1000, 3)

# product mini-card (bot reply)
cw, ch = 400, 190
card = rounded(cw, ch, 30, (12, 30, 62), border=(0, 212, 255, 170)).copy(); o2 = 40
tt = text_img("هاي أحدث الموديلات", AR, 30, WHITE); card.alpha_composite(tt, (o2 + cw - 22 - tt.width + 40, o2 + 34 - tt.height // 2))
for k, (c1, c2) in enumerate([(BLUE, CYAN), (PURPLE, BLUE), (CYAN, PURPLE)]):
    g = gradient(104, 104, c1, c2).convert("RGBA")
    mm = Image.new("L", (104, 104), 0); ImageDraw.Draw(mm).rounded_rectangle((0, 0, 104, 104), 18, fill=255)
    gd = ImageDraw.Draw(g); uu = 10.4
    tee = [(3.9, 1.6), (2.4, 2.2), (1.4, 3.8), (2.6, 4.4), (3, 3.8), (3, 8.6), (7, 8.6), (7, 3.8), (7.4, 4.4), (8.6, 3.8), (7.6, 2.2), (6.1, 1.6)]
    gd.polygon([(x * uu, y * uu) for x, y in tee], fill=WHITE + (235,))
    g.putalpha(mm)
    card.alpha_composite(g, (o2 + cw - 22 - 104 - k * 126, o2 + 66))
put(card, 770, 1030, -3)

# ---------- footer ----------
fy = 1212
btn = rounded(560, 100, 50, BLUE, grad=(BLUE, (0, 170, 255))).copy()
bt = text_img("راسلنا وجرّبه على محلك", AR, 40, WHITE)
btn.alpha_composite(bt, ((btn.width - bt.width) // 2, (btn.height - bt.height) // 2))
place(f, btn, W / 2, fy)
place(f, text_img("WhatsApp  07751027553   ·   nexodeveloper.net", EN_SB, 30, GRAY, rtl=False), W / 2, fy + 75)
place(f, text_img("ماسنجر · إنستغرام · واتساب", AR_REG, 26, (130, 145, 170)), W / 2, H - 28)

f.convert("RGB").save(OUT, quality=93)
print("ok", OUT)
