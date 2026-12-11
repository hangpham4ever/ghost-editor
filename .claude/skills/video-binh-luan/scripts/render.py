"""Dựng hình video bình luận khổ 3:4.
Dùng: render.py CONFIG WORKDIR info | stills OUTDIR t1 t2 ... | part I0 I1 OUT.mp4 | timeline"""
import os, sys, json, math, subprocess, functools
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from common import load
CFG, SEGMENTS = load(sys.argv[1]); WORK = sys.argv[2]
FD = os.environ.get("VBL_FONTS", os.path.join(D, "..", "fonts"))
W, H, FPS = 1080, 1440, 30
GOLD = (236, 196, 110); CREAM = (250, 243, 228); MUTED = (215, 205, 185)

@functools.lru_cache(None)
def F(name, size): return ImageFont.truetype(os.path.join(FD, name), size)
XB = lambda s: F("BeVietnamPro-ExtraBold.ttf", s)
BD = lambda s: F("BeVietnamPro-Bold.ttf", s)
RG = lambda s: F("BeVietnamPro-Regular.ttf", s)
@functools.lru_cache(None)
def serif(s, wght=700):
    f = ImageFont.truetype(os.path.join(FD, "NotoSerif.ttf"), s)
    f.set_variation_by_axes([wght, 100]); return f
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def back(x):
    x = max(0, min(1, x)); c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

@functools.lru_cache(None)
def IMG(path): return Image.open(path).convert("RGB")
def cover(img, w, h, cx=0.5, cy=0.5):
    s = max(w / img.width, h / img.height)
    im = img.resize((math.ceil(img.width * s), math.ceil(img.height * s)), Image.LANCZOS)
    x = int((im.width - w) * cx); y = int((im.height - h) * cy)
    return im.crop((x, y, x + w, y + h))

PHOTO = IMG(CFG["photo"]); FX = CFG.get("photo_focus_x", 0.6)
BG = cover(PHOTO, W, H, FX).filter(ImageFilter.GaussianBlur(30))
BG = Image.blend(BG, Image.new("RGB", (W, H), (18, 16, 22)), 0.74)
PH_H = int(H * 1.15); PH_W = int(PHOTO.width * PH_H / PHOTO.height)
BIG = PHOTO.resize((PH_W, PH_H), Image.LANCZOS)
PORTRAIT = PHOTO.crop(tuple(CFG["portrait_box"]))

def rounded(img, r, border=None, bw=4):
    m = Image.new("L", img.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, img.width - 1, img.height - 1), r, fill=255)
    out = img.convert("RGBA"); out.putalpha(m)
    if border: ImageDraw.Draw(out).rounded_rectangle((0, 0, img.width - 1, img.height - 1), r, outline=border, width=bw)
    return out
@functools.lru_cache(64)
def _shadow(w, h, r=26, blur=26, alpha=150):
    sh = Image.new("L", (w + blur * 4, h + blur * 4), 0)
    ImageDraw.Draw(sh).rounded_rectangle((blur * 2, blur * 2, blur * 2 + w, blur * 2 + h), r, fill=alpha)
    return sh.filter(ImageFilter.GaussianBlur(blur))
def shadow(canvas, box, off=12):
    x0, y0, x1, y1 = box; canvas.paste((0, 0, 0), (x0 - 52, y0 - 52 + off), _shadow(x1 - x0, y1 - y0))

# ---------- timeline ----------
TITLE_LINES = CFG["title_lines"]
SUBTITLE = CFG.get("subtitle", "")
SUB_DT = 0.04
SEGS = []; t = 0.8; prev = None
for sid, spk, text, card in SEGMENTS:
    words = json.load(open(f"{WORK}/audio/{sid}.json"))
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{WORK}/audio/{sid}.mp3"]))
    if prev is not None:
        if prev["id"] == "title": t += 0.15 + len(SUBTITLE) * SUB_DT + 0.4
        elif card == "outro": t += 1.7
        else:
            ty = lambda c: CFG["cards"].get(c, {}).get("type")
            flow = ty(card) in ("scroll", "typeset") and ty(prev["card"]) in ("scroll", "typeset")
            t += 1.1 if (card != prev["card"] and not flow) else 0.55
    s = dict(id=sid, spk=spk, text=text, card=card, start=t, dur=dur, words=words)
    SEGS.append(s); t += dur; prev = s
