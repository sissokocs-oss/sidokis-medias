import cairocffi as cairo, io, math
from PIL import Image, ImageFilter, ImageDraw, ImageFont

S = 2                      # supersampling
W, H = 1640, 624
CAP = "/home/claude/doxis/vitrine/static/captures/"
LOGO = "/home/claude/doxis/app/static/assets/sidokis-logo.png"

def surf_from_pil(im):
    im = im.convert("RGBA")
    buf = io.BytesIO(); im.save(buf, "PNG"); buf.seek(0)
    return cairo.ImageSurface.create_from_png(buf)

def rrect(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()

def hexc(h, a=1.0):
    h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4)) + (a,)

def paint_image(c, im, x, y, w, h, r):
    """Draw PIL image scaled into rounded rect (cover)."""
    iw, ih = im.size
    s = max(w / iw, h / ih)
    im2 = im.resize((max(1, int(iw * s)), max(1, int(ih * s))), Image.LANCZOS)
    surf = surf_from_pil(im2)
    c.save(); rrect(c, x, y, w, h, r); c.clip()
    c.set_source_surface(surf, x, y); c.paint(); c.restore()

# ---------------- layer 1 : background (PIL, final size) ----------------
bg = Image.new("RGB", (W, H), "#09111D")
d = ImageDraw.Draw(bg)
for y in range(H):
    t = y / H
    col = tuple(int(a + (b - a) * t) for a, b in zip((14, 24, 40), (7, 13, 23)))
    d.line([(0, y), (W, y)], fill=col)
