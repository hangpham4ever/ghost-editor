import os, sys, json, math, subprocess, functools
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from script import SEGMENTS
UP = "/root/.claude/uploads/d86bb537-0c1a-5aed-bbec-cc2e4144c2bb/"
FD = os.path.join(D, "..", "fonts")
W, H, FPS = 1080, 1440, 30
GOLD = (236, 196, 110); CREAM = (250, 243, 228)

@functools.lru_cache(None)
def F(name, size): return ImageFont.truetype(os.path.join(FD, name), size)
XB = lambda s: F("BeVietnamPro-ExtraBold.ttf.ttf", s)
BD = lambda s: F("BeVietnamPro-Bold.ttf.ttf", s)
RG = lambda s: F("BeVietnamPro-Regular.ttf.ttf", s)
@functools.lru_cache(None)
def serif(s, wght=700):
    f = ImageFont.truetype(os.path.join(FD, "NotoSerif.ttf"), s)
    f.set_variation_by_axes([wght, 100]); return f

def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def back(x):
    x = max(0, min(1, x)); c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

# ---------- assets ----------
PHOTO = Image.open(UP + "11d4b919-image.jpg").convert("RGB")
S2 = Image.open(UP + "e75faccd-image.jpg").convert("RGB")
S3 = Image.open(UP + "b93fd5ad-image.jpg").convert("RGB")
CROPS = {"c1": S2.crop((180, 15, 1290, 735)), "c2": S2.crop((260, 770, 1290, 1125)), "c3": S2.crop((260, 1155, 1290, 1455))}
EXPL = S3.crop((260, 0, 1290, 1975))
EPARA = {"e0": (55, 120), "e1": (180, 550), "e2": (600, 790), "e3": (830, 1320), "e4": (1370, 1700)}
AVATAR = S3.crop((276, 12, 350, 86)).resize((84, 84), Image.LANCZOS)

def cover(img, w, h, cx=0.5, cy=0.5):
    s = max(w / img.width, h / img.height)
    im = img.resize((math.ceil(img.width * s), math.ceil(img.height * s)), Image.LANCZOS)
    x = int((im.width - w) * cx); y = int((im.height - h) * cy)
    return im.crop((x, y, x + w, y + h))

BG = cover(PHOTO, W, H, 0.6).filter(ImageFilter.GaussianBlur(30))
BG = Image.blend(BG, Image.new("RGB", (W, H), (18, 16, 22)), 0.74)

# ảnh dọc cho mở đầu/kết: phủ 1.15 lần để Ken Burns
PH_H = int(H * 1.15); PH_W = int(PHOTO.width * PH_H / PHOTO.height)
BIG = PHOTO.resize((PH_W, PH_H), Image.LANCZOS)
PORTRAIT = PHOTO.crop((1130, 60, 2050, 980))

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
    x0, y0, x1, y1 = box; sh = _shadow(x1 - x0, y1 - y0)
    canvas.paste((0, 0, 0), (x0 - 52, y0 - 52 + off), sh)

# ---------- timeline ----------
TITLE_LINES = [("VÌ SAO SƯ PHỤ", 0), ("MANG HỌ THIÊN?", 1)]
SUBTITLE = "Ngô Tuấn Kiệt  »  Thiên Tuấn Kiệt"
SUB_DT = 0.04

SEGS = []
t = 0.8; prev = None
for sid, spk, text, card in SEGMENTS:
    words = json.load(open(f"{D}/audio/{sid}.json"))
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{D}/audio/{sid}.mp3"]))
    if prev is not None:
        if prev["id"] == "title": t += 0.15 + len(SUBTITLE) * SUB_DT + 0.4   # gõ dòng phụ của tựa
        elif card == "outro": t += 1.7
        elif card != prev["card"] and not (card[0] == "e" and prev["card"][0] == "e"): t += 1.1
        else: t += 0.55
    s = dict(id=sid, spk=spk, text=text, card=card, start=t, dur=dur, words=words)
    SEGS.append(s); t += dur; prev = s
SEG = {s["id"]: s for s in SEGS}

def sync_chars(lines, seg):
    """Mỗi ký tự hiện ra đúng lúc từ của nó được đọc."""
    words = seg["words"]; st = seg["start"]; k = 0; out = []; last = st
    for line in lines:
        times = []; toks = line.split(" ")
        for ti, tok in enumerate(toks):
            if k < len(words): w0, w1 = st + words[k][0], st + words[k][1]
            else: w0, w1 = last + 0.05, last + 0.3
            n = max(1, len(tok))
            for j in range(len(tok)): times.append(w0 + (w1 - w0) * 0.85 * j / n)
            last = w1; k += 1
            if ti < len(toks) - 1: times.append(w1)
        out.append(times)
    return out

