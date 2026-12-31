#!/usr/bin/env python3
"""Generate the TuxFairy IceWM theme: glossy pink, matching tuxfairy.png."""
import os, math, shutil
from PIL import Image, ImageDraw, ImageFont

OUT = "/tmp/opencode/work/out/TuxFairy"
if os.path.isdir(OUT):
    shutil.rmtree(OUT)
os.makedirs(OUT + "/taskbar", exist_ok=True)

SAFE = [chr(c) for c in range(33, 127) if chr(c) not in '"\\']


def hx(s):
    s = s.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def multi_stop(stops, n):
    """stops: list of (pos 0..1, hex). Returns n RGB tuples."""
    st = [(p, hx(c)) for p, c in stops]
    out = []
    for i in range(n):
        t = i / (n - 1) if n > 1 else 0.0
        if t <= st[0][0]:
            out.append(st[0][1])
            continue
        if t >= st[-1][0]:
            out.append(st[-1][1])
            continue
        for j in range(len(st) - 1):
            p0, c0 = st[j]
            p1, c1 = st[j + 1]
            if p0 <= t <= p1:
                u = (t - p0) / (p1 - p0) if p1 > p0 else 0
                out.append(mix(c0, c1, u))
                break
    return out


def interp_pal(pal, t):
    """Smoothly interpolate a list of RGB tuples at t in [0,1]."""
    if t <= 0:
        return pal[0]
    if t >= 1:
        return pal[-1]
    f = t * (len(pal) - 1)
    i = int(f)
    u = f - i
    return mix(pal[i], pal[i + 1], u)


def write_xpm(path, im, name=None):
    im = im.convert("RGBA")
    w, h = im.size
    px = im.load()
    colors = {}
    rows = []
    for y in range(h):
        row = []
        for x in range(w):
            r, g, b, a = px[x, y]
            if a < 128:
                key = None
            else:
                key = (r, g, b)
                if key not in colors:
                    colors[key] = len(colors) + 1
            row.append(key)
        rows.append(row)
    ncol = len(colors) + 1
    cpp = 1 if ncol <= len(SAFE) else 2
    codes = {None: " " * cpp}
    if cpp == 1:
        for i, k in enumerate(colors):
            codes[k] = SAFE[i]
    else:
        combos = [a + b for a in SAFE for b in SAFE]
        for i, k in enumerate(colors):
            codes[k] = combos[i]
    if name is None:
        name = os.path.splitext(os.path.basename(path))[0].replace("-", "_").replace(".", "_") + "_xpm"
    lines = ["/* XPM */", f"static char * {name}[] = {{", f'"{w} {h} {ncol} {cpp}",',
             f'"{codes[None]}\tc None",']
    for k, c in codes.items():
        if k is None:
            continue
        lines.append(f'"{c}\tc #{k[0]:02x}{k[1]:02x}{k[2]:02x}",')
    for i, row in enumerate(rows):
        s = '"' + ''.join(codes[k] for k in row) + '"'
        lines.append(s + ("};" if i == len(rows) - 1 else ","))
    open(path, "w").write("\n".join(lines) + "\n")


def save_rgb(rel, rows, width=None):
    """rows: list of RGB tuples -> vertical strip image width x len(rows)."""
    h = len(rows)
    w = width or 1
    im = Image.new("RGB", (w, h))
    px = im.load()
    for y, c in enumerate(rows):
        for x in range(w):
            px[x, y] = c
    write_xpm(os.path.join(OUT, rel), im)


def save_img(rel, im):
    write_xpm(os.path.join(OUT, rel), im)


# ---------------------------------------------------------------- palettes
# Wallpaper sampling: top #d870c7, bottom #eac5e4, Tux hat magenta, yellow star.
TITLE_ACTIVE = [hx(c) for c in [
    "#d76ac9", "#e37fd4", "#ee9de2", "#f5b8ed", "#f9c9f2", "#fcdcf7", "#fde7fa",
    "#fbd7f6", "#f7c4f0", "#f2ade7", "#ed9be0", "#e98cdb", "#e785d8", "#e57fd5",
    "#e279d2", "#df73cf", "#dc6dcc", "#d968c9", "#d763c7", "#d55ec4", "#d25ac1",
    "#cf56be", "#cb52ba", "#c54db5", "#b943aa", "#8a2c80"]]