SEG = {s["id"]: s for s in SEGS}
FIRST_MAIN = next(s for s in SEGS if s["card"] not in ("intro", "outro"))
LAST_MAIN_END = max(s["start"] + s["dur"] for s in SEGS if s["card"] != "outro")

def sync_chars(lines, seg):
    """Mỗi ký tự hiện ra đúng lúc từ của nó được đọc (số từ trên chữ phải bằng số từ đọc)."""
    words = seg["words"]; st = seg["start"]; k = 0; out = []; last = st
    for line in lines:
        times = []; toks = line.split(" ")
        for ti, tok in enumerate(toks):
            if k < len(words): w0, w1 = st + words[k][0], st + words[k][1]
            else: w0, w1 = last + 0.05, last + 0.3
            for j in range(len(tok)): times.append(w0 + (w1 - w0) * 0.85 * j / max(1, len(tok)))
            last = w1; k += 1
            if ti < len(toks) - 1: times.append(w1)
        out.append(times)
    return out
def even_chars(lines, t0, dt=0.045, gap=0.35):
    out = []; t = t0
    for line in lines:
        ts = []
        for _ in line: ts.append(t); t += dt
        out.append(ts); t += gap
    return out

TITLE_CHAR_T = sync_chars(TITLE_LINES, SEG["title"])
T_TITLE_DONE = TITLE_CHAR_T[-1][-1]
T_SUB0 = SEG["title"]["start"] + SEG["title"]["dur"] + 0.15
SUB_T = [T_SUB0 + i * SUB_DT for i in range(len(SUBTITLE))]
INTRO_END = FIRST_MAIN["start"] - 1.1
OUTRO = (SEG["outro"]["start"] if "outro" in SEG else LAST_MAIN_END + 1.7) - 0.9

STYLE = {"big": (("serif", 74, 700), GOLD, 90), "mid": (("serif", 46, 500), CREAM, 58), "small": (("serif", 40, 600), CREAM, 54)}
OUTRO_LINES = []
ys = []; y = 0; prevst = None
for ln in CFG.get("outro_lines", []):
    st = ln.get("style", "mid")
    if prevst and st != prevst and st != "mid": y += 34 if st == "big" else 44
    ys.append(y); y += STYLE[st][2]; prevst = st
top = 1230 - y
for ln, yy in zip(CFG.get("outro_lines", []), ys):
    font, col, _ = STYLE[ln.get("style", "mid")]
    OUTRO_LINES.append((ln["text"], font, col, top + yy))
if "outro" in SEG: OUTRO_CHAR_T = sync_chars([l[0] for l in OUTRO_LINES], SEG["outro"]); t_after = SEG["outro"]["start"] + SEG["outro"]["dur"] + 0.3
else: OUTRO_CHAR_T = even_chars([l[0] for l in OUTRO_LINES], OUTRO + 0.9); t_after = (OUTRO_CHAR_T[-1][-1] if OUTRO_CHAR_T else OUTRO + 1) + 0.3
if CFG.get("signature"):
    OUTRO_LINES.append((CFG["signature"], ("rg", 28, 0), MUTED, 1290))
    OUTRO_CHAR_T.append([t_after + i * SUB_DT for i in range(len(CFG["signature"]))])
TOTAL = (OUTRO_CHAR_T[-1][-1] if OUTRO_CHAR_T else OUTRO + 3) + 4.5
_pairs = []
for line, ts in zip(TITLE_LINES, TITLE_CHAR_T): _pairs += list(zip(ts, line))
_pairs += list(zip(SUB_T, SUBTITLE))
for (line, *_), ts in zip(OUTRO_LINES, OUTRO_CHAR_T): _pairs += list(zip(ts, line))
ALL_KEYS = [k for k, c in _pairs if c != " "]; SPACE_KEYS = [k for k, c in _pairs if c == " "]