TITLE_CHAR_T = sync_chars([l for l, _ in TITLE_LINES], SEG["title"])
T_TITLE_DONE = TITLE_CHAR_T[-1][-1]
T_SUB0 = SEG["title"]["start"] + SEG["title"]["dur"] + 0.15
SUB_T = [T_SUB0 + i * SUB_DT for i in range(len(SUBTITLE))]
OUTRO = SEG["outro"]["start"] - 0.9
INTRO_END = SEG["n1"]["start"] - 1.1

OUTRO_LINES = [  # (text, font, color, y)
    ("Họ Thiên", ("serif", 74, 700), GOLD, 700),
    ("là lời nhắc nhớ về nguồn cội.", ("serif", 46, 500), CREAM, 790),
    ("Dấu Thiên Tâm", ("serif", 74, 700), GOLD, 880),
    ("là dấu hiệu của Thượng Đế,", ("serif", 46, 500), CREAM, 970),
    ("cứu chúng sanh thời mạt pháp.", ("serif", 46, 500), CREAM, 1028),
    ("Sự tu tập và lòng từ bi mới là", ("serif", 40, 600), CREAM, 1130),
    ("hành trang trên con đường trở về.", ("serif", 40, 600), CREAM, 1184),
]
SIGN = ("— Thiên Thuba · Houston, 3-12-2026", ("rg", 28, 0), (215, 205, 185), 1280)
OUTRO_CHAR_T = sync_chars([l[0] for l in OUTRO_LINES], SEG["outro"])
T_SIGN0 = SEG["outro"]["start"] + SEG["outro"]["dur"] + 0.3
OUTRO_LINES.append(SIGN); OUTRO_CHAR_T.append([T_SIGN0 + i * SUB_DT for i in range(len(SIGN[0]))])
TOTAL = OUTRO_CHAR_T[-1][-1] + 4.5
_pairs = []
for (line, _), ts in zip(TITLE_LINES, TITLE_CHAR_T): _pairs += list(zip(ts, line))
_pairs += list(zip(SUB_T, SUBTITLE))
for (line, *_), ts in zip(OUTRO_LINES, OUTRO_CHAR_T): _pairs += list(zip(ts, line))
ALL_KEYS = [k for k, c in _pairs if c != " "]
SPACE_KEYS = [k for k, c in _pairs if c == " "]

def seg_at(t):
    cur = None
    for s in SEGS:
        if t >= s["start"] - 0.6: cur = s
    return cur

# ---------- captions ----------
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
    attach_punct(seg)
    out, cur, n = [], [], 0
    for w in seg["words"]:
        cur.append(w); n += len(w[2]) + 1
        if n > 52 or (n > 20 and w[2][-1:] in ",.?:!…;"): out.append(cur); cur, n = [], 0
    if cur: out.append(cur)
    return out
for s in SEGS: s["chunks"] = chunks(s)

SPK = {"narrator": ("Lời dẫn", (170, 200, 230)), "minhanh": ("Minh Ánh", (120, 180, 255)), "thuba": ("Thiên Thuba", GOLD)}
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
    d = ImageDraw.Draw(img); name, col = SPK[s["spk"]]; nf = BD(24)
    py = H - CAP_H + 34
    d.rounded_rectangle((60, py, 60 + nf.getlength(name.upper()) + 34, py + 38), 19, fill=col)
    d.text((77, py + 4), name.upper(), font=nf, fill=(15, 15, 20))
    y = py + 56
    for line in wrap_words(ch, CAPF, W - 120)[:3]:
        x = 60
        for w in line:
            a = ease((lt - w[0] + 0.12) / 0.22)
            if a > 0:
                fill = GOLD if w[0] <= lt <= w[1] + 0.05 else CREAM
                dy = int((1 - a) * 16); colr = tuple(int(c * a + 10 * (1 - a)) for c in fill)
                d.text((x + 2, y + dy + 3), w[2], font=CAPF, fill=(0, 0, 0))
                d.text((x, y + dy), w[2], font=CAPF, fill=colr)
            x += CAPF.getlength(w[2] + " ")
        y += 60

# ---------- header (tựa đề cố định ở trên) ----------
HP = 200
PORT_SMALL = rounded(cover(PORTRAIT, HP, HP, 0.5, 0.25), 24, border=GOLD + (255,))
def fit_font(text, maker, size, maxw):
    while maker(size).getlength(text) > maxw: size -= 2
    return maker(size)
def draw_header(img, a):
    if a <= 0: return
    oy = int((1 - ease(a)) * -300)
    shadow(img, (50, 50 + oy, 50 + HP, 50 + HP + oy))
    img.paste(PORT_SMALL, (50, 50 + oy), PORT_SMALL)
    d = ImageDraw.Draw(img); x = 280
    d.text((x, 62 + oy), "VÌ SAO SƯ PHỤ", font=XB(46), fill=CREAM)
    d.text((x, 112 + oy), "MANG HỌ THIÊN?", font=fit_font("MANG HỌ THIÊN?", XB, 64, W - x - 50), fill=GOLD)
    d.line((x, 202 + oy, x + 80, 202 + oy), fill=GOLD, width=4)
    d.text((x, 214 + oy), SUBTITLE, font=RG(26), fill=(215, 205, 185))

