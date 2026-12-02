"""Image post 10 — idea 10: website mockup showcase | layout: diagonal ribbons (two crossing ribbons with running
feature text behind a laptop + phone showing a demo shop website)."""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
from render import text_img, gradient, rounded, place, NAVY, DNAVY, BLUE, CYAN, PURPLE, WHITE, GRAY, AR, AR_BLACK, AR_REG, EN, EN_SB

W, H = 1080, 1350
OUT = sys.argv[1] if len(sys.argv) > 1 else "nexo-post.jpg"

def ov(size=(W, H)):
    l = Image.new("RGBA", size, (0, 0, 0, 0)); return l, ImageDraw.Draw(l)

# ---------- background ----------
f = gradient(W, H, (6, 14, 36), (10, 8, 40), (4, 20, 60)).convert("RGBA")
l, d = ov()
for cx, cy, r, col, a in [(880, 260, 380, PURPLE, 60), (160, 760, 460, BLUE, 80), (900, 1150, 380, CYAN, 40)]:
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (a,))
f.alpha_composite(l.filter(ImageFilter.GaussianBlur(160)))
random.seed(10)
l, d = ov()
for _ in range(30):
    x, y = random.uniform(0, W), random.uniform(0, H); r = random.uniform(2, 6)
    d.ellipse((x - r, y - r, x + r, y + r), fill=CYAN + (int(random.uniform(40, 110)),))
f.alpha_composite(l)