TITLE_INACTIVE = [hx(c) for c in [
    "#e6b6df", "#eec6e8", "#f4d5ef", "#f8e0f4", "#fbe9f8", "#fdf1fb", "#fef5fd",
    "#fcebf9", "#f8dff4", "#f3d1ed", "#efc5e8", "#ecc0e4", "#eabbe2", "#e9b8e0",
    "#e8b5df", "#e6b1dd", "#e5aedb", "#e3aad9", "#e2a7d7", "#e0a4d5", "#dea0d3",
    "#dc9dd1", "#d999ce", "#d594ca", "#cd8dc2", "#a86b9f"]]

B_ACT = dict(out=hx("#9c3a91"), hi=hx("#f9cdf3"), mid=hx("#e79adc"), inn=hx("#c864b9"))
B_INA = dict(out=hx("#b987b1"), hi=hx("#fbeaf8"), mid=hx("#efcbe8"), inn=hx("#dbb0d3"))

# button gradients, 21 rows (top..bottom)
PINK_N = [hx(c) for c in [
    "#a53c99", "#fde7fa", "#fbd6f6", "#f8c5f1", "#f4b4eb", "#f1a5e4", "#ee98df",
    "#eb8cdb", "#e884d7", "#e57ed4", "#e378d1", "#e073ce", "#dd6ecb", "#da69c8",
    "#d764c6", "#d35fc2", "#cf5abe", "#ca54b8", "#c44db1", "#bc45a8", "#9b348f"]]
PINK_H = [hx(c) for c in [
    "#c95cbb", "#fff2fd", "#fee6fb", "#fcd8f8", "#f9c9f4", "#f7bbef", "#f5aeea",
    "#f2a2e5", "#ef97e0", "#ec8ddb", "#e985d7", "#e67dd3", "#e377d0", "#e072cd",
    "#dd6dca", "#da68c7", "#d663c4", "#d15ec0", "#cc58bb", "#c651b5", "#a53c99"]]
PINK_P = [hx(c) for c in [
    "#8e2f84", "#b54aa8", "#c65cba", "#d169c4", "#d974cc", "#df7dd2", "#e385d6",
    "#e68cd9", "#e992dc", "#eb97de", "#ed9be0", "#ee9fe2", "#efa2e4", "#f0a5e5",
    "#f1a8e6", "#f2abe7", "#f3aee8", "#f4b1e9", "#f5b5eb", "#f7bced", "#fbd3f5"]]
PINK_PALE = [hx(c) for c in [
    "#b987b1", "#fff6fe", "#fcebf9", "#f9dff5", "#f6d4f1", "#f3caed", "#f0c1e9",
    "#eebbe6", "#ecb6e4", "#eab1e1", "#e8addf", "#e6a9dd", "#e4a5db", "#e2a1d9",
    "#e09dd7", "#de99d5", "#dc96d3", "#da92d0", "#d78ece", "#d38acb", "#b987b1"]]
PINK_PALE_P = [hx(c) for c in [
    "#9f6e98", "#c99fc2", "#d3accd", "#dab5d4", "#debad8", "#e1bfdb", "#e3c3dd",
    "#e5c7df", "#e7cae1", "#e9cde3", "#eacfe4", "#ecd2e6", "#edd4e8", "#eed6e9",
    "#efd8ea", "#f0daec", "#f1dced", "#f2deee", "#f3e0ef", "#f5e4f1", "#fbeff9"]]
ROSE_N = [hx(c) for c in [
    "#a52a5c", "#ffe0ec", "#ffc9dd", "#ffb3d0", "#fda0c2", "#f98fb6", "#f681ab",
    "#f375a2", "#ef6b9a", "#ec6294", "#e95b8f", "#e6558b", "#e35087", "#df4b83",
    "#dc4680", "#d8427c", "#d33d78", "#cd3873", "#c6336d", "#bd2d66", "#8f1942"]]
ROSE_H = [hx(c) for c in [
    "#c13a70", "#fff0f6", "#ffe0eb", "#ffcee0", "#ffbcd4", "#ffacc9", "#fd9dbf",
    "#fa90b6", "#f785ad", "#f47ca6", "#f174a0", "#ee6d9b", "#eb6697", "#e86093",
    "#e55a8f", "#e2558b", "#de4f87", "#d94982", "#d3437c", "#cc3d76", "#a52a5c"]]
ROSE_P = [hx(c) for c in [
    "#8f1942", "#ad2752", "#bb335f", "#c73e6b", "#d04775", "#d64f7d", "#db5684",
    "#df5c89", "#e2628e", "#e56793", "#e76b96", "#e96f99", "#ea729c", "#ec769e",
    "#ed79a1", "#ee7ca3", "#f080a6", "#f184a9", "#f289ad", "#f490b2", "#f9a8c3"]]