# ---------- cards ----------
CX0, CY0, CX1, CY1 = 40, 340, 1040, 1150
def fit(im, maxw, maxh):
    s = min(maxw / im.width, maxh / im.height)
    return im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
@functools.lru_cache(None)
def card_image(card):
    im = fit(CROPS[card], CX1 - CX0 - 40, CY1 - CY0 - 40)
    pad = Image.new("RGB", (im.width + 40, im.height + 40), (255, 255, 255)); pad.paste(im, (20, 20))
    return rounded(pad, 24)
EXPL_W = CX1 - CX0 - 40
EXPL_S = EXPL.resize((EXPL_W, int(EXPL.height * EXPL_W / EXPL.width)), Image.LANCZOS)
ES = EXPL_W / EXPL.width
EVH = CY1 - CY0 - 60
def expl_view(scroll_y, hi):
    view = Image.new("RGB", (EXPL_W, EVH), (255, 255, 255)); view.paste(EXPL_S, (0, -int(scroll_y)))
    y0, y1 = hi
    ov = Image.new("RGBA", view.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle((6, y0 * ES - scroll_y - 10, EXPL_W - 6, y1 * ES - scroll_y + 10), 14, fill=(255, 214, 90, 70), outline=(230, 170, 40, 200), width=3)
    view = Image.alpha_composite(view.convert("RGBA"), ov).convert("RGB")
    pad = Image.new("RGB", (EXPL_W + 40, EVH + 40), (255, 255, 255)); pad.paste(view, (20, 20))
    return rounded(pad, 24)
@functools.lru_cache(8)
def typeset_card(text):
    w = CX1 - CX0; f = RG(40); lines, cur = [], ""
    for word in text.split():
        tst = (cur + " " + word).strip()
        if f.getlength(tst) > w - 100: lines.append(cur); cur = word
        else: cur = tst
    lines.append(cur)
    h = 160 + len(lines) * 58 + 40
    im = Image.new("RGB", (w, h), (255, 255, 255)); d = ImageDraw.Draw(im)
    av = rounded(AVATAR, 42); im.paste(av, (36, 34), av)
    d.text((138, 36), "Thiên Thuba", font=BD(34), fill=(5, 5, 5))
    d.text((138, 80), "Giải thích về họ Thiên · Houston 3-12-2026", font=RG(24), fill=(110, 110, 115))
    y = 150
    for ln in lines: d.text((50, y), ln, font=f, fill=(20, 20, 25)); y += 58
    return rounded(im, 24)
def scroll_for(card):
    y0, y1 = EPARA[card]
    return max(0, min(EXPL_S.height - EVH, (y0 + y1) / 2 * ES - EVH / 2))
def draw_card(img, t, s):
    card = s["card"]
    first = next(x for x in SEGS if x["card"] == card)
    ct = t - (first["start"] - 0.9)
    a = back(ct / 0.6) if ct < 0.6 else 1
    if card in CROPS: im = card_image(card)
    elif card in EPARA:
        target = scroll_for(card); prevc = f"e{int(card[1:]) - 1}"
        if prevc in EPARA:
            pt = scroll_for(prevc); target = pt + (target - pt) * ease((t - first["start"] + 0.55) / 0.9); a = 1
        im = expl_view(target, EPARA[card])
    else: im = typeset_card(s["text"])
    if a != 1:
        sc = 0.85 + 0.15 * a
        im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
        im.putalpha(im.getchannel("A").point(lambda v: int(v * max(0, min(1, a)))))
    x = CX0 + (CX1 - CX0 - im.width) // 2; y = CY0 + 50 + (CY1 - CY0 - 50 - im.height) // 2
    shadow(img, (x, y, x + im.width, y + im.height)); img.paste(im, (x, y), im)
    label = {"c1": "BÌNH LUẬN CỦA MINH ÁNH", "c3": "MINH ÁNH HỎI TIẾP", "c2": "THIÊN THUBA TRẢ LỜI"}.get(card, "THIÊN THUBA GIẢI THÍCH")
    ImageDraw.Draw(img).text((x + 4, y - 42), label, font=BD(26), fill=GOLD)

# ---------- intro / outro ----------
def photo_frame(z, cx=0.62, cy=0.0):
    w, h = int(W / z), int(H / z)
    x = int(max(0, min(PH_W - w, cx * PH_W - w / 2))); y = int(max(0, min(PH_H - h, cy * (PH_H - h))))
    return BIG.crop((x, y, x + w, y + h)).resize((W, H), Image.BILINEAR)
_g = Image.new("L", (1, H))
for yy in range(H): _g.putpixel((0, yy), int(245 * max(0, (yy - 480) / 640) ** 1.1) if yy > 480 else 0)
GRAD_BOTTOM = _g.resize((W, H))
def typed(d, x, y, text, font, fill, keys_t, t, cursor=True):
    shown = sum(1 for k in keys_t if t >= k)
    if shown == 0: return
    px = x
    for i, ch in enumerate(text[:shown]):
        a = min(1, (t - keys_t[i]) / 0.12); dy = int((1 - a) * 10)
        d.text((px + 3, y + dy + 4), ch, font=font, fill=(0, 0, 0))
        d.text((px, y + dy), ch, font=font, fill=fill)
        px += font.getlength(ch)
    if cursor and shown < len(text) or (cursor and t - keys_t[-1] < 0.8 and int(t * 3) % 2 == 0):
        asc, desc = font.getmetrics()
        d.rectangle((px + 4, y + 8, px + 10, y + asc + 4), fill=fill)

TL_FONTS = [XB(82), None]
TL_FONTS[1] = fit_font("MANG HỌ THIÊN?", XB, 112, W - 140)
def intro_frame(t):
    img = photo_frame(1.0 + 0.08 * ease(t / (INTRO_END + 1)))
    img.paste((10, 9, 14), (0, 0), GRAD_BOTTOM)
    d = ImageDraw.Draw(img)
    for (line, k), ks, y, f, col in zip(TITLE_LINES, TITLE_CHAR_T, (720, 815), TL_FONTS, (CREAM, GOLD)):
        typed(d, 70, y, line, f, col, ks, t, cursor=(k == 1 and t < T_SUB0) or (k == 0 and t < ks[-1] + 0.1))
    if t > T_TITLE_DONE:
        a = ease((t - T_TITLE_DONE) / 0.5); d.line((72, 958, 72 + int(170 * a), 958), fill=GOLD, width=5)
    typed(d, 72, 978, SUBTITLE, RG(36), (230, 220, 200), SUB_T, t)
    ts = SEG["intro"]["start"] - 0.2
    if t > ts:
        a = ease((t - ts) / 0.5)
        tag = Image.new("RGBA", (560, 100), (0, 0, 0, 0)); td = ImageDraw.Draw(tag)
        td.rounded_rectangle((0, 0, 559, 99), 16, fill=(12, 12, 16, int(205 * a)))
        td.rectangle((0, 0, 8, 99), fill=GOLD + (int(255 * a),))
        td.text((28, 12), "SƯ PHỤ THIÊN TUẤN KIỆT", font=BD(32), fill=CREAM + (int(255 * a),))
        td.text((28, 56), "Tên khai sinh: Ngô Tuấn Kiệt", font=RG(25), fill=(215, 205, 185, int(255 * a)))
        img.paste(tag, (W - 600 + int((1 - a) * 60), 560), tag)
    return img

def main_frame(t):
    img = BG.copy(); s = seg_at(t)
    draw_header(img, (t - INTRO_END) / 0.9)
    if s and s["card"] != "intro": draw_card(img, t, s)
    return img

def outro_frame(t):
    lt = t - OUTRO
    img = photo_frame(1.0 + 0.05 * ease(lt / 12))
    img = Image.blend(img, Image.new("RGB", (W, H), (8, 8, 12)), 0.2)
    img.paste((10, 9, 14), (0, 0), GRAD_BOTTOM)
    img.paste((10, 9, 14), (0, 0), GRAD_BOTTOM.point(lambda v: v // 2))
    d = ImageDraw.Draw(img)
    for (text, (kind, size, wg), col, y), ks in zip(OUTRO_LINES, OUTRO_CHAR_T):
        f = serif(size, wg) if kind == "serif" else RG(size)
        typed(d, 70, y, text, f, col, ks, t, cursor=False)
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
    cmd = sys.argv[1]
    if cmd == "stills":
        out = sys.argv[2]; os.makedirs(out, exist_ok=True)
        for i, tt in enumerate(map(float, sys.argv[3:])): frame(tt).save(f"{out}/khung_{i+1:02d}_{tt:06.1f}s.jpg", quality=90)
    elif cmd == "info":
        for s in SEGS: print(s["id"], s["card"], round(s["start"], 2), round(s["dur"], 2))
        print("INTRO_END", INTRO_END, "OUTRO", OUTRO, "TOTAL", TOTAL)
    elif cmd == "part":
        render_range(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    elif cmd == "timeline":
        json.dump(dict(segs=[(s["id"], s["start"]) for s in SEGS], keys=ALL_KEYS, spaces=SPACE_KEYS, total=TOTAL, outro=OUTRO), open(sys.argv[2], "w"))