def seg_at(t):
    cur = None
    for s in SEGS:
        if t >= s["start"] - 0.6: cur = s
    return cur

# ---------- phụ đề ----------
def attach_punct(seg):
    txt = seg["text"]; pos = 0; spans = []
    for w in seg["words"]:
        i = txt.find(w[2], pos)
        if i < 0 or i - pos > 40: spans.append(None); continue
        spans.append(i); pos = i + len(w[2])
    for k, w in enumerate(seg["words"]):
        if spans[k] is None: continue
        nxt = next((spans[j] for j in range(k + 1, len(spans)) if spans[j] is not None), len(txt))
        w[2] = txt[spans[k]:nxt].strip()
def chunks(seg):
    attach_punct(seg); out, cur, n = [], [], 0
    for w in seg["words"]:
        cur.append(w); n += len(w[2]) + 1
        if n > 52 or (n > 20 and w[2][-1:] in ",.?:!…;"): out.append(cur); cur, n = [], 0
    if cur: out.append(cur)
    return out
for s in SEGS: s["chunks"] = chunks(s)
CAPF = BD(46)
def wrap_words(words, font, maxw):
    lines, cur = [], []
    for w in words:
        if cur and font.getlength(" ".join(x[2] for x in cur + [w])) > maxw: lines.append(cur); cur = [w]
        else: cur.append(w)
    if cur: lines.append(cur)
    return lines
CAP_H = 270
_bar = Image.new("RGBA", (W, CAP_H), (0, 0, 0, 0)); _bd = ImageDraw.Draw(_bar)
for i in range(CAP_H): _bd.line((0, i, W, i), fill=(8, 8, 12, int(225 * min(1, i / 80))))
def draw_caption(img, t):
    s = None
    for x in SEGS:
        if x["id"] not in ("title", "outro") and x["start"] - 0.05 <= t <= x["start"] + x["dur"] + 0.35: s = x
    if not s: return
    lt = t - s["start"]; ch = s["chunks"][0]
    for c in s["chunks"]:
        if lt >= c[0][0] - 0.05: ch = c
    img.paste(_bar, (0, H - CAP_H), _bar)
    d = ImageDraw.Draw(img); sp = CFG["speakers"][s["spk"]]; name = sp["name"]; nf = BD(24)
    py = H - CAP_H + 34
    d.rounded_rectangle((60, py, 60 + nf.getlength(name.upper()) + 34, py + 38), 19, fill=tuple(sp["color"]))
    d.text((77, py + 4), name.upper(), font=nf, fill=(15, 15, 20))
    y = py + 56
    for line in wrap_words(ch, CAPF, W - 120)[:3]:
        x = 60
        for w in line:
            a = ease((lt - w[0] + 0.12) / 0.22)
            if a > 0:
                fill = GOLD if w[0] <= lt <= w[1] + 0.05 else CREAM
                dy = int((1 - a) * 16); colr = tuple(int(c * a + 10 * (1 - a)) for c in fill)
                d.text((x + 2, y + dy + 3), w[2], font=CAPF, fill=(0, 0, 0)); d.text((x, y + dy), w[2], font=CAPF, fill=colr)
            x += CAPF.getlength(w[2] + " ")
        y += 60

# ---------- tựa đề cố định phía trên ----------
HP = 200
PORT_SMALL = rounded(cover(PORTRAIT, HP, HP, 0.5, 0.25), 24, border=GOLD + (255,))
def fit_font(text, maker, size, maxw):
    while maker(size).getlength(text) > maxw: size -= 2
    return maker(size)