ROSE_PALE = [hx(c) for c in [
    "#b987a4", "#fff4fa", "#fce6f1", "#f9d8e8", "#f6ccdf", "#f3c1d7", "#f0b8d0",
    "#eeb1ca", "#ecacc6", "#eaa7c2", "#e8a3be", "#e69fbb", "#e49bb8", "#e297b5",
    "#e093b2", "#de90af", "#dc8cac", "#da88a8", "#d784a5", "#d380a1", "#b987a4"]]
ROSE_PALE_P = [hx(c) for c in [
    "#96627f", "#c59ab4", "#d0a6bf", "#d7afc7", "#dcb5cc", "#dfbad0", "#e2bfd4",
    "#e4c3d7", "#e6c7da", "#e8cadd", "#e9cddf", "#ebd0e1", "#ecd2e3", "#edd5e5",
    "#eed7e7", "#efd9e9", "#f0dbeb", "#f1deed", "#f2e1ef", "#f4e5f2", "#faeff8"]]

GLYPH_WHITE = (255, 255, 255)
SHADOW_PINK = (107, 31, 99, 185)
SHADOW_ROSE = (122, 16, 56, 185)
SHADOW_PALE = (122, 70, 114, 190)


def glyph_paint(kind, overlay, x0, y0, S, color, shift=0.0):
    """Draw a window-control glyph in a 21x21 local button box at hi-res."""
    d = ImageDraw.Draw(overlay)

    def P(x, y):
        return ((x0 + x) * S, (y0 + y + shift) * S)

    if kind == "close":
        w = int(round(2.35 * S))
        for (a, b) in [((5.4, 5.4), (14.6, 14.6)), ((14.6, 5.4), (5.4, 14.6))]:
            p0, p1 = P(*a), P(*b)
            d.line([p0, p1], fill=color, width=w)
            for p in (p0, p1):
                r = w / 2
                d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=color)
    elif kind == "maximize":
        w = int(round(1.7 * S))
        a = P(5.0, 5.0)
        b = P(15.0, 15.0)
        d.rectangle([a[0], a[1], b[0], b[1]], outline=color, width=w)
        # thick title bar at the top of the glyph
        a2 = P(5.9, 5.9)
        b2 = P(14.1, 7.9)
        d.rectangle([a2[0], a2[1], b2[0], b2[1]], fill=color)
    elif kind == "minimize":
        w = int(round(2.7 * S))
        p0, p1 = P(6.0, 14.6), P(14.0, 14.6)
        d.line([p0, p1], fill=color, width=w)
        for p in (p0, p1):
            r = w / 2
            d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=color)
    elif kind == "restore":
        w = int(round(1.55 * S))
        # back window
        a = P(8.6, 4.2)
        b = P(15.6, 11.2)
        d.rectangle([a[0], a[1], b[0], b[1]], outline=color, width=w)
        # front window (erase back-window lines behind it)
        af = P(4.2, 8.0)
        bf = P(12.2, 15.8)
        d.rectangle([af[0], af[1], bf[0], bf[1]], fill=(0, 0, 0, 0))
        d.rectangle([af[0], af[1], bf[0], bf[1]], outline=color, width=w)
        at = P(5.1, 8.9)
        bt = P(11.3, 10.6)
        d.rectangle([at[0], at[1], bt[0], bt[1]], fill=color)