glow = Image.new("L", (W // 4, H // 4), 0)
gd = ImageDraw.Draw(glow)
gd.ellipse((800 // 4, 120 // 4, 1420 // 4, 520 // 4), fill=120)
glow = glow.filter(ImageFilter.GaussianBlur(40)).resize((W, H), Image.BILINEAR)
cyan = Image.new("RGB", (W, H), (63, 216, 240))
bg = Image.composite(cyan, bg, glow.point(lambda v: int(v * 0.33)))

# ---------------- layer 2 : devices + text (cairo, supersampled) ----------------
SW, SH = W * S, H * S
surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, SW, SH)
c = cairo.Context(surface)
c.scale(S, S)

desk = Image.open(CAP + "logiciel-aujourdhui.jpg").convert("RGB")
phone_img = Image.open(CAP + "client-suivi.png").convert("RGB")

# --- laptop geometry (final px) ---
lx, ly, lw = 845, 150, 440          # lid
bez_s, bez_t, bez_b = 14, 14, 24
scr_w = lw - 2 * bez_s
scr_h = scr_w * 10 / 16
lh = bez_t + scr_h + bez_b
base_y = ly + lh
base_w = lw * 1.14
base_x = lx - (base_w - lw) / 2
base_h = 15

# floor shadow (drawn later with PIL blur) -> collect ellipses
shadows = [(base_x + 20, base_y + base_h - 6, base_x + base_w - 20, base_y + base_h + 22, 170)]

# lid outer aluminium rim
rrect(c, lx - 2, ly - 2, lw + 4, lh + 4, 20)
g = cairo.LinearGradient(0, ly, 0, ly + lh)
g.add_color_stop_rgba(0, *hexc("#d7dade")); g.add_color_stop_rgba(1, *hexc("#9a9ea5"))
c.set_source(g); c.fill()
# black bezel
rrect(c, lx, ly, lw, lh, 18)
c.set_source_rgba(*hexc("#0c0d10")); c.fill()
# camera
c.arc(lx + lw / 2, ly + bez_t / 2 + 0.5, 2.6, 0, 2 * math.pi)
c.set_source_rgba(*hexc("#2a3140")); c.fill()
# screen
sx, sy = lx + bez_s, ly + bez_t
paint_image(c, desk, sx, sy, scr_w, scr_h, 4)
# glass sheen
rrect(c, sx, sy, scr_w, scr_h, 4); c.save(); c.clip()
c.move_to(sx, sy); c.line_to(sx + scr_w * 0.55, sy); c.line_to(sx + scr_w * 0.25, sy + scr_h); c.line_to(sx, sy + scr_h); c.close_path()
gs = cairo.LinearGradient(sx, sy, sx + scr_w * 0.5, sy + scr_h)
gs.add_color_stop_rgba(0, 1, 1, 1, 0.10); gs.add_color_stop_rgba(1, 1, 1, 1, 0.0)
c.set_source(gs); c.fill(); c.restore()
# hinge shadow strip
c.rectangle(lx + 6, base_y - 3, lw - 12, 3)
c.set_source_rgba(0, 0, 0, 0.55); c.fill()
# base (deck) : slight trapezoid
c.move_to(base_x + 6, base_y)
c.line_to(base_x + base_w - 6, base_y)
c.curve_to(base_x + base_w, base_y, base_x + base_w, base_y + base_h * 0.55, base_x + base_w - 8, base_y + base_h)
c.line_to(base_x + 8, base_y + base_h)
c.curve_to(base_x, base_y + base_h * 0.55, base_x, base_y, base_x + 6, base_y)
c.close_path()
g = cairo.LinearGradient(0, base_y, 0, base_y + base_h)
g.add_color_stop_rgba(0, *hexc("#f1f3f5")); g.add_color_stop_rgba(0.35, *hexc("#cfd3d8"))
g.add_color_stop_rgba(1, *hexc("#7d828a"))
c.set_source(g); c.fill()
# thumb notch
nw = 120
rrect(c, base_x + base_w / 2 - nw / 2, base_y - 1, nw, 6, 3)
c.set_source_rgba(*hexc("#9fa4ab")); c.fill()
# top highlight line of base
c.move_to(base_x + 10, base_y + 0.8); c.line_to(base_x + base_w - 10, base_y + 0.8)
c.set_source_rgba(1, 1, 1, 0.8); c.set_line_width(1.2); c.stroke()

# --- phone geometry ---
ph_h = 290
ph_w = ph_h * 0.488
px = lx + lw - ph_w * 0.45
py = base_y + base_h - ph_h + 6
shadows.append((px + 10, py + ph_h - 8, px + ph_w - 10, py + ph_h + 16, 200))
pr = ph_w * 0.17
# side buttons
c.set_source_rgba(*hexc("#3a3d42"))
rrect(c, px - 2.2, py + ph_h * 0.20, 3, ph_h * 0.07, 1.2); c.fill()
rrect(c, px - 2.2, py + ph_h * 0.30, 3, ph_h * 0.12, 1.2); c.fill()
rrect(c, px + ph_w - 0.8, py + ph_h * 0.27, 3, ph_h * 0.15, 1.2); c.fill()
# titanium frame
rrect(c, px, py, ph_w, ph_h, pr)
g = cairo.LinearGradient(px, 0, px + ph_w, 0)
for t, col in ((0, "#55595f"), (0.08, "#2c2f33"), (0.5, "#3d4146"), (0.92, "#2c2f33"), (1, "#5d6168")):
    g.add_color_stop_rgba(t, *hexc(col))
c.set_source(g); c.fill()
# black bezel
b = 3.2
rrect(c, px + b, py + b, ph_w - 2 * b, ph_h - 2 * b, pr - b)
c.set_source_rgba(*hexc("#050506")); c.fill()
# screen
sb = 7.5
psx, psy, psw, psh = px + sb, py + sb, ph_w - 2 * sb, ph_h - 2 * sb
paint_image(c, phone_img, psx, psy, psw, psh, pr - sb)
# dynamic island
iw, ih = psw * 0.30, 9.5
rrect(c, px + ph_w / 2 - iw / 2, psy + 7, iw, ih, ih / 2)
c.set_source_rgba(0, 0, 0, 1); c.fill()
# sheen
c.save(); rrect(c, psx, psy, psw, psh, pr - sb); c.clip()
c.move_to(psx + psw * 0.35, psy); c.line_to(psx + psw, psy); c.line_to(psx + psw, psy + psh * 0.35); c.close_path()
c.set_source_rgba(1, 1, 1, 0.07); c.fill(); c.restore()

# --- text block ---
logo = Image.open(LOGO).convert("RGBA")
mark = logo.crop((0, 60, 620, 590)); mark = mark.crop(mark.getbbox())
word = logo.crop((640, 150, 2322, 520)); word = word.crop(word.getbbox())
wa = word.split()[3].point(lambda v: 255 if v > 150 else int(v * 0.4))   # drop soft shadow
wordw = Image.new("RGBA", word.size, (255, 255, 255, 0)); wordw.putalpha(wa)

tx = 300
mh = 84
mark_r = mark.resize((int(mark.width * mh * S / mark.height), mh * S), Image.LANCZOS)
wh = 54
word_r = wordw.resize((int(wordw.width * wh * S / wordw.height), wh * S), Image.LANCZOS)
c.save(); c.scale(1 / S, 1 / S)
ty = 178
c.set_source_surface(surf_from_pil(mark_r), tx * S, ty * S); c.paint()
c.set_source_surface(surf_from_pil(word_r), (tx + mark_r.width / S + 26) * S, (ty + (mh - wh) / 2) * S); c.paint()
c.restore()
surface.write_to_png("/tmp/yt/layer_fb.png")

layer = Image.open("/tmp/yt/layer_fb.png").resize((W, H), Image.LANCZOS)

# shadows
sh = Image.new("L", (W, H), 0); sd = ImageDraw.Draw(sh)
for x0, y0, x1, y1, a in shadows:
    sd.ellipse((x0, y0, x1, y1), fill=a)
sh = sh.filter(ImageFilter.GaussianBlur(12))
bg = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), bg, sh)
bg.paste(layer, (0, 0), layer)

# text with PIL (Inter)
d = ImageDraw.Draw(bg)
f1 = ImageFont.truetype("/tmp/yt/inter-tight-latin-400-normal.ttf", 36)
f2 = ImageFont.truetype("/tmp/yt/inter-latin-600-normal.ttf", 27)
d.text((tx, ty + mh + 28), "Sidokis est ouvert.", font=f1, fill="#EDF2F7")
d.text((tx, ty + mh + 28 + 46), "Le logiciel de garage qui travaille pour vous.", font=ImageFont.truetype("/tmp/yt/inter-tight-latin-400-normal.ttf", 24), fill="#A3B1C4")
d.text((tx, ty + mh + 28 + 46 + 48), "30 jours gratuits  ·  sidokis.fr/essai", font=f2, fill="#3FD8F0")
bg.save("/tmp/yt/fbcover.png")
print("phone", px, py, px + ph_w, py + ph_h, "laptop", lx, ly, base_x + base_w, base_y + base_h)
