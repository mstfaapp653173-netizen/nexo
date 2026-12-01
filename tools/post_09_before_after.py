"""Image post 9 — idea 4: before / after | layout: split screen (top half = before, muted and grey; bottom half =
after, bright NEXO blue; diagonal seam with a round arrow badge in the middle)."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
from render import text_img, gradient, rounded, place, NAVY, DNAVY, BLUE, CYAN, PURPLE, WHITE, GRAY, AR, AR_BLACK, AR_REG, EN, EN_SB

W, H = 1080, 1350
OUT = sys.argv[1] if len(sys.argv) > 1 else "nexo-post.jpg"
SEAM_L, SEAM_R = 700, 620          # seam y at the left / right edge (diagonal)
MUTE = (120, 132, 152)

# ---------- full-bleed background: two halves ----------
top = gradient(W, H, (16, 20, 30), (24, 28, 40)).convert("RGBA")
bot = gradient(W, H, (4, 16, 48), (10, 8, 50), (0, 40, 110)).convert("RGBA")
for (x, y, r, c, a) in [(820, 1050, 360, BLUE, 130), (150, 1250, 300, PURPLE, 90), (900, 1340, 260, CYAN, 60)]:
    g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((x - r, y - r, x + r, y + r), fill=a)
    bot.paste(Image.new("RGBA", (W, H), c + (255,)), (0, 0), g.filter(ImageFilter.GaussianBlur(130)))
m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon([(0, SEAM_L), (W, SEAM_R), (W, H), (0, H)], fill=255)
f = top.copy(); f.paste(bot, (0, 0), m)
# faint dotted texture on the before side
l = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(l)
for yy in range(10, SEAM_L, 36):
    for xx in range(10, W, 36): d.ellipse((xx - 2, yy - 2, xx + 2, yy + 2), fill=WHITE + (10,))
f.alpha_composite(l)
# glowing seam
l = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(l)
d.line((0, SEAM_L, W, SEAM_R), fill=CYAN + (255,), width=10)
f.alpha_composite(l.filter(ImageFilter.GaussianBlur(10)))
d2 = ImageDraw.Draw(f); d2.line((0, SEAM_L, W, SEAM_R), fill=CYAN + (255,), width=4)

def chip(txt, fill, col, border=None, size=34, font=AR):
    tx = text_img(txt, font, size, col)
    c = rounded(tx.width - 80 + 64, size + 34, (size + 34) // 2, fill, border=border, shadow=False).copy()
    c.alpha_composite(tx, ((c.width - tx.width) // 2, (c.height - tx.height) // 2)); return c

def bubble(txt, kind, size=32):
    tx = text_img(txt, AR, size, WHITE if kind != "m" else (200, 206, 216))
    w, h = tx.width - 80 + 56, size + 44
    if kind == "b": b = rounded(w, h, h // 2, BLUE, grad=(BLUE, (0, 160, 255))).copy()
    elif kind == "m": b = rounded(w, h, h // 2, (44, 50, 64), border=(120, 132, 152, 120)).copy()
    else: b = rounded(w, h, h // 2, (26, 40, 70), border=(169, 184, 204, 140)).copy()
    b.alpha_composite(tx, ((b.width - tx.width) // 2, (b.height - tx.height) // 2)); return b

def put(img, x_right=None, x_left=None, y=0):
    """place by right or left edge (bubbles have a 40px shadow pad)"""
    if x_right is not None: place(f, img, x_right - img.width / 2 + 40, y)
    else: place(f, img, x_left + img.width / 2 - 40, y)

def rplace(img, xr, y):
    """place with the visible right edge at xr"""
    bb = img.getchannel("A").getbbox(); place(f, img, xr - (bb[2] - img.width / 2), y)

XR = W - 64
# ---------- header (on the before side) ----------
place(f, text_img("NEXO", EN, 40, WHITE, rtl=False), 110, 70)
place(f, chip("نفس الصفحة… الفرق بالرد", DNAVY, CYAN, border=(0, 212, 255, 190), size=28), W - 225, 70)

# BEFORE block (right column = text, left column = chat)
place(f, chip("قبل", (60, 66, 82), WHITE, size=40, font=AR_BLACK), W - 120, 190)
rplace(text_img("الرسائل تنتظر…", AR_BLACK, 62, (214, 220, 230)), XR, 300)
rplace(text_img("والزبون يروح لغيرك", AR_BLACK, 46, MUTE), XR, 380)

# muted chat card, slightly tilted
cw, ch = 470, 380
card = rounded(cw, ch, 36, (30, 34, 46), border=(120, 132, 152, 110)).copy(); o = 40; cd = ImageDraw.Draw(card)
cd.ellipse((o + cw - 74, o + 22, o + cw - 26, o + 70), fill=(70, 78, 96, 255))
nm = text_img("صفحة المحل", AR, 28, (200, 206, 216)); card.alpha_composite(nm, (o + cw - 86 - nm.width + 40, o + 46 - nm.height // 2))
cd.line((o + 20, o + 92, o + cw - 20, o + 92), fill=(120, 132, 152, 80), width=2)
for k, (txt, y) in enumerate([("السلام عليكم، متوفر؟", 150), ("شكد يوصل لبغداد؟", 245), ("ألو… أكو أحد؟", 340)]):
    b = bubble(txt, "m", 28)
    card.alpha_composite(b, (o + cw - 16 - b.width + 40, o + y - b.height // 2))
card = card.rotate(3, resample=Image.BICUBIC, expand=True)
place(f, card, 290, 395)
# clock badge "no reply"
nb = chip("بدون رد", (90, 40, 52), (255, 170, 180), border=(255, 90, 110, 200), size=28)
place(f, nb, 420, 600)

# ---------- seam badge ----------
cx, cy, R = W // 2, (SEAM_L + SEAM_R) // 2, 62
bd = Image.new("RGBA", (2 * R + 40, 2 * R + 40), (0, 0, 0, 0)); g = gradient(2 * R + 40, 2 * R + 40, BLUE, PURPLE).convert("RGBA")
mm = Image.new("L", bd.size, 0); ImageDraw.Draw(mm).ellipse((20, 20, 20 + 2 * R, 20 + 2 * R), fill=255); bd.paste(g, (0, 0), mm)
dd = ImageDraw.Draw(bd); dd.ellipse((20, 20, 20 + 2 * R, 20 + 2 * R), outline=CYAN + (255,), width=5)
c0 = R + 20
dd.line((c0, c0 - 30, c0, c0 + 26), fill=WHITE + (255,), width=10)
dd.polygon([(c0 - 24, c0 + 6), (c0 + 24, c0 + 6), (c0, c0 + 36)], fill=WHITE + (255,))
place(f, bd, cx, cy)

# ---------- AFTER block ----------
place(f, chip("بعد", BLUE, WHITE, border=(0, 212, 255, 230), size=40, font=AR_BLACK), W - 120, 770)
rplace(text_img("رد بثانية…", AR_BLACK, 70, WHITE), XR, 875)
rplace(text_img("والطلب يتثبّت", AR_BLACK, 56, CYAN, glow=10), XR, 962)
rplace(text_img("ليل ونهار، وإنت مرتاح", AR_REG, 34, GRAY), XR, 1042)

# bright chat card
cw, ch = 490, 420
card = rounded(cw, ch, 36, (10, 28, 64), border=(0, 212, 255, 200)).copy(); o = 40; cd = ImageDraw.Draw(card)
cd.ellipse((o + cw - 74, o + 22, o + cw - 26, o + 70), fill=BLUE + (255,))
cd.rounded_rectangle((o + cw - 64, o + 36, o + cw - 36, o + 58), 8, fill=WHITE + (255,))
cd.ellipse((o + cw - 58, o + 43, o + cw - 52, o + 49), fill=BLUE + (255,)); cd.ellipse((o + cw - 48, o + 43, o + cw - 42, o + 49), fill=BLUE + (255,))
nm = text_img("موظف المبيعات الذكي", AR, 26, WHITE); card.alpha_composite(nm, (o + cw - 86 - nm.width + 40, o + 36 - nm.height // 2))
on = text_img("متصل الآن", AR_REG, 20, CYAN); card.alpha_composite(on, (o + cw - 86 - on.width + 40, o + 64 - on.height // 2))
cd.line((o + 20, o + 92, o + cw - 20, o + 92), fill=(0, 212, 255, 70), width=2)
rows = [("متوفر؟", "c", 145), ("إي متوفر، هاي الصور", "b", 228), ("أريده", "c", 309), ("تم تثبيت طلبك ✓", "b", 385)]
for txt, kind, y in rows:
    b = bubble(txt, kind, 28)
    x = o + cw - 16 - b.width + 40 if kind == "c" else o + 16 - 40
    card.alpha_composite(b, (x, o + y - b.height // 2))
card = card.rotate(-3, resample=Image.BICUBIC, expand=True)
place(f, card, 285, 985)

# ---------- footer ----------
fy = 1180
btn = rounded(470, 92, 46, BLUE, grad=(BLUE, (0, 170, 255))).copy()
bt = text_img("راسلنا وجرّبه على صفحتك", AR, 34, WHITE)
btn.alpha_composite(bt, ((btn.width - bt.width) // 2, (btn.height - bt.height) // 2))
rplace(btn, XR + 40, fy)
place(f, text_img("WhatsApp  07751027553   ·   nexodeveloper.net", EN_SB, 30, GRAY, rtl=False), W / 2, fy + 82)
place(f, text_img("ماسنجر · إنستغرام · واتساب", AR_REG, 26, (130, 145, 170)), W / 2, H - 24)

f.convert("RGB").save(OUT, quality=93)
print("ok", OUT)