def make_title_button(kind, state, w=23):
    h, half = 52, 26
    active = state in ("A", "O")
    title = TITLE_ACTIVE if active else TITLE_INACTIVE
    im = Image.new("RGBA", (w, h), (0, 0, 0, 255))
    px = im.load()
    for y in range(h):
        c = title[y % half]
        for x in range(w):
            px[x, y] = (*c, 255)
    if kind == "menu":
        return im
    xoff = 9 if kind == "minimize" else 0
    bx, by, bw, bh = xoff + 1, 2, 21, 21
    S = 8
    for half_idx in (0, 1):
        pressed = half_idx == 1
        if kind == "close":
            if state == "I":
                pal = ROSE_PALE_P if pressed else ROSE_PALE
            elif state == "O":
                pal = ROSE_P if pressed else ROSE_H
            else:
                pal = ROSE_P if pressed else ROSE_N
            border = pal[0]
            shadow = SHADOW_ROSE
        else:
            if state == "I":
                pal = PINK_PALE_P if pressed else PINK_PALE
            elif state == "O":
                pal = PINK_P if pressed else PINK_H
            else:
                pal = PINK_P if pressed else PINK_N
            border = pal[0]
            shadow = SHADOW_PALE if state == "I" else SHADOW_PINK
        top = half_idx * half + by
        W, H = bw * S, bh * S
        # background (titlebar) rows behind the button
        bg = Image.new("RGB", (W, H))
        bgd = ImageDraw.Draw(bg)
        for yy in range(H):
            cy = top + yy // S
            bgd.line([(0, yy), (W, yy)], fill=title[cy % half])
        # button gradient
        grad = Image.new("RGB", (W, H))
        gd = ImageDraw.Draw(grad)
        for yy in range(H):
            c = interp_pal(pal, yy / (H - 1))
            gd.line([(0, yy), (W, yy)], fill=c)
        mask = Image.new("L", (W, H), 0)
        md = ImageDraw.Draw(mask)
        rad = 4 * S
        md.rounded_rectangle([0, 0, W - 1, H - 1], radius=rad, fill=255)
        canvas = Image.composite(grad, bg, mask)
        cd = ImageDraw.Draw(canvas)
        cd.rounded_rectangle([0, 0, W - 1, H - 1], radius=rad, outline=border, width=S)
        # glyph overlay: shadow then main
        shift = 1.0 if pressed else 0.0
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        glyph_paint(kind, ov, 0, 0, S, shadow, shift + 1.0)
        ov_main = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        glyph_paint(kind, ov_main, 0, 0, S, (*GLYPH_WHITE, 255), shift)
        # for restore, erase-back fill should reveal the button, do it via alpha trick:
        if kind == "restore":
            # redraw front window fill with button gradient colour at its rows
            od = ImageDraw.Draw(ov)
            af = ((4.2) * S, (8.0 + shift) * S)
            bf = ((12.2) * S, (15.8 + shift) * S)
            od.rectangle([af[0], af[1], bf[0], bf[1]], fill=(0, 0, 0, 0))
        canvas = canvas.convert("RGBA")
        canvas.alpha_composite(ov)
        canvas.alpha_composite(ov_main)
        canvas = canvas.convert("RGB").resize((bw, bh), Image.LANCZOS)
        im.paste(canvas, (bx, top))
    return im


# ---------------------------------------------------------------- titlebars
for nm in ["titleAB", "titleAT", "titleAL", "titleAR", "titleAM", "titleAP", "titleAS"]:
    save_rgb(nm + ".xpm", TITLE_ACTIVE)
for nm in ["titleIB", "titleIT", "titleIL", "titleIR", "titleIM", "titleIP", "titleIS"]:
    save_rgb(nm + ".xpm", TITLE_INACTIVE)

# ---------------------------------------------------------------- title buttons
for state in ["A", "I", "O"]:
    for kind, w in [("close", 23), ("maximize", 23), ("minimize", 32), ("restore", 23), ("menuButton", 26)]:
        k = "menu" if kind == "menuButton" else kind
        save_img(f"{kind}{state}.xpm", make_title_button(k, state, w))