HEAD_TOP = " ".join(TITLE_LINES[:-1]); HEAD_BOT = TITLE_LINES[-1]
def draw_header(img, a):
    if a <= 0: return
    oy = int((1 - ease(a)) * -300); x = 280
    shadow(img, (50, 50 + oy, 50 + HP, 50 + HP + oy)); img.paste(PORT_SMALL, (50, 50 + oy), PORT_SMALL)
    d = ImageDraw.Draw(img)
    d.text((x, 62 + oy), HEAD_TOP, font=fit_font(HEAD_TOP, XB, 46, W - x - 50), fill=CREAM)
    d.text((x, 112 + oy), HEAD_BOT, font=fit_font(HEAD_BOT, XB, 64, W - x - 50), fill=GOLD)
    d.line((x, 202 + oy, x + 80, 202 + oy), fill=GOLD, width=4)
    if SUBTITLE: d.text((x, 214 + oy), SUBTITLE, font=fit_font(SUBTITLE, RG, 26, W - x - 50), fill=MUTED)

# ---------- thẻ bình luận ----------
CX0, CY0, CX1, CY1 = 40, 340, 1040, 1150
def fit(im, maxw, maxh):
    s = min(maxw / im.width, maxh / im.height)
    return im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
@functools.lru_cache(None)
def crop_card(card):
    c = CFG["cards"][card]; im = fit(IMG(c["image"]).crop(tuple(c["box"])), CX1 - CX0 - 40, CY1 - CY0 - 40)
    pad = Image.new("RGB", (im.width + 40, im.height + 40), (255, 255, 255)); pad.paste(im, (20, 20))
    return rounded(pad, 24)
EW = CX1 - CX0 - 40; EVH = CY1 - CY0 - 60
@functools.lru_cache(None)
def scroll_src(path, box):
    im = IMG(path).crop(box); s = EW / im.width
    return im.resize((EW, int(im.height * s)), Image.LANCZOS), s
def scroll_target(card):
    c = CFG["cards"][card]; im, s = scroll_src(c["image"], tuple(c["box"]))
    y0, y1 = (v - c["box"][1] for v in c["highlight"])
    return max(0, min(im.height - EVH, (y0 + y1) / 2 * s - EVH / 2))
