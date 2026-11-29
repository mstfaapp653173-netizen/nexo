"""Image post 7 — idea 8: industry card for restaurants | layout: card grid (2x3 icon tiles under a hero headline)."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
from render import text_img, gradient, rounded, place, NAVY, DNAVY, BLUE, CYAN, PURPLE, WHITE, GRAY, AR, AR_BLACK, AR_REG, EN, EN_SB

W, H = 1080, 1350
OUT = sys.argv[1] if len(sys.argv) > 1 else "nexo-post.jpg"
S = 3

# full-bleed background: navy with blue/purple glows + faint dotted pattern
f = gradient(W, H, NAVY, (8, 22, 52), (20, 8, 48)).convert("RGBA")
for (x, y, r, c, a) in [(880, 230, 360, BLUE, 90), (120, 700, 320, PURPLE, 70), (900, 1250, 380, CYAN, 40)]:
    g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((x - r, y - r, x + r, y + r), fill=a)
    f.paste(Image.new("RGBA", (W, H), c + (255,)), (0, 0), g.filter(ImageFilter.GaussianBlur(150)))
l = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(l)
for x in range(30, W, 60):
    for y in range(30, H, 60): d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=WHITE + (14,))
f.alpha_composite(l)

def icon(kind, s=84, col=CYAN):
    im = Image.new("RGBA", (s * S, s * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); u = s * S / 56; lw = int(4.5 * u); C = col + (255,)
    if kind == "menu":
        d.rounded_rectangle((12 * u, 6 * u, 44 * u, 50 * u), 6 * u, outline=C, width=lw)
        for k in range(3): d.line((19 * u, (18 + k * 10) * u, 37 * u, (18 + k * 10) * u), fill=C, width=lw)
    elif kind == "scooter":
        d.ellipse((4 * u, 32 * u, 20 * u, 48 * u), outline=C, width=lw)
        d.ellipse((36 * u, 32 * u, 52 * u, 48 * u), outline=C, width=lw)
        d.line((12 * u, 40 * u, 28 * u, 40 * u, 36 * u, 18 * u, 44 * u, 18 * u), fill=C, width=lw, joint="curve")
        d.rounded_rectangle((8 * u, 18 * u, 26 * u, 32 * u), 3 * u, fill=C)
    elif kind == "check":
        d.ellipse((5 * u, 5 * u, 51 * u, 51 * u), outline=C, width=lw)
        d.line([(17 * u, 29 * u), (25 * u, 37 * u), (40 * u, 20 * u)], fill=C, width=lw, joint="curve")
    elif kind == "bolt":
        d.polygon([(32 * u, 4 * u), (12 * u, 32 * u), (26 * u, 32 * u), (22 * u, 52 * u), (44 * u, 22 * u), (30 * u, 22 * u)], fill=C)
    elif kind == "moon":
        d.ellipse((8 * u, 6 * u, 50 * u, 48 * u), fill=C)
        d.ellipse((20 * u, 0 * u, 58 * u, 38 * u), fill=(0, 0, 0, 0))
        for (x, y) in [(44, 40), (50, 28)]: d.ellipse(((x - 2.5) * u, (y - 2.5) * u, (x + 2.5) * u, (y + 2.5) * u), fill=C)
    elif kind == "globe":
        d.ellipse((6 * u, 6 * u, 50 * u, 50 * u), outline=C, width=lw)
        d.ellipse((18 * u, 6 * u, 38 * u, 50 * u), outline=C, width=lw)
        d.line((6 * u, 28 * u, 50 * u, 28 * u), fill=C, width=lw)
    elif kind == "dish":
        # cloche: dome + handle + tray
        d.pieslice((8 * u, 14 * u, 48 * u, 54 * u), 180, 360, fill=C)
        d.ellipse((24 * u, 6 * u, 32 * u, 14 * u), fill=C)
        d.rounded_rectangle((2 * u, 34 * u, 54 * u, 40 * u), 3 * u, fill=C)
    return im.resize((s, s), Image.LANCZOS)

# ---------- header ----------
place(f, text_img("NEXO", EN, 44, WHITE, rtl=False), 125, 80)
tag = rounded(300, 60, 30, DNAVY, border=(0, 212, 255, 200), shadow=False).copy()
tt = text_img("لأصحاب المطاعم", AR, 30, CYAN); tag.alpha_composite(tt, ((tag.width - tt.width) // 2, (tag.height - tt.height) // 2))
place(f, tag, W - 190, 80)

# hero: cloche in a glowing circle on the left, headline on the right
hx, hy = 185, 300
g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((hx - 150, hy - 150, hx + 150, hy + 150), fill=170)
f.paste(Image.new("RGBA", (W, H), BLUE + (255,)), (0, 0), g.filter(ImageFilter.GaussianBlur(50)))
circ = Image.new("RGBA", (240 * S, 240 * S), (0, 0, 0, 0)); cd = ImageDraw.Draw(circ)
cd.ellipse((4 * S, 4 * S, 236 * S, 236 * S), fill=DNAVY + (255,), outline=CYAN + (255,), width=6 * S)
circ = circ.resize((240, 240), Image.LANCZOS)
circ.alpha_composite(icon("dish", 136, WHITE), (52, 46))
place(f, circ, hx, hy)

def right(img, y, xr=W - 60):
    f.alpha_composite(img, (int(xr - img.width + 40), int(y - img.height / 2)))
right(text_img("مطعمك مزدحم؟", AR_BLACK, 84, WHITE), 225)
right(text_img("خلّي الرسائل", AR_BLACK, 62, CYAN, glow=10), 335)
right(text_img("علينا إحنا", AR_BLACK, 62, CYAN, glow=10), 415)

sub = text_img("موظف مبيعات ذكي يرد على زبائن مطعمك بدالك، وإنت مشغول بالمطبخ", AR_REG, 31, GRAY)
place(f, sub, W / 2, 512)

# ---------- 2x3 card grid ----------
CARDS = [("menu", "يراوي المنيو", "بالصور والتفاصيل"),
         ("scooter", "يجاوب عالتوصيل", "المناطق والوقت"),
         ("check", "يثبّت الطلب", "الاسم والعنوان والأكلة"),
         ("bolt", "يرد بثانية", "حتى وقت الزحمة"),
         ("moon", "شغّال بالليل", "طلبات السهرة ما تضيع"),
         ("globe", "موقع لمطعمك", "منيو أونلاين يلگاه الزبون")]
CW, CH, GX, GY = 450, 172, 40, 26
x_r = W / 2 + GX / 2 + CW / 2; x_l = W / 2 - GX / 2 - CW / 2
y0 = 628
for k, (ic, title, desc) in enumerate(CARDS):
    cx = x_r if k % 2 == 0 else x_l
    cy = y0 + (k // 2) * (CH + GY)
    hi = k == 3
    card = rounded(CW, CH, 34, DNAVY, border=(0, 212, 255, 230 if hi else 110)).copy(); o = 40
    if hi:
        wash = gradient(CW, CH, (0, 60, 160), (50, 20, 120)).convert("RGBA")
        m = Image.new("L", (CW, CH), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, CW, CH), 34, fill=160)
        card.paste(wash, (o, o), m)
        ImageDraw.Draw(card).rounded_rectangle((o, o, o + CW, o + CH), 34, outline=(0, 212, 255, 230), width=3)
    tile = rounded(88, 88, 22, (12, 30, 62), border=(0, 212, 255, 100), shadow=False)
    card.alpha_composite(tile, (o + CW - 22 - 88 - 40, o + 20 - 40))
    card.alpha_composite(icon(ic, 56), (o + CW - 22 - 88 + 16, o + 20 + 16))
    t1 = text_img(title, AR_BLACK, 40, WHITE)
    maxw = CW - 44 - 106
    if t1.width - 80 > maxw:
        r = maxw / (t1.width - 80); t1 = t1.resize((int(t1.width * r), int(t1.height * r)), Image.LANCZOS)
    card.alpha_composite(t1, (o + CW - 22 - 88 - 18 - t1.width + 40, o + 64 - t1.height // 2))
    t2 = text_img(desc, AR_REG, 29, WHITE if hi else GRAY)
    maxw = CW - 48
    if t2.width - 80 > maxw:
        r = maxw / (t2.width - 80); t2 = t2.resize((int(t2.width * r), int(t2.height * r)), Image.LANCZOS)
    card.alpha_composite(t2, (o + CW - 24 - t2.width + 40, o + 136 - t2.height // 2))
    place(f, card, cx, cy)

# ---------- footer ----------
fy = y0 + 2 * (CH + GY) + CH / 2 + 82
btn = rounded(560, 106, 53, BLUE, grad=(BLUE, (0, 170, 255))).copy()
bt = text_img("راسلنا وجرّبه على مطعمك", AR, 40, WHITE)
btn.alpha_composite(bt, ((btn.width - bt.width) // 2, (btn.height - bt.height) // 2))
place(f, btn, W / 2, fy)
place(f, text_img("WhatsApp  07751027553   ·   nexodeveloper.net", EN_SB, 30, GRAY, rtl=False), W / 2, fy + 72)
place(f, text_img("ماسنجر · إنستغرام · واتساب", AR_REG, 26, (130, 145, 170)), W / 2, H - 30)

f.convert("RGB").save(OUT, quality=93)
print("ok", OUT, "footer", fy)