# ---------------------------------------------------------------- frames
def make_corner(top=True, left=True, active=True, S=8):
    W = H = 30
    b = B_ACT if active else B_INA
    title = TITLE_ACTIVE if active else TITLE_INACTIVE
    big = Image.new("RGB", (W * S, H * S), b["out"])
    d = ImageDraw.Draw(big)
    rad0 = 6 * S
    # border layers
    for inset, key in [(1, "hi"), (2, "mid"), (3, "inn")]:
        r = max(6 - inset, 1) * S
        d.rounded_rectangle([inset * S, inset * S, W * S - 1 - inset * S, H * S - 1 - inset * S],
                            radius=r, fill=b[key])
    # interior: titlebar gradient
    for yy in range(4 * S, H * S):
        row = min(25, (yy - 4 * S) // S)
        d.line([(4 * S, yy), (W * S - 1, yy)], fill=title[row])
    mask = Image.new("L", (W * S, H * S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, W * S - 1, H * S - 1], radius=rad0, fill=255)
    if not left:
        big = big.transpose(Image.FLIP_LEFT_RIGHT)
        mask = mask.transpose(Image.FLIP_LEFT_RIGHT)
    if not top:
        big = big.transpose(Image.FLIP_TOP_BOTTOM)
        mask = mask.transpose(Image.FLIP_TOP_BOTTOM)
    rgb = big.resize((W, H), Image.LANCZOS)
    a = mask.resize((W, H), Image.LANCZOS)
    out = rgb.convert("RGBA")
    out.putalpha(a.point(lambda v: 255 if v >= 128 else 0))
    return out


def make_small_corner(left=True, bottom=True, active=True):
    b = B_ACT if active else B_INA
    O, HI, MID = b["out"], b["hi"], b["mid"]
    if bottom and left:
        pat = [[O, HI, MID, O], [O, HI, MID, MID], [O, HI, HI, HI], [O, O, O, O]]
    elif bottom and not left:
        pat = [[O, MID, HI, O], [MID, MID, HI, O], [HI, HI, HI, O], [O, O, O, O]]
    elif top and left:
        pat = [[O, O, O, O], [O, HI, HI, HI], [O, HI, MID, MID], [O, HI, MID, O]]
    else:
        pat = [[O, O, O, O], [HI, HI, HI, O], [MID, MID, HI, O], [O, MID, HI, O]]
    im = Image.new("RGB", (4, 4))
    px = im.load()
    for y in range(4):
        for x in range(4):
            px[x, y] = pat[y][x]
    return im


def frame_set(prefix, active):
    b = B_ACT if active else B_INA
    # strips (frame + A/I + T/B/L/R)
    save_rgb(prefix + "T.xpm", [b["out"], b["hi"], b["mid"], b["inn"]])
    save_rgb(prefix + "B.xpm", [b["inn"], b["mid"], b["hi"], b["out"]])
    al = Image.new("RGB", (4, 1))
    ar = Image.new("RGB", (4, 1))
    for x, c in enumerate([b["out"], b["hi"], b["mid"], b["inn"]]):
        al.putpixel((x, 0), c)
    for x, c in enumerate([b["inn"], b["mid"], b["hi"], b["out"]]):
        ar.putpixel((x, 0), c)
    save_img(prefix + "L.xpm", al)
    save_img(prefix + "R.xpm", ar)
    # 30x30 corners
    save_img(prefix + "TL.xpm", make_corner(True, True, active))
    save_img(prefix + "TR.xpm", make_corner(True, False, active))
    # 4x4 corners
    save_img(prefix + "BL.xpm", make_small_corner(True, True, active))
    save_img(prefix + "BR.xpm", make_small_corner(False, True, active))


for prefix, active in [("frameA", True), ("frameI", False), ("dframeA", True), ("dframeI", False)]:
    frame_set(prefix, active)

# ---------------------------------------------------------------- gradients / UI
save_rgb("buttonA.xpm", [hx(c) for c in [
    "#a53c99", "#fde7fa", "#fbd6f6", "#f8c5f1", "#f4b4eb", "#f1a5e4", "#ee98df",
    "#eb8cdb", "#e884d7", "#e57ed4", "#e378d1", "#e073ce", "#dd6ecb", "#da69c8",
    "#d764c6", "#d35fc2", "#cf5abe", "#ca54b8", "#c44db1", "#be47aa", "#b740a1",
    "#ae3898", "#a5318e", "#8e2f84"]])
save_rgb("buttonI.xpm", [hx(c) for c in [
    "#b987b1", "#fff6fe", "#fcebf9", "#f9dff5", "#f6d4f1", "#f3caed", "#f0c1e9",
    "#eebbe6", "#ecb6e4", "#eab1e1", "#e8addf", "#e6a9dd", "#e4a5db", "#e2a1d9",
    "#e09dd7", "#de99d5", "#dc96d3", "#da92d0", "#d78ece", "#d48bcc", "#d187c9",
    "#cd83c5", "#c87ec0", "#b987b1"]])
save_rgb("menubg.xpm", [hx(c) for c in [
    "#fff9fe", "#fef4fc", "#fceefa", "#fae8f7", "#f8e2f5", "#f6dcf2",
    "#f3d5ef", "#f1cfec", "#eec8e8", "#ebc1e5", "#e7bae1"]])
save_rgb("menusel.xpm", [hx("#ec96e0")])
save_rgb("menubg-gray.xpm", [hx("#f3e8f1")])
save_rgb("dialogbg.xpm", [hx("#f9e9f5")])
sw = Image.new("RGB", (2, 2))
sw.putpixel((0, 0), hx("#fdf3fb"))
sw.putpixel((1, 0), hx("#f6dbf2"))
sw.putpixel((0, 1), hx("#f6dbf2"))
sw.putpixel((1, 1), hx("#eec8e8"))
save_img("switchbg.xpm", sw)

# ---------------------------------------------------------------- taskbar
TASKBAR_BG = multi_stop([
    (0.00, "#b04aa4"), (0.02, "#fbe4f8"), (0.04, "#fff2fd"), (0.10, "#fbddf6"),
    (0.20, "#f6c9f0"), (0.35, "#f0b3e6"), (0.55, "#e99ddc"), (0.75, "#e18cd3"),
    (0.90, "#d679c9"), (0.97, "#ca66bd"), (1.00, "#a8459b")], 53)
save_rgb("taskbar/taskbarbg.xpm", TASKBAR_BG)
save_rgb("taskbarbg.xpm", TASKBAR_BG)

TASKBUTTON_BG = [hx(c) for c in [
    "#b987b1", "#fff5fd", "#fcebf9", "#f9e0f5", "#f6d5f1", "#f3cbec", "#f0c2e8",
    "#eebce5", "#ecb7e2", "#eab2e0", "#e8aedd", "#e6aadb", "#e4a6d9", "#e2a2d7",
    "#e09fd5", "#de9bd3", "#dc98d1", "#da94ce", "#d791cc", "#d38dca", "#b987b1"]]
TASKBUTTON_ACTIVE = [hx(c) for c in [
    "#6f1267", "#f3a8e8", "#ea8ddb", "#e27dd4", "#dc70cd", "#d665c7", "#d05bc1",
    "#cb53bc", "#c64cb6", "#c246b1", "#be40ad", "#ba3ba8", "#b636a4", "#b2329f",
    "#ae2e9b", "#aa2a97", "#a62692", "#a2238e", "#9d1f89", "#981c85", "#91187d",
    "#6f1267"]]
TASKBUTTON_MIN = [hx(c) for c in [
    "#a987a4", "#f7eef6", "#f1e4ef", "#eddbe9", "#e9d2e4", "#e6cae0", "#e3c3dc",
    "#e1bdd9", "#dfb9d6", "#ddb5d4", "#dbb2d1", "#d9aecf", "#d7abcd", "#d5a8cb",
    "#d3a5c9", "#d1a2c7", "#cf9fc5", "#cd9cc3", "#cb99c0", "#c996be", "#a987a4"]]
WORKSPACE_BG = [hx(c) for c in [
    "#b987b1", "#fff6fe", "#fcebf9", "#f9dff5", "#f6d4f1", "#f3caed", "#f0c1e9",
    "#eebbe6", "#ecb6e4", "#eab1e1", "#e8addf", "#e6a9dd", "#e4a5db", "#e2a1d9",
    "#e09dd7", "#de99d5", "#dc96d3", "#da92d0", "#d78ece", "#d48bcc", "#d187c9",
    "#cd83c5", "#c87ec0", "#b987b1"]]
WORKSPACE_ACTIVE = [hx(c) for c in [
    "#6f1267", "#f3a8e8", "#ea8ddb", "#e27dd4", "#dc70cd", "#d665c7", "#d05bc1",
    "#cb53bc", "#c64cb6", "#c246b1", "#be40ad", "#ba3ba8", "#b636a4", "#b2329f",
    "#ae2e9b", "#aa2a97", "#a62692", "#a2238e", "#9d1f89", "#981c85", "#91187d",
    "#8a1479", "#831175", "#6f1267"]]
TOOLBUTTON_BG = [hx(c) for c in [
    "#b987b1", "#fff6fe", "#fcebf9", "#f9dff5", "#f6d4f1", "#f3caed", "#f0c1e9",
    "#eebbe6", "#ecb6e4", "#eab1e1", "#e8addf", "#e6a9dd", "#e4a5db", "#e2a1d9",
    "#e09dd7", "#de99d5", "#dc96d3", "#da92d0", "#d78ece", "#d48bcc", "#d187c9",
    "#cd83c5", "#c87ec0", "#b987b1"]]

for nm, rows in [("taskbuttonbg", TASKBUTTON_BG), ("taskbuttonactive", TASKBUTTON_ACTIVE),
                 ("taskbuttonminimized", TASKBUTTON_MIN), ("workspacebuttonbg", WORKSPACE_BG),
                 ("workspacebuttonactive", WORKSPACE_ACTIVE), ("toolbuttonbg", TOOLBUTTON_BG)]:
    save_rgb("taskbar/" + nm + ".xpm", rows)
    save_rgb(nm + ".xpm", rows)


# ---------------------------------------------------------------- taskbar icons
def supersample_icon(draw_fn, size=(20, 20), S=8, bg=None):
    W, H = size[0] * S, size[1] * S
    big = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_fn(big, S)
    rgb = Image.new("RGB", (W, H), bg or (255, 255, 255))
    rgb.paste(big, (0, 0), big)
    out_rgb = rgb.resize(size, Image.LANCZOS)
    a = big.split()[3].resize(size, Image.LANCZOS)
    out = out_rgb.convert("RGBA")
    out.putalpha(a.point(lambda v: 255 if v >= 128 else 0))
    return out


def draw_sparkle(d, cx, cy, r, fill, outline=None, S=1):
    """4-point sparkle star."""
    pts = []
    for i in range(8):
        ang = -math.pi / 2 + i * math.pi / 4
        rr = r if i % 2 == 0 else r * 0.30
        pts.append((cx + math.cos(ang) * rr, cy + math.sin(ang) * rr))
    if outline:
        d.polygon(pts, fill=outline)
        inner = [((x - cx) * 0.78 + cx, (y - cy) * 0.78 + cy) for x, y in pts]
        d.polygon(inner, fill=fill)
    else:
        d.polygon(pts, fill=fill)


def draw_desktop(big, S):
    d = ImageDraw.Draw(big)
    W, H = 20 * S, 20 * S
    # window/monitor
    x0, y0, x1, y1 = 2 * S, 3 * S, 18 * S, 17 * S
    r = 2.5 * S
    # gradient body
    body = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(body)
    for yy in range(int(y0), int(y1) + 1):
        t = (yy - y0) / (y1 - y0)
        c = mix(hx("#fbe0f7"), hx("#e07dd2"), t)
        bd.line([(x0, yy), (x1, yy)], fill=(*c, 255))
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle([x0, y0, x1, y1], radius=r, fill=255)
    big.paste(body, (0, 0), m)
    # title strip
    ts = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(ts)
    for yy in range(int(y0), int(y0 + 4.2 * S) + 1):
        t = (yy - y0) / (4.2 * S)
        c = mix(hx("#f39fe6"), hx("#c64bb5"), t)
        td.line([(x0, yy), (x1, yy)], fill=(*c, 255))
    m2 = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m2).rounded_rectangle([x0, y0, x1, y1], radius=r, fill=255)
    big.paste(ts, (0, 0), Image.composite(m2, Image.new("L", (W, H), 0),
                                          Image.new("L", (W, H), 0)))
    # simpler: draw title strip clipped by rounded top mask
    topmask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(topmask).rounded_rectangle([x0, y0, x1, y1], radius=r, fill=255)
    strip = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(strip)
    for yy in range(int(y0), int(y0 + 4.5 * S)):
        t = (yy - y0) / (4.5 * S)
        c = mix(hx("#f6b0ec"), hx("#c64bb5"), t)
        sd.line([(x0, yy), (x1, yy)], fill=(*c, 255))
    clip = Image.new("L", (W, H), 0)
    ImageDraw.Draw(clip).rectangle([x0, y0, x1, y0 + 4.5 * S], fill=255)
    clip = Image.composite(clip, Image.new("L", (W, H), 0), topmask)
    big.paste(strip, (0, 0), clip)
    d = ImageDraw.Draw(big)
    # outline
    d.rounded_rectangle([x0, y0, x1, y1], radius=r, outline=hx("#8e2f84") + (255,), width=int(1.2 * S))
    d.line([(x0 + 1.2 * S, y0 + 4.5 * S), (x1 - 1.2 * S, y0 + 4.5 * S)],
           fill=hx("#8e2f84") + (255,), width=int(1.0 * S))
    # highlight
    d.line([(x0 + 1.5 * S, y0 + 1.4 * S), (x1 - 1.5 * S, y0 + 1.4 * S)],
           fill=(255, 255, 255, 150), width=int(0.9 * S))
    # yellow sparkle on the screen
    draw_sparkle(d, 10 * S, 10.7 * S, 3.6 * S, hx("#ffe45c") + (255,), hx("#c9971a") + (255,))


