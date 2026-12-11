import sys, os, math, subprocess, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
sys.path.insert(0, os.path.dirname(__file__))
import importlib.util
# Config: WORK dir holds fonts/, assets/ and timeline.py (env SAM_WORK)
ROOT = os.environ.get('SAM_WORK', os.getcwd())
FONTS = ROOT + '/fonts'
ASSETS = ROOT + '/assets'
_spec = importlib.util.spec_from_file_location('timeline', ROOT + '/timeline.py')
TL = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(TL)
T, S = TL.T, TL.S
CFG = dict(title_top='SẤM CƠ VỀ', title_main='MINH VƯƠNG', hero_name='Ngài Ngô Tuấn Kiệt', stamp='MINH\nVƯƠNG',
           intro_end=20.6, cameos=[], bg_cameo=None, grid=None)
CFG.update(getattr(TL, 'CFG', {}))
U = ASSETS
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
    txt = '   '.join(' '.join(w) for w in (CFG['title_top'] + ' ' + CFG['title_main']).split())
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
    """Every <key>.jpg/.png in assets/ (already cropped to the person) becomes portrait <key>.
    'hero' is the main figure (kept in colour), the rest get a sepia tone."""
    out = {}
    for fn in sorted(os.listdir(ASSETS)):
        k, ext = os.path.splitext(fn)
        if ext.lower() not in ('.jpg', '.jpeg', '.png'): continue
        im = ImageOps.exif_transpose(Image.open(f'{ASSETS}/{fn}')).convert('RGB')
        if k != 'grid':
            im = sepia(im, 0.15 if k == 'hero' else 0.6)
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

def stamp_img(text=None, size=190):
    text = text or CFG['stamp']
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

class _F(dict):
    def __missing__(self, k): return (0.5, 0.12)
FOCUS = _F(hero=(0.5, 0.05))
FOCUS.update(getattr(TL, 'FOCUS', {}))
