import sys, os, math, subprocess, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
sys.path.insert(0, os.path.dirname(__file__))
from timeline import T, S

ROOT = '/tmp/claude-0/s/104960958538/scratchpad'
FONTS = ROOT + '/fonts'
U = '/root/.claude/uploads/37022fe4-5bc7-5c65-81bd-99e8c7fec479'
W, H, FPS = 1080, 1440, 25
INK = (29, 18, 10); RED = (179, 38, 30); BRN = (122, 42, 22)

def font(name, size, var='Bold'):
    f = ImageFont.truetype(f'{FONTS}/{name}', size)
    try: f.set_variation_by_name(var)
    except Exception: pass
    return f

# ---------- background ----------
def make_bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W/2)/(W*0.62))**2 + ((yy - H*0.45)/(H*0.62))**2)
    c0 = np.array([239, 220, 174], np.float32); c1 = np.array([217, 191, 134], np.float32); c2 = np.array([150, 116, 64], np.float32)
    t1 = np.clip(r/0.75, 0, 1)[..., None]; t2 = np.clip((r-0.75)/0.45, 0, 1)[..., None]
    img = c0*(1-t1) + c1*t1; img = img*(1-t2) + c2*t2
    rng = np.random.default_rng(7)
    n = rng.normal(0, 1, (H//4, W//4)).astype(np.float32)
    n = np.array(Image.fromarray(((n*30)+128).clip(0,255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(6)), np.float32) - 128
    fine = rng.normal(0, 6, (H, W)).astype(np.float32)
    img = img + (n*0.35 + fine)[..., None]
    bg = Image.fromarray(img.clip(0, 255).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(bg)
    d.rectangle([26, 26, W-27, H-27], outline=BRN, width=5)
    d.rectangle([40, 40, W-41, H-41], outline=BRN, width=2)
    for (x, y) in [(40, 40), (W-41, 40), (40, H-41), (W-41, H-41)]:
        d.regular_polygon((x, y, 11), 4, rotation=45, fill=BRN)
    # top band
    f = font('NotoSerif.ttf', 34, 'Black')
    txt = 'S Ấ M   C Ơ   V Ề   M I N H   V Ư Ơ N G'
    tw = d.textlength(txt, font=f)
    d.text(((W-tw)/2, 66), txt, font=f, fill=BRN)
    d.line([(180, 124), (W/2-24, 124)], fill=BRN, width=2); d.line([(W/2+24, 124), (W-180, 124)], fill=BRN, width=2)
    d.regular_polygon((W/2, 124, 9), 4, rotation=45, fill=RED)
    return bg

# ---------- portraits ----------
def sepia(im, amt):
    g = ImageOps.grayscale(im).convert('RGB')
    s = Image.merge('RGB', [p.point(lambda v, k=k: min(255, int(v*k))) for p, k in zip(g.split(), (1.07, 0.93, 0.72))])
    return Image.blend(im.convert('RGB'), s, amt)

def load_portraits():
    A = ROOT + '/assets'
    src = {
        'hps': Image.open(f'{U}/f94481e2-image.jpg').crop((230, 0, 535, 373)),
        'suvai': Image.open(f'{A}/suvai.jpg'),
        'trangtrinh': Image.open(f'{A}/trangtrinh.jpg'),
        'phatthay': Image.open(f'{A}/phatthay.jpg'),
        'ngochoang': Image.open(f'{U}/600ae25e-image.jpg').crop((40, 60, 520, 749)),
        'kiet': ImageOps.exif_transpose(Image.open(f'{U}/5a5d5eb5-image.jpg')),
        'kietred': ImageOps.exif_transpose(Image.open(f'{U}/f6f302b4-image.jpg')),
    }
    w0 = src['kiet'].width / 2000
    src['kiet'] = src['kiet'].crop((int(1300*w0), int(760*w0), int(1990*w0), int(1530*w0)))
    w1 = src['kietred'].width / 1500
    src['kietred'] = src['kietred'].crop((int(300*w1), int(150*w1), int(1200*w1), int(1150*w1)))
    out = {}
    for k, im in src.items():
        im = im.convert('RGB')
        im = sepia(im, 0.15 if k.startswith('kiet') else 0.6)
        im = ImageEnhance.Contrast(im).enhance(1.05)
        out[k] = im
    return out

AX, AY, AW, AH = 260, 290, 560, 620  # arch box

def arch_mask():
    m = Image.new('L', (AW, AH), 0); d = ImageDraw.Draw(m)
    d.rounded_rectangle([0, 0, AW-1, AH-1], radius=10, fill=255)
    d.rectangle([0, 0, AW, AW//2], fill=0)
    d.pieslice([0, 0, AW-1, AW-1], 180, 360, fill=255)
    d.rectangle([0, AW//2-3, AW-1, AW//2+3], fill=255)
    return m

def cover(im, w, h, zoom, focus=(0.5, 0.2)):
    s = max(w/im.width, h/im.height) * zoom
    nw, nh = im.width*s, im.height*s
    x0 = (nw - w)*focus[0]; y0 = (nh - h)*focus[1]
    return im.transform((w, h), Image.AFFINE, (1/s, 0, x0/s, 0, 1/s, y0/s), resample=Image.BILINEAR)

# ---------- text ----------
def is_kw(word):
    w = word.strip('.,:;“”"?!–-()')
    return len(w) > 1 and w.isupper()

def text_layer(line, f, glow=False, color=INK, maxw=960):
    words = line.split(' ')
    d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
    sp = d0.textlength(' ', font=f)
    total = sum(d0.textlength(w, font=f) for w in words) + sp*(len(words)-1)
    asc, desc = f.getmetrics()
    pad = 30
    lay = Image.new('RGBA', (int(total)+2*pad, asc+desc+2*pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x = pad
    for w in words:
        col = RED if is_kw(w) else color
        d.text((x, pad), w, font=f, fill=col)
        x += d.textlength(w, font=f) + sp
    if glow:
        a = lay.split()[3].filter(ImageFilter.GaussianBlur(10))
        g = Image.new('RGBA', lay.size, (255, 214, 120, 0)); g.putalpha(a.point(lambda v: min(255, v*2)))
        lay = Image.alpha_composite(g, lay)
    if lay.width - 2*pad > maxw:
        r = maxw/(lay.width-2*pad); lay = lay.resize((int(lay.width*r), int(lay.height*r)), Image.LANCZOS)
    return lay

def wipe(lay, p):
    if p >= 1: return lay
    if p <= 0: return None
    w = lay.width; edge = 80
    x = np.arange(w, dtype=np.float32)
    front = p*(w+edge)
    ramp = np.clip((front - x)/edge, 0, 1)
    a = np.array(lay.split()[3], np.float32) * ramp[None, :]
    out = lay.copy(); out.putalpha(Image.fromarray(a.astype(np.uint8)))
    return out

def stamp_img(text='MINH\nVƯƠNG', size=190):
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 6, size-7, size-7], radius=14, fill=(239, 220, 174, 215), outline=RED, width=9)
    d.rounded_rectangle([20, 20, size-21, size-21], radius=8, outline=RED, width=2)
    f = font('NotoSerif.ttf', 40, 'Black')
    d.multiline_text((size/2, size/2), text, font=f, fill=RED, anchor='mm', align='center', spacing=4)
    rng = np.random.default_rng(3)  # worn ink
    a = np.array(im.split()[3], np.float32)
    a *= (rng.random(a.shape) > 0.06)
    im.putalpha(Image.fromarray(a.astype(np.uint8)))
    return im.rotate(8, resample=Image.BICUBIC, expand=True)

def ease(x): x = max(0, min(1, x)); return 1 - (1-x)**3

# ---------- scene logic ----------
def img_key(i):
    st, en, kind, sec, lines, k = T[i]
    if kind in ('t', 'o'): return 'kietred'
    if k: return 'kietred' if kind == 'c' else 'kiet'
    return S[sec][2]

FOCUS = {'kiet': (0.45, 0.25), 'kietred': (0.5, 0.05), 'hps': (0.5, 0.2), 'suvai': (0.5, 0.15),
         'trangtrinh': (0.5, 0.1), 'phatthay': (0.5, 0.05), 'ngochoang': (0.5, 0.1)}

class R:
    def __init__(self):
        self.bg = make_bg(); self.P = load_portraits(); self.mask = arch_mask()
        self.stamp = stamp_img(); self.cache = {}
        self.f_lab = font('DancingScript.ttf', 56); self.f_cap = font('NotoSerif.ttf', 22, 'SemiBold')
        self.f_sec = font('DancingScript.ttf', 60); self.f_sub = font('NotoSerif.ttf', 22, 'SemiBold')
        frame = Image.new('RGBA', (AW+28, AH+28), (0, 0, 0, 0)); d = ImageDraw.Draw(frame)
        m2 = arch_mask().resize((AW+28, AH+28)); m3 = arch_mask().resize((AW+12, AH+12))
        frame.paste(Image.new('RGBA', frame.size, BRN+(255,)), (0, 0), m2)
        hole = Image.new('L', frame.size, 0); hole.paste(m3, (8, 8))
        a = np.array(frame.split()[3]); a[np.array(hole) > 0] = 0
        inner = Image.new('L', frame.size, 0); inner.paste(self.mask, (14, 14))
        ring = np.array(hole, np.int16) - np.array(inner, np.int16)
        frame.putalpha(Image.fromarray(a))
        self.frame = frame
        self.ring = Image.fromarray(np.where(ring > 0, 230, 0).astype(np.uint8))
        # blocks of same image key for ken burns
        self.blk = []
        b0 = 0
        for i in range(len(T)):
            if i > 0 and img_key(i) != img_key(i-1): b0 = i
            self.blk.append(b0)

    def seg_at(self, t):
        for i, s in enumerate(T):
            if s[0] <= t < s[1]: return i
        return len(T)-1

    def lines_for(self, i):
        if i in self.cache: return self.cache[i]
        st, en, kind, sec, lines, k = T[i]
        L = []
        if kind == 't':
            L.append(text_layer(lines[0], font('NotoSerif.ttf', 76, 'Black'), glow=True, color=RED))
            L.append(text_layer(lines[1], font('NotoSerif-Italic.ttf', 32, 'Medium'), color=BRN))
        elif kind == 'h':
            L.append(text_layer(lines[0], font('DancingScript.ttf', 80), color=BRN))
            for ln in lines[1:]: L.append(text_layer(ln, font('DancingScript.ttf', 58), color=INK))
        elif kind == 'n':
            for ln in lines: L.append(text_layer(ln, font('NotoSerif-Italic.ttf', 38, 'Medium'), color=(70, 40, 18)))
        else:
            big = kind == 'c'
            sz = (66 if big else 60) if len(lines) <= 2 else (56 if big else 52)
            for j, ln in enumerate(lines):
                hot = big and any(is_kw(w) for w in ln.split())
                L.append(text_layer(ln, font('DancingScript.ttf', sz + (14 if hot else 0)), glow=hot))
        self.cache[i] = L
        return L

    def portrait(self, key, t, bs, be):
        z = 1.0 + 0.06*((t - bs)/max(1, be - bs))
        im = cover(self.P[key], AW, AH, z, FOCUS[key])
        return im

    def frame_at(t):
        pass

    def render(self, t):
        i = self.seg_at(t); st, en, kind, sec, lines, k = T[i]
        out = self.bg.copy(); d = ImageDraw.Draw(out)
        # header text
        name, sub, _ = S[sec]
        if kind in ('t',): name, sub = 'Ngô Tuấn Kiệt', 'NGÀI · MINH VƯƠNG · THIÊN TỬ'
        hl = text_layer(name, self.f_sec, color=BRN)
        out.alpha_composite(hl, (int((W-hl.width)/2), 128))
        sw = d.textlength(sub, font=self.f_sub)
        d.text(((W-sw)/2, 232), sub, font=self.f_sub, fill=INK)
        # portrait
        key = img_key(i); b = self.blk[i]
        be = T[i][1]
        j = i
        while j+1 < len(T) and self.blk[j+1] == b: j += 1
        be = T[j][1]; bs = T[b][0]
        pim = self.portrait(key, t, bs, be)
        if b == i and i > 0 and t - st < 0.9:
            pk = img_key(i-1); pb = self.blk[i-1]
            prev = self.portrait(pk, t, T[pb][0], st + 0.9)
            p = ease((t - st)/0.9)
            if key.startswith('kiet'):  # ink bloom
                g = ImageOps.grayscale(pim).convert('RGB')
                pim = Image.blend(g, pim, p)
            pim = Image.blend(prev, pim, p)
        arch = Image.new('RGBA', (AW, AH)); arch.paste(pim, (0, 0))
        arch.putalpha(self.mask)
        out.alpha_composite(arch, (AX, AY))
        out.alpha_composite(self.frame, (AX-14, AY-14))
        # label under arch
        if k or kind in ('t', 'o'):
            lab = text_layer('Ngài Ngô Tuấn Kiệt', self.f_lab, color=RED)
            cap = 'MINH VƯƠNG · THIÊN TỬ'
        else:
            lab = text_layer(name, font('DancingScript.ttf', 46), color=BRN)
            cap = 'LỜI TIÊN TRI'
        out.alpha_composite(lab, (int((W-lab.width)/2), AY+AH-8))
        cw = d.textlength(cap, font=self.f_cap)
        d.text(((W-cw)/2, AY+AH+90), cap, font=self.f_cap, fill=INK)
        # stamp
        if k or kind in ('t', 'o'):
            kb = i
            while kb > 0 and (T[kb-1][5] or T[kb-1][2] in ('t', 'o')): kb -= 1
            ts = t - T[kb][0] - 0.7
            if ts > 0:
                p = min(1, ts/0.45)
                sc = 2.4 - 1.4*ease(p) if p < 1 else 1.0
                if p < 0.6: sc = 2.4 - 1.5*(p/0.6)
                elif p < 1: sc = 0.9 + 0.1*((p-0.6)/0.4)
                s = self.stamp
                si = s.resize((max(1, int(s.width*sc)), max(1, int(s.height*sc))), Image.BILINEAR)
                if p < 0.6:
                    a = si.split()[3].point(lambda v, q=p/0.6: int(v*q)); si.putalpha(a)
                cx, cy = AX+AW-30, AY+AH-130
                out.alpha_composite(si, (int(cx - si.width/2), int(cy - si.height/2)))
        # verse
        L = self.lines_for(i)
        dur = en - st
        y0 = 1050
        hs = [l.height - 40 for l in L]
        tot = sum(hs)
        y = y0 + max(0, (320 - tot)//2)
        n = len(L)
        per = min(2.0, max(0.6, dur*0.55/n))
        fade = 1.0
        if en - t < 0.3: fade = max(0, (en - t)/0.3)
        for j, lay in enumerate(L):
            s0 = 0.15 + j*per*0.9
            p = (t - st - s0)/per
            if kind == 'o' or kind == 't': p = (t - st - 0.2 - j*0.9)/1.2
            wl = wipe(lay, ease(p))
            if wl is not None:
                if fade < 1:
                    wl = wl.copy(); wl.putalpha(wl.split()[3].point(lambda v: int(v*fade)))
                out.alpha_composite(wl, (int((W - lay.width)/2), int(y - 30)))
            y += hs[j]
        # progress thread at bottom
        px = int(80 + (W-160)*t/684)
        d.line([(80, H-64), (W-80, H-64)], fill=(150, 116, 64), width=2)
        d.line([(80, H-64), (px, H-64)], fill=RED, width=4)
        d.regular_polygon((px, H-64, 7), 4, rotation=45, fill=RED)
        return out.convert('RGB')

def run(f0, f1, outp):
    r = R()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', outp], stdin=subprocess.PIPE)
    for fi in range(f0, f1):
        p.stdin.write(r.render(fi/FPS).tobytes())
        if fi % 500 == 0: print(outp, fi, flush=True)
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    if sys.argv[1] == 'still':
        r = R()
        for ts in sys.argv[3:]:
            r.render(float(ts)).save(f'{sys.argv[2]}/still_{ts}.jpg', quality=85)
    else:
        run(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