def draw_windows(big, S):
    d = ImageDraw.Draw(big)
    W, H = 20 * S, 20 * S

    def win(x0, y0, x1, y1, c_top, c_bot, r=2.2, clip_top=None):
        nonlocal big
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=r * S, fill=255)
        body = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        bd = ImageDraw.Draw(body)
        for yy in range(int(y0 * S), int(y1 * S) + 1):
            t = (yy - y0 * S) / ((y1 - y0) * S)
            c = mix(hx(c_top), hx(c_bot), t)
            bd.line([(x0 * S, yy), (x1 * S, yy)], fill=(*c, 255))
        big.paste(body, (0, 0), m)
        # title strip
        strip = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(strip)
        th = 3.4
        for yy in range(int(y0 * S), int((y0 + th) * S)):
            t = (yy - y0 * S) / (th * S)
            c = mix(hx("#f8b6ee"), hx("#c64bb5"), t)
            sd.line([(x0 * S, yy), (x1 * S, yy)], fill=(*c, 255))
        clip = Image.new("L", (W, H), 0)
        ImageDraw.Draw(clip).rectangle([x0 * S, y0 * S, x1 * S, (y0 + th) * S], fill=255)
        clip = Image.composite(clip, Image.new("L", (W, H), 0), m)
        big.paste(strip, (0, 0), clip)
        d2 = ImageDraw.Draw(big)
        d2.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=r * S,
                             outline=hx("#7a246f") + (255,), width=int(1.15 * S))
        d2.line([(x0 * S + 1.2 * S, y0 * S + 1.3 * S), (x1 * S - 1.2 * S, y0 * S + 1.3 * S)],
                fill=(255, 255, 255, 140), width=int(0.8 * S))

    # back window then front window
    win(6.0, 2.2, 17.2, 12.6, "#fbe6f8", "#eab6e2")
    win(2.2, 6.2, 13.4, 17.2, "#fbd2f5", "#d96ac9")