# ---------- diagonal ribbons ----------
def ribbon(text, height, fill_grad, col, angle, cy, size):
    L = 1700
    rb = gradient(L, height, *fill_grad).convert("RGBA")
    unit = text_img(text, AR, size, col)
    x = L
    while x > -unit.width:
        rb.alpha_composite(unit, (x - unit.width + 40, height // 2 - unit.height // 2)); x -= unit.width - 80
    # thin edge lines
    dd = ImageDraw.Draw(rb)
    dd.line((0, 3, L, 3), fill=WHITE + (120,), width=3); dd.line((0, height - 4, L, height - 4), fill=WHITE + (120,), width=3)
    rb = rb.rotate(angle, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", rb.size, (0, 0, 0, 0)); sh.putalpha(rb.getchannel("A").point(lambda v: int(v * 0.55)))
    f.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)), (W // 2 - rb.width // 2, cy - rb.height // 2 + 14))
    f.alpha_composite(rb, (W // 2 - rb.width // 2, cy - rb.height // 2))

ribbon("  منتجاتك بالصور  •  خريطة لباب محلك  •  زر طلب واتساب  •  مفتوح 24/7  •", 80, (BLUE, PURPLE), WHITE, -4, 470, 36)
ribbon("  يشتغل على الموبايل والكمبيوتر  •  يلگاك بيه الزبون من گوگل  •", 78, (CYAN, (120, 230, 255)), NAVY, 4, 1062, 34)

# ---------- header ----------
place(f, text_img("NEXO", EN, 42, WHITE, rtl=False), 112, 74)
tg = text_img("تصميم مواقع احترافية", AR, 28, CYAN)
chip = rounded(tg.width - 80 + 60, 62, 31, DNAVY, border=(0, 212, 255, 200), shadow=False).copy()
chip.alpha_composite(tg, ((chip.width - tg.width) // 2, (chip.height - tg.height) // 2))
place(f, chip, W - 64 - (chip.width - 80) / 2, 74)
place(f, text_img("زبونك يشوف محلك", AR_BLACK, 88, WHITE), W / 2, 205)
place(f, text_img("قبل لا يوصل له", AR_BLACK, 98, CYAN, glow=12), W / 2, 320)

# ---------- demo website (drawn once, used on both screens) ----------
def site(w, h, mobile=False):
    im = Image.new("RGBA", (w, h), (9, 22, 46, 255)); d = ImageDraw.Draw(im)
    bar = 46 if mobile else 52
    d.rectangle((0, 0, w, bar), fill=(12, 30, 62, 255))
    d.ellipse((w - bar + 8, 8, w - 8, bar - 8), fill=BLUE + (255,))
    lg = text_img("م", AR_BLACK, 22, WHITE); im.alpha_composite(lg, (w - bar // 2 - lg.width // 2, bar // 2 - lg.height // 2))
    nm = text_img("اسم محلك", AR, 22, WHITE); im.alpha_composite(nm, (w - bar - 6 - nm.width + 40, bar // 2 - nm.height // 2))
    if not mobile:
        for k, tx in enumerate(["الرئيسية", "المنتجات", "موقعنا", "تواصل"]):
            t_ = text_img(tx, AR_REG, 18, GRAY if k else CYAN); im.alpha_composite(t_, (int(w * 0.52) - k * 92 - t_.width // 2, bar // 2 - t_.height // 2))
    else:
        for k in range(3): d.rounded_rectangle((14, 14 + k * 7, 38, 17 + k * 7), 2, fill=GRAY + (255,))
    # hero
    hh = int(h * (0.36 if mobile else 0.40))
    g = gradient(w - 24, hh, BLUE, PURPLE).convert("RGBA")
    m = Image.new("L", g.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, g.width, g.height), 18, fill=255)
    im.paste(g, (12, bar + 12), m)
    hy = bar + 12
    t1 = text_img("أهلاً بيك بمحلنا", AR_REG, 18 if mobile else 19, WHITE)
    t2 = text_img("اسم محلك", AR_BLACK, 34 if mobile else 40, WHITE)
    cx = w // 2 if mobile else int(w * 0.66)
    im.alpha_composite(t1, (cx - t1.width // 2, hy + int(hh * (0.22 if mobile else 0.17)) - t1.height // 2))
    im.alpha_composite(t2, (cx - t2.width // 2, hy + int(hh * (0.48 if mobile else 0.44)) - t2.height // 2))
    bw_ = 150 if mobile else 190
    d.rounded_rectangle((cx - bw_ // 2, hy + int(hh * 0.68), cx + bw_ // 2, hy + int(hh * 0.68) + (36 if mobile else 44)), 22, fill=WHITE + (255,))
    bt = text_img("شوف المنتجات", AR, 17 if mobile else 20, BLUE)
    im.alpha_composite(bt, (cx - bt.width // 2, hy + int(hh * 0.68) + (18 if mobile else 22) - bt.height // 2))
    if not mobile:
        # hero art: shopping bag
        bx, by = int(w * 0.24), hy + hh // 2 + 12
        d.rounded_rectangle((bx - 38, by - 26, bx + 38, by + 42), 12, fill=WHITE + (230,))
        d.arc((bx - 22, by - 54, bx + 22, by - 6), 180, 360, fill=WHITE + (230,), width=7)
    # products
    py = bar + 12 + hh + 18
    tt = text_img("منتجاتنا", AR_BLACK, 22 if mobile else 26, WHITE); im.alpha_composite(tt, (w - 16 - tt.width + 40, py + 10 - tt.height // 2))
    cols = 2 if mobile else 4
    tw = (w - 24 - (cols - 1) * 12) // cols; th = int(tw * (0.8 if mobile else 0.55))
    grads = [(BLUE, CYAN), (PURPLE, BLUE), (CYAN, PURPLE), (BLUE, PURPLE)]
    rows = 2 if mobile else 1
    for k in range(cols * rows):
        x0 = 12 + (k % cols) * (tw + 12); y0 = py + 34 + (k // cols) * (th + 12)
        if y0 + th > h - 8: break
        tl = gradient(tw, th, *grads[k % 4]).convert("RGBA")
        mm = Image.new("L", tl.size, 0); ImageDraw.Draw(mm).rounded_rectangle((0, 0, tw, th), 14, fill=255)
        td = ImageDraw.Draw(tl); u = tw / 10; ox, oy = tw * 0.22, th * 0.12
        td.polygon([(ox + 3.3 * u * 0.56, oy), (ox, oy + 1.4 * u * 0.56), (ox - 0.6 * u * 0.56, oy + 3 * u * 0.56), (ox + 1.2 * u * 0.56, oy + 3.4 * u * 0.56),
                    (ox + 1.2 * u * 0.56, oy + 8.6 * u * 0.56), (ox + 9.6 * u * 0.56, oy + 8.6 * u * 0.56), (ox + 9.6 * u * 0.56, oy + 3.4 * u * 0.56),
                    (ox + 11.4 * u * 0.56, oy + 3 * u * 0.56), (ox + 10.8 * u * 0.56, oy + 1.4 * u * 0.56), (ox + 7.5 * u * 0.56, oy)], fill=WHITE + (225,))
        tl.putalpha(mm); im.alpha_composite(tl, (x0, y0))
    yb = py + 34 + th + 14
    if not mobile and yb < h - 50:
        d.rounded_rectangle((12, yb, w // 2 - 6, h - 14), 14, fill=(22, 40, 72, 255))
        for k in range(-1, 5): d.line((12 + k * 60, yb, 12 + k * 60 + 80, h - 14), fill=(60, 84, 124, 255), width=8)
        d.ellipse((w // 4 - 14, yb + 14, w // 4 + 14, yb + 42), fill=CYAN + (255,))
        d.rounded_rectangle((w // 2 + 6, yb, w - 12, h - 14), 14, fill=BLUE + (255,))
        wt = text_img("اطلب عبر واتساب", AR, 22, WHITE); im.alpha_composite(wt, (w * 3 // 4 - wt.width // 2, (yb + h - 14) // 2 - wt.height // 2))
    return im

# ---------- laptop ----------
LX, LY = 610, 768
sw, sh = 600, 375
lap = Image.new("RGBA", (sw + 140, sh + 120), (0, 0, 0, 0)); ld = ImageDraw.Draw(lap)
ld.rounded_rectangle((50, 10, 50 + sw + 40, 10 + sh + 40), 26, fill=(10, 16, 30, 255), outline=(0, 212, 255, 200), width=4)
scr = site(sw, sh); m = Image.new("L", scr.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, sw, sh), 12, fill=255); scr.putalpha(m)
lap.alpha_composite(scr, (70, 30))
ld.polygon([(10, sh + 50), (sw + 130, sh + 50), (sw + 100, sh + 84), (40, sh + 84)], fill=(150, 166, 190, 255))
ld.rounded_rectangle((sw // 2 + 20, sh + 50, sw // 2 + 120, sh + 60), 4, fill=(110, 124, 150, 255))
sh_ = Image.new("RGBA", lap.size, (0, 0, 0, 0)); sh_.putalpha(lap.getchannel("A").point(lambda v: int(v * 0.6)))
place(f, sh_.filter(ImageFilter.GaussianBlur(24)), LX, LY + 24)
place(f, lap, LX, LY)

# ---------- phone (overlapping, front left) ----------
pw, ph = 250, 470
phn = Image.new("RGBA", (pw + 40, ph + 40), (0, 0, 0, 0)); pd = ImageDraw.Draw(phn)
pd.rounded_rectangle((10, 10, 10 + pw + 20, 10 + ph + 20), 44, fill=(6, 10, 22, 255), outline=(0, 212, 255, 230), width=4)
ms = site(pw - 16, ph - 50, mobile=True); m = Image.new("L", ms.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, ms.width, ms.height), 26, fill=255); ms.putalpha(m)
phn.alpha_composite(ms, (28, 48))
pd.rounded_rectangle((20 + pw // 2 - 40, 26, 20 + pw // 2 + 40, 38), 6, fill=(40, 54, 80, 255))
sh_ = Image.new("RGBA", phn.size, (0, 0, 0, 0)); sh_.putalpha(phn.getchannel("A").point(lambda v: int(v * 0.7)))
place(f, sh_.filter(ImageFilter.GaussianBlur(20)), 210, 870 + 20)
place(f, phn, 205, 870)

# tags floating near the devices
def tag(txt, col=WHITE, fill=DNAVY, border=(0, 212, 255, 220), size=28):
    tx = text_img(txt, AR, size, col)
    c = rounded(tx.width - 80 + 54, size + 32, (size + 32) // 2, fill, border=border, shadow=True).copy()
    c.alpha_composite(tx, ((c.width - tx.width) // 2, (c.height - tx.height) // 2)); return c
place(f, text_img("مثال توضيحي", AR_REG, 22, (120, 135, 160)), W - 130, 1100)

# ---------- footer ----------
fy = 1170
btn = rounded(560, 96, 48, BLUE, grad=(BLUE, (0, 170, 255))).copy()
bt = text_img("راسلنا وخلّي محلك أونلاين", AR, 36, WHITE)
btn.alpha_composite(bt, ((btn.width - bt.width) // 2, (btn.height - bt.height) // 2))
place(f, btn, W / 2, fy)
place(f, text_img("WhatsApp  07751027553   ·   nexodeveloper.net", EN_SB, 30, GRAY, rtl=False), W / 2, fy + 90)
place(f, text_img("مواقع احترافية + موظف مبيعات ذكي لمحلك", AR_REG, 26, (130, 145, 170)), W / 2, H - 26)

f.convert("RGB").save(OUT, quality=93)
print("ok", OUT)
