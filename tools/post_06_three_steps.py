"""Image post 6 — idea 7: 3 steps to start | layout: vertical timeline (numbered nodes on a glowing spine)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
from render import text_img, gradient, rounded, place, NAVY, DNAVY, BLUE, CYAN, PURPLE, WHITE, GRAY, AR, AR_BLACK, AR_REG, EN, EN_SB

W, H = 1080, 1350
OUT = sys.argv[1] if len(sys.argv) > 1 else "nexo-post.jpg"
S = 3

# full-bleed background: diagonal navy -> deep purple with glows and faint grid lines
f = gradient(W, H, (6, 18, 44), NAVY, (26, 10, 60)).convert("RGBA")
for (x, y, r, c, a) in [(1000, 520, 380, BLUE, 80), (60, 120, 300, CYAN, 40), (200, 1300, 420, PURPLE, 70)]:
    g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((x - r, y - r, x + r, y + r), fill=a)
    f.paste(Image.new("RGBA", (W, H), c + (255,)), (0, 0), g.filter(ImageFilter.GaussianBlur(150)))
l = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(l)
for x in range(0, W, 90): d.line((x, 0, x, H), fill=WHITE + (9,), width=1)
for y in range(0, H, 90): d.line((0, y, W, y), fill=WHITE + (9,), width=1)
f.alpha_composite(l)

def right(img, y, xr=W - 70):
    f.alpha_composite(img, (int(xr - img.width + 40), int(y - img.height / 2)))
def left(img, y, xl=70):
    f.alpha_composite(img, (int(xl - 40), int(y - img.height / 2)))

def icon(kind, s=78, col=CYAN):
    im = Image.new("RGBA", (s * S, s * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); u = s * S / 56; lw = int(4.5 * u); C = col + (255,)
    if kind == "chat":
        d.rounded_rectangle((6 * u, 8 * u, 50 * u, 40 * u), 12 * u, outline=C, width=lw)
        d.polygon([(14 * u, 38 * u), (12 * u, 50 * u), (24 * u, 40 * u)], fill=C)
        for k in range(3): d.ellipse((16 * u + k * 10 * u, 21 * u, 22 * u + k * 10 * u, 27 * u), fill=C)
    elif kind == "setup":
        for k, x in enumerate((16, 28, 40)):
            d.line((x * u, 8 * u, x * u, 48 * u), fill=C, width=lw)
            y = (18, 36, 24)[k]
            d.ellipse(((x - 6) * u, (y - 6) * u, (x + 6) * u, (y + 6) * u), fill=NAVY + (255,), outline=C, width=lw)
    elif kind == "bolt":
        d.polygon([(32 * u, 4 * u), (12 * u, 32 * u), (26 * u, 32 * u), (22 * u, 52 * u), (44 * u, 22 * u), (30 * u, 22 * u)], fill=C)
    return im.resize((s, s), Image.LANCZOS)

# ---------- header ----------
place(f, text_img("NEXO", EN, 44, WHITE, rtl=False), 125, 80)
tag = rounded(250, 60, 30, DNAVY, border=(0, 212, 255, 200), shadow=False).copy()
tt = text_img("تبديها هسه", AR, 30, CYAN); tag.alpha_composite(tt, ((tag.width - tt.width) // 2, (tag.height - tt.height) // 2))
place(f, tag, W - 165, 80)
right(text_img("3 خطوات بس", AR_BLACK, 116, WHITE), 225)
right(text_img("وموظف المبيعات الذكي", AR_BLACK, 66, CYAN, glow=10), 345)
right(text_img("يشتغل بمحلك", AR_BLACK, 66, CYAN, glow=10), 432)

# ---------- timeline ----------
SX = W - 130                     # spine x (right side, RTL reading)
Y0, STEP = 578, 195
STEPS = [("chat", "راسلنا", "احچيلنا عن محلك وشنو تبيع"),
         ("setup", "نجهّزلك كلشي", "البوت بمنتجاتك وأسئلة زبائنك، والموقع"),
         ("bolt", "يبدي الشغل", "يرد على زبائنك بثانية، ليل ونهار")]
lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
ys = [Y0 + k * STEP for k in range(3)]
# glowing spine
g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).line((SX, ys[0], SX, ys[-1]), fill=200, width=26)
f.paste(Image.new("RGBA", (W, H), CYAN + (255,)), (0, 0), g.filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * 0.5)))
sp = gradient(10, ys[-1] - ys[0], CYAN, PURPLE).convert("RGBA")
f.alpha_composite(sp, (SX - 5, ys[0]))

CARD_W, CARD_H = 800, 160
for k, (ic, title, desc) in enumerate(STEPS):
    y = ys[k]
    # card to the left of the node
    card = rounded(CARD_W, CARD_H, 36, DNAVY, border=(0, 212, 255, 120 if k < 2 else 220)).copy()
    o = 40
    cd = ImageDraw.Draw(card)
    if k == 2:   # last step highlighted with a gradient wash
        wash = gradient(CARD_W, CARD_H, (0, 60, 160), (50, 20, 120)).convert("RGBA")
        m = Image.new("L", (CARD_W, CARD_H), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, CARD_W, CARD_H), 36, fill=150)
        card.paste(wash, (o, o), m)
        cd.rounded_rectangle((o, o, o + CARD_W, o + CARD_H), 36, outline=(0, 212, 255, 220), width=3)
    # icon tile on the card's left
    tile = rounded(112, 112, 28, (12, 30, 62), border=(0, 212, 255, 90), shadow=False)
    card.alpha_composite(tile, (o + 24 - 40, o + (CARD_H - 112) // 2 - 40))
    im = icon(ic); card.alpha_composite(im, (o + 24 + (112 - 78) // 2, o + (CARD_H - 78) // 2))
    # text right-aligned
    t1 = text_img(title, AR_BLACK, 50, WHITE)
    card.alpha_composite(t1, (o + CARD_W - 36 - t1.width + 40, o + 52 - t1.height // 2))
    t2 = text_img(desc, AR_REG, 32, GRAY if k < 2 else WHITE)
    maxw = CARD_W - 36 - 170
    if t2.width - 80 > maxw:
        t2 = t2.resize((int(t2.width * maxw / (t2.width - 80)), int(t2.height * maxw / (t2.width - 80))), Image.LANCZOS)
    card.alpha_composite(t2, (o + CARD_W - 36 - t2.width + 40, o + 112 - t2.height // 2))
    place(f, card, SX - 75 - CARD_W / 2, y)
    # connector + numbered node
    d.line((SX - 75, y, SX - 30, y), fill=CYAN + (200,), width=4)
    node = Image.new("RGBA", (120 * S, 120 * S), (0, 0, 0, 0)); nd = ImageDraw.Draw(node)
    nd.ellipse((6 * S, 6 * S, 114 * S, 114 * S), fill=NAVY + (255,), outline=CYAN + (255,), width=6 * S)
    nd.ellipse((22 * S, 22 * S, 98 * S, 98 * S), fill=(BLUE if k < 2 else CYAN) + (255,))
    node = node.resize((120, 120), Image.LANCZOS)
    num = text_img(str(k + 1), EN, 50, WHITE if k < 2 else NAVY, rtl=False)
    node.alpha_composite(num, ((120 - num.width) // 2, (120 - num.height) // 2 - 3))
    lay.alpha_composite(node, (SX - 60, y - 60))
f.alpha_composite(lay)

# ---------- footer ----------
fy = ys[-1] + 172
btn = rounded(560, 110, 55, BLUE, grad=(BLUE, (0, 170, 255))).copy()
bt = text_img("الخطوة الأولى: راسلنا هسه", AR, 42, WHITE)
btn.alpha_composite(bt, ((btn.width - bt.width) // 2, (btn.height - bt.height) // 2))
place(f, btn, W / 2, fy)
place(f, text_img("WhatsApp  07751027553   ·   nexodeveloper.net", EN_SB, 30, GRAY, rtl=False), W / 2, fy + 88)
place(f, text_img("موظف مبيعات ذكي · مواقع احترافية", AR_REG, 26, (130, 145, 170)), W / 2, H - 36)

f.convert("RGB").save(OUT, quality=93)
print("ok", OUT, "footer", fy)