def draw_start(with_text=True, W=56, H=20, S=8):
    Wb, Hb = W * S, H * S
    pal = [hx(c) for c in [
        "#8e2f84", "#ffe3fa", "#fdd0f7", "#f9b4ef", "#f49ee6", "#ef8bdf", "#ea7bd8",
        "#e56dd3", "#e061ce", "#db56c8", "#d64dc2", "#d045bc", "#ca3eb6", "#c338af",
        "#bc32a8", "#b42da1", "#ac289a", "#a22392", "#99208a", "#7c1a70"]]
    grad = Image.new("RGB", (Wb, Hb))
    gd = ImageDraw.Draw(grad)
    for yy in range(Hb):
        c = interp_pal(pal, yy / (Hb - 1))
        gd.line([(0, yy), (Wb, yy)], fill=c)
    mask = Image.new("L", (Wb, Hb), 0)
    md = ImageDraw.Draw(mask)
    rad = 9 * S
    md.rounded_rectangle([0, 0, Wb - 1, Hb - 1], radius=rad, fill=255)
    canvas = Image.new("RGB", (Wb, Hb), hx("#7c1a70"))
    canvas.paste(grad, (0, 0), mask)
    cd = ImageDraw.Draw(canvas)
    cd.rounded_rectangle([0, 0, Wb - 1, Hb - 1], radius=rad, outline=hx("#7c1a70"), width=S)
    # inner top highlight arc
    cd.rounded_rectangle([S, S, Wb - 1 - S, Hb - 1 - S], radius=rad - S,
                         outline=hx("#ffe9fb"), width=max(1, S // 2))
    # repaint lower part of inner outline so only top highlight remains
    cd.rectangle([S + 1, Hb // 2, Wb - 1 - S - 1, Hb - 1 - S - 1], fill=None)
    ov = Image.new("RGBA", (Wb, Hb), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    if with_text:
        # sparkle star (ties in with Tux's yellow wand star)
        draw_sparkle(od, 12.2 * S, 10.2 * S, 4.6 * S, hx("#ffe45c") + (255,), hx("#b8860b") + (255,))
        draw_sparkle(od, 16.8 * S, 5.8 * S, 1.7 * S, hx("#fff3a0") + (255,), hx("#c9971a") + (200,))
        font_path = "/usr/share/fonts/TTF/DejaVuSans-BoldOblique.ttf"
        fs = int(11.6 * S)
        font = ImageFont.truetype(font_path, fs)
        text = "Start"
        tb = od.textbbox((0, 0), text, font=font)
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        tx = int(21.0 * S)
        ty = int((Hb - th) / 2 - tb[1] - 0.2 * S)
        od.text((tx + int(0.9 * S), ty + int(1.0 * S)), text, font=font, fill=(107, 21, 95, 170))
        od.text((tx, ty), text, font=font, fill=(255, 255, 255, 255))
    canvas_rgba = canvas.convert("RGBA")
    canvas_rgba.alpha_composite(ov)
    # downsample, threshold alpha
    rgb = canvas_rgba.convert("RGB").resize((W, H), Image.LANCZOS)
    a = mask.resize((W, H), Image.LANCZOS)
    out = rgb.convert("RGBA")
    out.putalpha(a.point(lambda v: 255 if v >= 128 else 0))
    return out


save_img("taskbar/icewm.xpm", draw_start(True))
save_img("taskbar/green.xpm", draw_start(False))
save_img("taskbar/desktop.xpm", supersample_icon(draw_desktop))
win_icon = supersample_icon(draw_windows)
save_img("taskbar/windows.xpm", win_icon)
save_img("taskbar/windows-transparent.xpm", win_icon)

print("generated", OUT)