def scroll_view(card, scroll_y):
    c = CFG["cards"][card]; im, s = scroll_src(c["image"], tuple(c["box"]))
    view = Image.new("RGB", (EW, EVH), (255, 255, 255)); view.paste(im, (0, -int(scroll_y)))
    y0, y1 = (v - c["box"][1] for v in c["highlight"])
    ov = Image.new("RGBA", view.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle((6, y0 * s - scroll_y - 10, EW - 6, y1 * s - scroll_y + 10), 14, fill=(255, 214, 90, 70), outline=(230, 170, 40, 200), width=3)
    view = Image.alpha_composite(view.convert("RGBA"), ov).convert("RGB")
    pad = Image.new("RGB", (EW + 40, EVH + 40), (255, 255, 255)); pad.paste(view, (20, 20))
    return rounded(pad, 24)
@functools.lru_cache(8)
def typeset_card(card, text):
    c = CFG["cards"][card]; w = CX1 - CX0; f = RG(40); lines, cur = [], ""
    for word in text.split():
        tst = (cur + " " + word).strip()
        if f.getlength(tst) > w - 100: lines.append(cur); cur = word
        else: cur = tst
    lines.append(cur)
    im = Image.new("RGB", (w, 160 + len(lines) * 58 + 40), (255, 255, 255)); d = ImageDraw.Draw(im)
    if "avatar" in c:
        av = rounded(IMG(c["avatar"]["image"]).crop(tuple(c["avatar"]["box"])).resize((84, 84), Image.LANCZOS), 42); im.paste(av, (36, 34), av)
    d.text((138, 36), c.get("name", ""), font=BD(34), fill=(5, 5, 5))
    d.text((138, 80), c.get("header", ""), font=RG(24), fill=(110, 110, 115))
    y = 150
    for ln in lines: d.text((50, y), ln, font=f, fill=(20, 20, 25)); y += 58
    return rounded(im, 24)
def draw_card(img, t, s):
    card = s["card"]; c = CFG["cards"][card]
    first = next(x for x in SEGS if x["card"] == card)
    ct = t - (first["start"] - 0.9); a = back(ct / 0.6) if ct < 0.6 else 1
    if c["type"] == "crop": im = crop_card(card)
    elif c["type"] == "scroll":
        target = scroll_target(card)
        i = SEGS.index(first); pc = SEGS[i - 1]["card"] if i > 0 else None
        if pc in CFG["cards"] and CFG["cards"][pc]["type"] == "scroll" and CFG["cards"][pc]["image"] == c["image"]:
            pt = scroll_target(pc); target = pt + (target - pt) * ease((t - first["start"] + 0.55) / 0.9); a = 1
        im = scroll_view(card, target)
    else: im = typeset_card(card, c.get("text", s["text"]))
    if a != 1:
        sc = 0.85 + 0.15 * a
        im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
        im.putalpha(im.getchannel("A").point(lambda v: int(v * max(0, min(1, a)))))
    x = CX0 + (CX1 - CX0 - im.width) // 2; y = CY0 + 50 + (CY1 - CY0 - 50 - im.height) // 2
    shadow(img, (x, y, x + im.width, y + im.height)); img.paste(im, (x, y), im)
    if c.get("label"): ImageDraw.Draw(img).text((x + 4, y - 42), c["label"], font=BD(26), fill=GOLD)

# ---------- mở đầu / kết ----------
def photo_frame(z, cx=FX):
    w, h = int(W / z), int(H / z)
    x = int(max(0, min(PH_W - w, cx * PH_W - w / 2)))
    return BIG.crop((x, 0, x + w, h)).resize((W, H), Image.BILINEAR)
_g = Image.new("L", (1, H))
for yy in range(H): _g.putpixel((0, yy), int(245 * max(0, (yy - 480) / 640) ** 1.1) if yy > 480 else 0)
GRAD_BOTTOM = _g.resize((W, H))
def typed(d, x, y, text, font, fill, keys_t, t, cursor=True):
    shown = sum(1 for k in keys_t if t >= k)
    if shown == 0: return
    px = x
    for i, ch in enumerate(text[:shown]):
        a = min(1, (t - keys_t[i]) / 0.12); dy = int((1 - a) * 10)
        d.text((px + 3, y + dy + 4), ch, font=font, fill=(0, 0, 0)); d.text((px, y + dy), ch, font=font, fill=fill)
        px += font.getlength(ch)
    if cursor and (shown < len(text) or (t - keys_t[-1] < 0.8 and int(t * 3) % 2 == 0)):
        asc, _ = font.getmetrics(); d.rectangle((px + 4, y + 8, px + 10, y + asc + 4), fill=fill)
NT = len(TITLE_LINES)
TL_FONTS = [fit_font(l, XB, 82, W - 140) for l in TITLE_LINES[:-1]] + [fit_font(TITLE_LINES[-1], XB, 112, W - 140)]
TL_Y = [815 - 95 * (NT - 1 - i) for i in range(NT)]
def intro_frame(t):
    img = photo_frame(1.0 + 0.08 * ease(t / (INTRO_END + 1)))
    img.paste((10, 9, 14), (0, 0), GRAD_BOTTOM); d = ImageDraw.Draw(img)
    for i, (line, ks, y, f) in enumerate(zip(TITLE_LINES, TITLE_CHAR_T, TL_Y, TL_FONTS)):
        last = i == NT - 1
        typed(d, 70, y, line, f, GOLD if last else CREAM, ks, t, cursor=(last and t < T_SUB0) or (not last and t < ks[-1] + 0.1))
    if t > T_TITLE_DONE:
        a = ease((t - T_TITLE_DONE) / 0.5); d.line((72, 958, 72 + int(170 * a), 958), fill=GOLD, width=5)
    if SUBTITLE: typed(d, 72, 978, SUBTITLE, fit_font(SUBTITLE, RG, 36, W - 140), (230, 220, 200), SUB_T, t)
    tag = CFG.get("nametag")
    ts = (SEG["intro"]["start"] if "intro" in SEG else T_SUB0 + 1) - 0.2
    if tag and t > ts:
        a = ease((t - ts) / 0.5)
        tg = Image.new("RGBA", (560, 100), (0, 0, 0, 0)); td = ImageDraw.Draw(tg)
        td.rounded_rectangle((0, 0, 559, 99), 16, fill=(12, 12, 16, int(205 * a))); td.rectangle((0, 0, 8, 99), fill=GOLD + (int(255 * a),))
        td.text((28, 12), tag[0], font=fit_font(tag[0], BD, 32, 510), fill=CREAM + (int(255 * a),))
        if len(tag) > 1: td.text((28, 56), tag[1], font=fit_font(tag[1], RG, 25, 510), fill=MUTED + (int(255 * a),))
        img.paste(tg, (W - 600 + int((1 - a) * 60), 560), tg)
    return img
def main_frame(t):
    img = BG.copy(); s = seg_at(t)
    draw_header(img, (t - INTRO_END) / 0.9)
    if s and s["card"] not in ("intro", "outro"): draw_card(img, t, s)
    return img
def outro_frame(t):
    img = photo_frame(1.0 + 0.05 * ease((t - OUTRO) / 12))
    img = Image.blend(img, Image.new("RGB", (W, H), (8, 8, 12)), 0.2)
    img.paste((10, 9, 14), (0, 0), GRAD_BOTTOM); img.paste((10, 9, 14), (0, 0), GRAD_BOTTOM.point(lambda v: v // 2))
    d = ImageDraw.Draw(img)
    for (text, (kind, size, wg), col, y), ks in zip(OUTRO_LINES, OUTRO_CHAR_T):
        typed(d, 70, y, text, serif(size, wg) if kind == "serif" else RG(size), col, ks, t, cursor=False)
    fade = max(0, (t - (TOTAL - 1.6)) / 1.6)
    if fade > 0: img = Image.blend(img, Image.new("RGB", (W, H)), min(1, fade))
    return img
def frame(t):
    if t < INTRO_END: img = intro_frame(t)
    elif t < INTRO_END + 0.9: img = Image.blend(intro_frame(t), main_frame(t), ease((t - INTRO_END) / 0.9))
    elif t < OUTRO: img = main_frame(t)
    else:
        img = outro_frame(t)
        if t < OUTRO + 0.8: img = Image.blend(main_frame(t), img, ease((t - OUTRO) / 0.8))
    if t < 0.5: img = Image.blend(Image.new("RGB", (W, H)), img, t / 0.5)
    if t < OUTRO: draw_caption(img, t)
    return img
def render_range(i0, i1, out):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(i0, i1): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()

if __name__ == "__main__":
    cmd = sys.argv[3]
    if cmd == "stills":
        out = sys.argv[4]; os.makedirs(out, exist_ok=True)
        for i, tt in enumerate(map(float, sys.argv[5:])): frame(tt).save(f"{out}/khung_{i+1:02d}_{tt:06.1f}s.jpg", quality=90)
    elif cmd == "info":
        for s in SEGS: print(s["id"], s["card"], round(s["start"], 2), round(s["dur"], 2))
        print("INTRO_END", round(INTRO_END, 2), "OUTRO", round(OUTRO, 2), "TOTAL", round(TOTAL, 2))
    elif cmd == "part": render_range(int(sys.argv[4]), int(sys.argv[5]), sys.argv[6])
    elif cmd == "timeline":
        json.dump(dict(segs=[(s["id"], s["start"]) for s in SEGS], keys=ALL_KEYS, spaces=SPACE_KEYS, total=TOTAL), open(f"{WORK}/timeline.json", "w"))
