import sys, os, math, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance, ImageChops
sys.path.insert(0, os.path.dirname(__file__))
from timeline import T, S
import render as R1
from render import font, sepia, text_layer, is_kw, ease, INK, RED, BRN, W, H, FPS, ROOT, U

GOLD = (214, 166, 60)
A = ROOT + '/assets'

def eob(x):  # ease out back (bounce-ish pop)
    x = max(0.0, min(1.0, x)); c1 = 1.9; c3 = c1 + 1
    return 1 + c3*(x-1)**3 + c1*(x-1)**2

def lerp(a, b, p): return a + (b-a)*p

# ---------------- decorative layers ----------------
def make_map(w, h, color, alpha, fill_alpha=0):
    g = json.load(open(A + '/vn50.json'))
    lon0, lon1, lat0, lat1 = 101.8, 117.6, 7.2, 23.6
    k = math.cos(math.radians(16))
    sx = w / ((lon1-lon0)*k); sy = h / (lat1-lat0); s = min(sx, sy)
    ox = (w - (lon1-lon0)*k*s)/2
    P = lambda lo, la: (ox + (lo-lon0)*k*s, (lat1-la)*s)
    im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im)
    for poly in g['coordinates']:
        pts = [P(x, y) for x, y in poly[0]]
        if fill_alpha: d.polygon(pts, fill=color+(fill_alpha,))
        d.line(pts + [pts[0]], fill=color+(alpha,), width=4, joint='curve')
    rng = np.random.default_rng(11)
    for (lo, la, n, sp) in [(111.9, 16.4, 9, 0.5), (114.0, 9.6, 14, 1.4)]:  # Hoàng Sa, Trường Sa
        for _ in range(n):
            x, y = P(lo + rng.normal(0, sp*0.6), la + rng.normal(0, sp*0.5))
            d.ellipse([x-4, y-4, x+4, y+4], fill=color+(alpha,))
    f = font('NotoSerif.ttf', 26, 'SemiBold')
    for (lo, la, t) in [(111.4, 17.6, 'Hoàng Sa'), (113.2, 11.4, 'Trường Sa')]:
        x, y = P(lo, la); d.text((x, y), t, font=f, fill=color+(alpha,))
    return im

def bird(cx, cy, ang, sc):
    pts = [(-1, 0), (-.55, -.08), (.15, -.12), (.55, -.06), (1.25, -.01), (.55, .05), (.2, .12), (-.15, .6), (-.3, .14), (-.85, .3), (-.7, .05)]
    ca, sa = math.cos(ang), math.sin(ang)
    return [(cx + (x*ca - y*sa)*sc, cy + (x*sa + y*ca)*sc) for x, y in pts]

def make_drum(size, color, alpha):
    im = Image.new('RGBA', (size, size)); d = ImageDraw.Draw(im)
    c = size/2; R = size/2 - 4
    col = color + (alpha,)
    def ring(f, w=3): d.ellipse([c-R*f, c-R*f, c+R*f, c+R*f], outline=col, width=w)
    # central star
    n = 14; pts = []
    for i in range(2*n):
        r = R*(0.17 if i % 2 == 0 else 0.065); a = math.pi*i/n - math.pi/2
        pts.append((c + r*math.cos(a), c + r*math.sin(a)))
    d.polygon(pts, fill=col)
    for i in range(n):  # feather triangles between rays
        a = math.pi*(2*i+1)/n - math.pi/2
        p1 = (c + R*0.165*math.cos(a), c + R*0.165*math.sin(a))
        p2 = (c + R*0.09*math.cos(a-0.12), c + R*0.09*math.sin(a-0.12)); p3 = (c + R*0.09*math.cos(a+0.12), c + R*0.09*math.sin(a+0.12))
        d.polygon([p1, p2, p3], outline=col)
    ring(0.2); ring(0.215, 2)
    def ladder(r0, r1, m):
        ring(r0, 2); ring(r1, 2)
        for i in range(m):
            a = 2*math.pi*i/m
            d.line([(c+R*r0*math.cos(a), c+R*r0*math.sin(a)), (c+R*r1*math.cos(a), c+R*r1*math.sin(a))], fill=col, width=2)
    def dots(r0, r1, m):
        ring(r0, 2); ring(r1, 2); rm = (r0+r1)/2; rr = R*(r1-r0)*0.38
        for i in range(m):
            a = 2*math.pi*i/m; x, y = c+R*rm*math.cos(a), c+R*rm*math.sin(a)
            d.ellipse([x-rr, y-rr, x+rr, y+rr], outline=col, width=2); d.ellipse([x-rr*.3, y-rr*.3, x+rr*.3, y+rr*.3], fill=col)
    def zig(r0, r1, m):
        ring(r0, 2); ring(r1, 2); pts = []
        for i in range(2*m+1):
            a = math.pi*i/m; r = r0 if i % 2 == 0 else r1
            pts.append((c+R*r*math.cos(a), c+R*r*math.sin(a)))
        d.line(pts, fill=col, width=2)
    dots(0.24, 0.29, 26); ladder(0.30, 0.33, 90)
    for i in range(10):  # inner birds band
        a = 2*math.pi*i/10
        d.polygon(bird(c+R*0.42*math.cos(a), c+R*0.42*math.sin(a), a+math.pi/2, R*0.06), fill=col)
    ladder(0.52, 0.55, 140); dots(0.56, 0.61, 44); ladder(0.62, 0.65, 160)
    for i in range(16):  # big flying lac birds
        a = 2*math.pi*i/16
        d.polygon(bird(c+R*0.75*math.cos(a), c+R*0.75*math.sin(a), a+math.pi/2, R*0.085), fill=col)
    ladder(0.86, 0.89, 200); zig(0.9, 0.95, 90); ring(0.985, 4)
    return im

def make_rays(size, color, alpha):
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) - size/2
    ang = np.arctan2(yy, xx); r = np.sqrt(xx**2 + yy**2)/(size/2)
    stripes = (np.sin(ang*18) > 0.55).astype(np.float32)
    a = stripes * np.clip(1 - r, 0, 1)**1.2 * alpha
    im = np.zeros((size, size, 4), np.uint8); im[..., :3] = color; im[..., 3] = a.clip(0, 255).astype(np.uint8)
    return Image.fromarray(im).filter(ImageFilter.GaussianBlur(3))

# ---------------- images ----------------
def load_imgs():
    P = R1.load_portraits()
    for k, f, crop in [('kietposter', 'kiet_poster.jpg', None), ('kietthink', 'kiet_think.jpg', (140, 0, 860, 900))]:
        im = Image.open(f'{A}/{f}').convert('RGB')
        if crop:
            s = im.width/860; im = im.crop(tuple(int(v*s) for v in crop))
        P[k] = sepia(im, 0.12)
    return P

KIETS = ['kietred']
FOCUS = dict(R1.FOCUS, kietposter=(0.5, 0.1), kietthink=(0.5, 0.15))
PROPHETS = ['hps', 'trangtrinh', 'phatthay', 'suvai', 'ngochoang']

def circle_mask(d):
    m = Image.new('L', (d*3, d*3)); ImageDraw.Draw(m).ellipse([0, 0, d*3-1, d*3-1], fill=255)
    return m.resize((d, d), Image.LANCZOS)

def arch_mask(w, h):
    m = Image.new('L', (w, h)); dr = ImageDraw.Draw(m)
    dr.rounded_rectangle([0, w//2-3, w-1, h-1], radius=10, fill=255); dr.pieslice([0, 0, w-1, w-1], 180, 360, fill=255)
    return m

# ---------------- renderer ----------------
class V:
    def __init__(self):
        self.P = load_imgs()
        self.bg = R1.make_bg()
        mp = make_map(760, 1000, BRN, 70, 18)
        self.bg.alpha_composite(mp, (300, 330))
        self.drum = make_drum(1000, BRN, 60)
        self.drum_gold = make_drum(900, (255, 205, 110), 150)
        self.rays = make_rays(1500, (255, 214, 130), 70)
        self.map_gold = make_map(900, 1200, (255, 210, 120), 70, 22)
        self.stamp = R1.stamp_img()
        self.cache = {}
        rng = np.random.default_rng(5)
        self.parts = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(20, 70), rng.uniform(2, 5), rng.uniform(0, 6.28)) for _ in range(46)]
        # sections, blocks
        self.sec_start = {}
        for i, s in enumerate(T):
            if i == 0 or s[3] != T[i-1][3]: self.sec_start[i] = s[0]
        self.kcount = []  # which kiet photo for segment
        c = 0; prev = None
        for i, s in enumerate(T):
            kk = s[5]
            if kk and not prev: c += 1
            if i in self.sec_start and not kk: c += 1
            self.kcount.append(c % len(KIETS)); prev = kk

    def seg_at(self, t):
        for i, s in enumerate(T):
            if s[0] <= t < s[1]: return i
        return len(T)-1

    def particles(self, out, t, color):
        lay = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(lay)
        for (x0, y0, v, r, ph) in self.parts:
            y = (y0 - t*v) % (H+40) - 20; x = x0 + math.sin(t*0.7 + ph)*26
            a = int(120 + 100*math.sin(t*2 + ph))
            d.ellipse([x-r, y-r, x+r, y+r], fill=color+(max(0, a),))
        out.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.2)))

    def cover(self, key, w, h, z, fx=None):
        return R1.cover(self.P[key], w, h, z, fx or FOCUS[key])

    def circle_portrait(self, key, d, z, t, glow=0.0, prevkey=None, pp=1.0):
        im = self.cover(key, d, d, z)
        if prevkey and pp < 1:
            im = Image.blend(self.cover(prevkey, d, d, z), im, pp)
        out = Image.new('RGBA', (d+80, d+80))
        dr = ImageDraw.Draw(out); c = (d+80)/2
        if glow > 0:
            g = Image.new('RGBA', out.size); ImageDraw.Draw(g).ellipse([10, 10, d+70, d+70], fill=(255, 200, 90, int(200*glow)))
            out.alpha_composite(g.filter(ImageFilter.GaussianBlur(16)))
        out.paste(im, (40, 40), circle_mask(d))
        dr.ellipse([36, 36, d+44, d+44], outline=GOLD, width=8)
        dr.ellipse([30, 30, d+50, d+50], outline=RED, width=3)
        n = 28; rr = d/2 + 30; a0 = t*0.6
        for i in range(n):  # rotating dashed ring
            a = a0 + 2*math.pi*i/n
            dr.arc([c-rr, c-rr, c+rr, c+rr], math.degrees(a), math.degrees(a)+6, fill=GOLD, width=5)
        return out

    def text_lines(self, i):
        if i in self.cache: return self.cache[i]
        st, en, kind, sec, lines, k = T[i]
        L = []
        if kind == 'h':
            L.append(text_layer(lines[0], font('DancingScript.ttf', 82), color=RED))
            for ln in lines[1:]: L.append(text_layer(ln, font('DancingScript.ttf', 58), color=INK))
        elif kind == 'n':
            for ln in lines: L.append(text_layer(ln, font('NotoSerif-Italic.ttf', 38, 'Medium'), color=(70, 40, 18)))
        else:
            big = kind in ('c',)
            sz = (64 if big else 60) if len(lines) <= 2 else (54 if big else 52)
            for ln in lines:
                hot = big and any(is_kw(w) for w in ln.split())
                L.append(text_layer(ln, font('DancingScript.ttf', sz + (14 if hot else 0)), glow=hot))
        self.cache[i] = L; return L

    def word_layers(self, i, j):
        key = ('w', i, j)
        if key in self.cache: return self.cache[key]
        st, en, kind, sec, lines, k = T[i]
        hot = any(is_kw(w) for w in lines[j].split())
        f = font('DancingScript.ttf', (78 if hot else 62) if len(lines) <= 2 else (66 if hot else 54))
        ws = [text_layer(w, f, glow=is_kw(w)) for w in lines[j].split(' ')]
        tw = sum(w.width - 60 for w in ws) + 14*(len(ws)-1)
        if tw > 960:
            r = 960/tw; ws = [w.resize((int(w.width*r), int(w.height*r)), Image.LANCZOS) for w in ws]
        else: r = 1.0
        self.cache[key] = (ws, r); return (ws, r)

    # ---------- verse animation ----------
    def draw_verse(self, out, t, i, y0=1060, box=310):
        st, en, kind, sec, lines, k = T[i]
        dur = en - st; lt = t - st
        L = self.text_lines(i)
        hs = [l.height - 40 for l in L]; tot = sum(hs)
        y = y0 + max(0, (box - tot)//2)
        mode = 'words' if kind == 'c' else ['rise', 'stanza', 'rise', 'brush'][i % 4]
        if kind in ('h', 'n'): mode = 'stanza' if kind == 'h' else 'rise'
        exitp = max(0.0, 1 - (en - t)/0.4)
        n = len(L); per = min(1.6, max(0.5, dur*0.5/n))
        for j, lay in enumerate(L):
            s0 = 0.1 + j*per*0.85
            p = (lt - s0)/0.7
            if mode == 'stanza': p = (lt - 0.1)/0.8
            if p <= 0: y += hs[j]; continue
            e = ease(p)
            if mode == 'words':
                ws, rr = self.word_layers(i, j); pd2 = 60*rr
                tw = sum(w.width - pd2 for w in ws) + 14*(len(ws)-1)
                x = (W - tw)/2; ws0 = 0.1 + j*per*0.9
                for q, wl in enumerate(ws):
                    pq = (lt - ws0 - q*0.16)/0.45
                    if pq > 0:
                        sc = max(0.05, eob(pq))
                        im = wl if abs(sc-1) < 0.01 else wl.resize((max(1, int(wl.width*sc)), max(1, int(wl.height*sc))), Image.BILINEAR)
                        a = min(1, pq*2)*(1-exitp)
                        if a < 1: im = im.copy(); im.putalpha(im.split()[3].point(lambda v, a=a: int(v*a)))
                        cx = x + wl.width/2 - pd2/2; cy = y - 30 + wl.height/2 - exitp*60
                        out.alpha_composite(im, (int(cx - im.width/2), int(cy - im.height/2)))
                    x += wl.width - pd2 + 14
                y += hs[j]; continue
            if mode == 'brush':
                im = R1.wipe(lay, e)
                dy = 0
            elif mode == 'stanza':
                sc = 0.85 + 0.15*e
                im = lay.resize((max(1, int(lay.width*sc)), max(1, int(lay.height*sc))), Image.BILINEAR) if sc < 0.999 else lay
                dy = 0
            else:  # rise from bottom
                im = lay; dy = (1-e)*90
            if im is None: y += hs[j]; continue
            a = (e if mode != 'brush' else 1)*(1-exitp)
            if a < 1: im = im.copy(); im.putalpha(im.split()[3].point(lambda v, a=a: int(v*a)))
            out.alpha_composite(im, (int((W - im.width)/2), int(y - 30 + dy - exitp*70 + (lay.height-im.height)/2)))
            y += hs[j]

    # ---------- intro ----------
    def dark_lines(self, i):
        key = ('dkl', i)
        if key in self.cache: return self.cache[key]
        st, en, kind, sec, lines, k = T[i]
        show = ['Tổng hợp những đoạn Sấm Cơ', 'nói về MINH VƯƠNG'] if kind == 't' else lines
        f = font('DancingScript.ttf', 62); Ls = []
        for ln in show:
            lay = text_layer(ln, f, color=(255, 240, 205))
            a = np.array(lay); km = (a[..., 0] > 150) & (a[..., 1] < 80); a[km, 0:3] = (255, 200, 70)
            lay = Image.fromarray(a)
            sh = Image.new('RGBA', lay.size); sh.putalpha(lay.split()[3].filter(ImageFilter.GaussianBlur(5)))
            b = Image.new('RGBA', lay.size); b.alpha_composite(sh, (3, 4)); b.alpha_composite(lay); Ls.append(b)
        self.cache[key] = Ls; return Ls

    def scroll(self, out, t, idxs, fn, y0, y1, lead=1.0):
        zh = y1 - y0; M = 400
        zone = Image.new('RGBA', (W, zh + 2*M))
        drew = False
        for j in idxs:
            if j < 0 or j >= len(T): continue
            st, en = T[j][0], T[j][1]
            if not (st - lead <= t <= en + lead): continue
            L = fn(j); hs = [l.height - 40 for l in L]; tot = sum(hs)
            p = (t - (st - lead)) / ((en - st) + 2*lead)
            ytop = zh - p*(zh + tot)  # enters from bottom, leaves at top
            y = ytop
            for l, h in zip(L, hs):
                yy = int(y - 30 + M)
                if 0 <= yy and yy + l.height <= zh + 2*M:
                    zone.alpha_composite(l, (int((W - l.width)/2), yy))
                y += h
            drew = True
        if not drew: return
        zone = zone.crop((0, M, W, M + zh))
        fe = 90
        ramp = np.ones(zh, np.float32)
        ramp[:fe] = np.linspace(0, 1, fe); ramp[-fe:] = np.linspace(1, 0, fe)
        a = np.array(zone.split()[3], np.float32) * ramp[:, None]
        zone.putalpha(Image.fromarray(a.astype(np.uint8)))
        out.alpha_composite(zone, (0, y0))

    def intro(self, t):
        st0 = 0.0
        out = self.intro_bg(t)
        # vignette
        rays = self.rays.rotate(t*8, resample=Image.BILINEAR)
        out.alpha_composite(rays, (int(W/2-750), int(640-750)))
        dg = self.drum_gold.rotate(-t*10, resample=Image.BILINEAR)
        pd = ease((t-0.1)/1.0)
        if pd > 0:
            dg2 = dg.copy(); dg2.putalpha(dg.split()[3].point(lambda v: int(v*pd)))
            out.alpha_composite(dg2, (int(W/2-450), int(640-450)))
        self.cameos(out, t)
        self.particles(out, t, (255, 214, 130))
        # Kiet circle pop
        p = (t - 0.3)/0.9
        if p > 0:
            sc = max(0.05, eob(p)); dd = 470
            kk = KIETS[int(max(0, t-6)//4.5) % len(KIETS)] if t > 6 else 'kietred'
            prevk = KIETS[int(max(0, t-6-0.01)//4.5 - 1) % len(KIETS)] if t > 6 else None
            pp = 1.0
            if t > 10.5:
                ph = (t-6) % 4.5
                if ph < 0.6: pp = ease(ph/0.6); prevk = KIETS[(int((t-6)//4.5)-1) % len(KIETS)]
                else: prevk = None
            else: prevk = None
            glow = 0.6 + 0.4*math.sin(t*3)
            cp = self.circle_portrait(kk, dd, 1.05 + 0.03*math.sin(t*0.8), t, glow, prevk, pp)
            if sc != 1: cp = cp.resize((max(1, int(cp.width*sc)), max(1, int(cp.height*sc))), Image.BILINEAR)
            out.alpha_composite(cp, (int(W/2 - cp.width/2), int(640 - cp.height/2)))
        # ribbon name
        pr = ease((t - 2.4)/0.7)
        if pr > 0:
            rib = self.ribbon('Ngài Ngô Tuấn Kiệt', 560)
            x = int(W/2 - rib.width/2 + (1-pr)*-700)
            out.alpha_composite(rib, (x, 900))
        # stamp
        ts = t - 3.0
        if ts > 0: self.draw_stamp(out, ts, 820, 820)
        # title letters drop
        self.title(out, t)
        # verse/subtitle zone
        i = self.seg_at(t)
        if t < 10.4 or t >= 10.4:
            self.scroll(out, t, [0, 1], self.dark_lines, 985, 1395)
        # flash out to parchment
        return out

    def cameo(self, key, w, h):
        ck = ('cam', key, w, h)
        if ck in self.cache: return self.cache[ck]
        im = R1.cover(self.P[key], w, h, 1.0, FOCUS[key] if key in FOCUS else (0.5, 0.15))
        im = ImageEnhance.Brightness(im).enhance(0.95)
        m = Image.new('L', (w, h)); ImageDraw.Draw(m).ellipse([w*0.08, h*0.05, w*0.92, h*0.95], fill=255)
        m = m.filter(ImageFilter.GaussianBlur(w*0.07))
        o = im.convert('RGBA'); o.putalpha(m)
        self.cache[ck] = o; return o

    def intro_bg(self, t):
        if 'ibg' not in self.cache:
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            r = np.sqrt(((xx-W/2)/W)**2 + ((yy-640)/H)**2)
            c0 = np.array([120, 62, 24], np.float32); c1 = np.array([28, 10, 4], np.float32)
            tt = np.clip(r/0.75, 0, 1)[..., None]
            self.cache['ibg'] = Image.fromarray((c0*(1-tt) + c1*tt).astype(np.uint8)).convert('RGBA')
        out = self.cache['ibg'].copy()
        # Ngoc Hoang large and faint behind everything
        nh = self.cameo('ngochoang', 900, 1100)
        a = 0.38*ease(t/1.5)
        z = nh.copy(); z.putalpha(nh.split()[3].point(lambda v: int(v*a)))
        out.alpha_composite(z, (90, int(60 - t*2)))
        out.alpha_composite(self.map_gold, (180, 140))
        return out

    def cameos(self, out, t):
        # four prophets around, appearing one by one, floating
        spots = [('hps', -20, 250, 0.3, 'Đức Huỳnh Phú Sổ'), ('trangtrinh', 800, 250, 0.6, 'Trạng Trình'), ('phatthay', -20, 600, 0.9, 'Phật Thầy Tây An'), ('suvai', 800, 600, 1.2, 'Sư Vãi Bán Khoai')]
        for q, (key, x, y, d0, nm) in enumerate(spots):
            p = ease((t - d0)/0.9)
            if p <= 0: continue
            cm = self.cameo(key, 300, 380)
            cm2 = cm.copy(); cm2.putalpha(cm.split()[3].point(lambda v, p=p: int(v*0.85*p)))
            fy = math.sin(t*0.9 + q*1.7)*10
            xx = int(x + (1-p)*(-60 if x < 500 else 60))
            out.alpha_composite(cm2, (xx, int(y + fy)))
            nl = self.cache.get(('cn', nm))
            if nl is None:
                nl = text_layer(nm, font('NotoSerif.ttf', 24, 'Bold'), color=(255, 214, 120)); self.cache[('cn', nm)] = nl
                sh = Image.new('RGBA', nl.size, (0, 0, 0, 0)); sh.putalpha(nl.split()[3].filter(ImageFilter.GaussianBlur(4)))
                base = Image.new('RGBA', nl.size); base.alpha_composite(sh, (2, 3)); base.alpha_composite(nl); nl = base; self.cache[('cn', nm)] = nl
            n2 = nl.copy(); n2.putalpha(nl.split()[3].point(lambda v, p=p: int(v*p)))
            out.alpha_composite(n2, (int(xx + 150 - nl.width/2), int(y + 335 + fy)))

    def ribbon(self, text, w):
        key = ('rib', text, w)
        if key in self.cache: return self.cache[key]
        h = 86; im = Image.new('RGBA', (w+60, h)); d = ImageDraw.Draw(im)
        d.polygon([(0, 10), (40, 10), (30, h/2), (40, h-10), (0, h-10), (14, h/2)], fill=(122, 14, 10))
        d.polygon([(w+60, 10), (w+20, 10), (w+30, h/2), (w+20, h-10), (w+60, h-10), (w+46, h/2)], fill=(122, 14, 10))
        d.rectangle([30, 0, w+30, h], fill=(178, 30, 24)); d.rectangle([30, 6, w+30, h-6], outline=GOLD, width=3)
        f = font('DancingScript.ttf', 56)
        tl = text_layer(text, f, color=(255, 226, 140))
        im.alpha_composite(tl, (int((w+60-tl.width)/2), int((h-tl.height)/2) - 4))
        self.cache[key] = im; return im

    def draw_stamp(self, out, ts, cx, cy, big=1.0):
        p = min(1, ts/0.45)
        if p < 0.6: sc = 2.6 - 1.7*(p/0.6)
        elif p < 1: sc = 0.9 + 0.1*((p-0.6)/0.4)
        else: sc = 1.0
        sc *= big
        s = self.stamp
        si = s.resize((max(1, int(s.width*sc)), max(1, int(s.height*sc))), Image.BILINEAR)
        if p < 0.6: si.putalpha(si.split()[3].point(lambda v, q=p/0.6: int(v*q)))
        out.alpha_composite(si, (int(cx - si.width/2), int(cy - si.height/2)))

    def title(self, out, t):
        key = 'titleL'
        if key not in self.cache:
            f1 = font('NotoSerif.ttf', 64, 'Black')
            letters = []
            for ch in 'SẤM CƠ VỀ':
                letters.append(self.gold_text(ch, f1, 5) if ch != ' ' else None)
            f2 = font('NotoSerif.ttf', 112, 'Black')
            self.cache[key] = (letters, self.gold_text('MINH VƯƠNG', f2, 8))
        letters, mv = self.cache[key]
        # row 1: letters drop with bounce
        sp = 24; widths = [(l.width - 40 if l else sp) for l in letters]; tw = sum(widths)
        x = (W - tw)/2
        for q, l in enumerate(letters):
            if l is not None:
                p = (t - 0.9 - q*0.08)/0.55
                if p > 0:
                    dy = (1 - eob(p))*-180
                    a = min(1, p*3)
                    im = l if a >= 1 else l.copy()
                    if a < 1: im.putalpha(l.split()[3].point(lambda v, a=a: int(v*a)))
                    out.alpha_composite(im, (int(x - 20), int(150 + dy - 20)))
            x += widths[q]
        # row 2: MINH VƯƠNG slam
        p = (t - 1.8)/0.6
        if p > 0:
            sc = 3.0 - 2.0*ease(p) if p < 1 else 1.0 + 0.03*math.sin((t-2.4)*4)
            shake = (math.sin(t*90)*10*(1-min(1, (t-2.4)/0.3))) if 2.4 < t < 2.7 else 0
            im = mv.resize((max(1, int(mv.width*sc)), max(1, int(mv.height*sc))), Image.BILINEAR)
            a = min(1, p*2)
            if a < 1: im.putalpha(im.split()[3].point(lambda v, a=a: int(v*a)))
            out.alpha_composite(im, (int(W/2 - im.width/2 + shake), int(300 - im.height/2)))
            # shine sweep
            if 2.4 < t < 3.4:
                sx = int(-200 + (t-2.4)*1500)
                sh = Image.new('RGBA', mv.size); ImageDraw.Draw(sh).polygon([(sx, 0), (sx+70, 0), (sx+20, mv.height), (sx-50, mv.height)], fill=(255, 255, 230, 190))
                sh.putalpha(ImageChops.multiply(sh.split()[3], mv.split()[3]))
                out.alpha_composite(sh, (int(W/2 - mv.width/2), int(300 - mv.height/2)))
            if 2.35 < t < 2.6:  # impact flash
                fl = Image.new('RGBA', (W, H), (255, 240, 200, int(160*(1-(t-2.35)/0.25)))); out.alpha_composite(fl)

    def gold_text(self, txt, f, stroke):
        d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
        bb = d0.textbbox((0, 0), txt, font=f, stroke_width=stroke)
        w, h = bb[2]-bb[0]+40, bb[3]-bb[1]+40
        m = Image.new('L', (w, h)); ImageDraw.Draw(m).text((20-bb[0], 20-bb[1]), txt, font=f, fill=255)
        st = Image.new('L', (w, h)); ImageDraw.Draw(st).text((20-bb[0], 20-bb[1]), txt, font=f, fill=255, stroke_width=stroke)
        yy = np.linspace(0, 1, h)[:, None]
        grad = np.zeros((h, w, 3), np.float32)
        top = np.array([255, 243, 176]); mid = np.array([228, 168, 44]); bot = np.array([150, 90, 10])
        g = np.where((yy < 0.5)[..., None], top + (mid-top)*(yy/0.5)[..., None], mid + (bot-mid)*((yy-0.5)/0.5)[..., None])
        grad = np.broadcast_to(g, (h, w, 3))
        out = Image.new('RGBA', (w, h))
        shadow = Image.new('RGBA', (w, h), (40, 0, 0, 0)); shadow.putalpha(st.filter(ImageFilter.GaussianBlur(6)))
        out.alpha_composite(shadow, (4, 6))
        so = Image.new('RGBA', (w, h), (120, 10, 8, 255)); so.putalpha(st); out.alpha_composite(so)
        gi = Image.fromarray(grad.astype(np.uint8)).convert('RGBA'); gi.putalpha(m); out.alpha_composite(gi)
        return out

    def draw_verse_dark(self, out, t, i):
        st, en, kind, sec, lines, k = T[i]
        lt = t - st
        if kind == 't':
            show = ['Tổng hợp những đoạn Sấm Cơ', 'nói về MINH VƯƠNG']
            names = []
        else:
            show = lines; names = []
        key = ('dk', i)
        if key not in self.cache:
            f = font('DancingScript.ttf', 62)
            Ls = []
            for ln in show:
                lay = text_layer(ln, f, color=(255, 240, 205))
                a = np.array(lay); kwmask = (a[..., 0] > 150) & (a[..., 1] < 80)
                a[kwmask, 0:3] = (255, 200, 70); lay = Image.fromarray(a)
                Ls.append(lay)
            nf = font('NotoSerif.ttf', 30, 'Bold')
            Ns = [text_layer(n, nf, color=(255, 214, 120)) for n in names]
            self.cache[key] = (Ls, Ns)
        Ls, Ns = self.cache[key]
        y = 1040
        base = 3.2 if i == 0 else 0.3
        for j, lay in enumerate(Ls):
            p = (lt - base - j*1.6)/0.7
            if p > 0:
                e = ease(p); a = e*max(0, 1 - max(0, 1 - (en - t)/0.4))
                im = lay.copy(); im.putalpha(lay.split()[3].point(lambda v, a=a: int(v*a)))
                sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(im.split()[3].filter(ImageFilter.GaussianBlur(5)).point(lambda v: int(v*0.9)))
                yy = int(y - 30 + (1-e)*90)
                out.alpha_composite(sh, (int((W-im.width)/2)+3, yy+4)); out.alpha_composite(im, (int((W-im.width)/2), yy))
            y += lay.height - 36
        if Ns:  # names pop one by one in a row (2x2)
            for q, nl in enumerate(Ns):
                p = (lt - 4.0 - q*0.5)/0.45
                if p > 0:
                    sc = max(0.05, eob(p))
                    im = nl.resize((max(1, int(nl.width*sc)), max(1, int(nl.height*sc))), Image.BILINEAR)
                    cx = W/2 + (-230 if q % 2 == 0 else 230); cy = 1250 + (q//2)*62
                    out.alpha_composite(im, (int(cx - im.width/2), int(cy - im.height/2)))

    # ---------- body ----------
    def body(self, t):
        i = self.seg_at(t); st, en, kind, sec, lines, k = T[i]
        out = self.bg.copy()
        # rotating drum behind stage
        dr = self.drum.rotate(t*6, resample=Image.BILINEAR)
        out.alpha_composite(dr, (int(W/2-500), int(640-500)))
        # header
        name, sub, pkey = S[sec]
        ss = max(s for j, s in self.sec_start.items() if j <= i)
        hp = ease((t - ss)/0.7)
        hl = self.cache.get(('hd', sec))
        if hl is None:
            hl = (text_layer(name, font('DancingScript.ttf', 62), color=BRN), sub); self.cache[('hd', sec)] = hl
        lay, sb = hl
        out.alpha_composite(lay, (int((W-lay.width)/2 + (1-hp)*-500), 124))
        d = ImageDraw.Draw(out); fs = font('NotoSerif.ttf', 22, 'SemiBold'); sw = d.textlength(sb, font=fs)
        d.text(((W-sw)/2, 226), sb, font=fs, fill=INK + (int(255*hp),))
        if sec == 'pt':
            self.grid_scene(out, t, i, ss)
            self.particles(out, t, (150, 100, 40))
            self.scroll(out, t, [j for j in (i-1, i, i+1) if j >= 2], self.text_lines, 1030, 1392)
            if t - ss < 0.35:
                out.alpha_composite(Image.new('RGBA', (W, H), (255, 236, 190, int(200*(1 - (t-ss)/0.35)))))
            d = ImageDraw.Draw(out); px = int(80 + (W-160)*t/684)
            d.line([(80, H-64), (W-80, H-64)], fill=(150, 116, 64), width=2); d.line([(80, H-64), (px, H-64)], fill=RED, width=4)
            d.regular_polygon((px, H-64, 7), 4, rotation=45, fill=RED)
            return out
        # layout interpolation N <-> K
        def kstate(j): return 1.0 if (T[j][5] or T[j][2] == 'o') else 0.0
        cur = kstate(i); prv = kstate(i-1) if i > 0 else cur
        q = ease((t - st)/0.9)
        f = prv + (cur - prv)*q
        if pkey == 'kiet': pkey = 'ngochoang'
        # prophet arch: N big, K small
        ax = lerp(110, 70, f); ay = lerp(290, 300, f); aw = lerp(540, 300, f); ah = lerp(660, 380, f)
        z = 1.04 + 0.06*math.sin((t-ss)*0.25)
        pim = R1.cover(self.P[pkey], int(aw), int(ah), z, FOCUS[pkey])
        if ss == st and t - st < 0.7 and i > 0:  # new section: flip-in
            pp = ease((t-st)/0.7)
            pim = pim.resize((max(1, int(aw*pp)), int(ah)), Image.BILINEAR)
            off = (aw - pim.width)/2
        else: off = 0
        am = arch_mask(pim.width, pim.height)
        fr = Image.new('RGBA', (pim.width+20, pim.height+20))
        fm = arch_mask(pim.width+20, pim.height+20)
        fr.paste(Image.new('RGBA', fr.size, BRN+(255,)), (0, 0), fm)
        fr.paste(pim, (10, 10), am)
        out.alpha_composite(fr, (int(ax+off-10), int(ay-10)))
        # prophet name label
        pf = font('DancingScript.ttf', int(lerp(46, 34, f)))
        pl = self.cache.get(('pl', pkey, int(lerp(46, 34, f))))
        if pl is None:
            pl = text_layer(S[sec][0] if S[sec][2] != 'kiet' else 'Ngọc Hoàng Thượng Đế', pf, color=BRN); self.cache[('pl', pkey, int(lerp(46, 34, f)))] = pl
        out.alpha_composite(pl, (int(ax + aw/2 - pl.width/2), int(ay + ah - 20)))
        # kiet circle: N small, K big
        cx = lerp(830, 650, f); cy = lerp(790, 630, f); dd = int(lerp(300, 560, f))
        kk = KIETS[self.kcount[i]]
        pk = KIETS[self.kcount[i-1]] if i > 0 else kk
        pp = ease((t-st)/0.6) if pk != kk else 1.0
        glow = f*(0.6 + 0.4*math.sin(t*3))
        cp = self.circle_portrait(kk, dd, 1.04 + 0.03*math.sin(t*0.6), t, glow, pk if pp < 1 else None, pp)
        out.alpha_composite(cp, (int(cx - cp.width/2), int(cy - cp.height/2)))
        # kiet label: one ribbon style, scaled with circle
        rib = self.ribbon('Ngài Ngô Tuấn Kiệt', 520)
        rs = lerp(0.62, 1.0, f)
        rb = rib.resize((int(rib.width*rs), int(rib.height*rs)), Image.LANCZOS) if rs < 0.999 else rib
        out.alpha_composite(rb, (int(cx - rb.width/2), int(cy + dd/2 + lerp(8, 14, f))))
        if f > 0.5:
            kb = i
            while kb > 0 and kstate(kb-1) > 0: kb -= 1
            self.draw_stamp(out, t - T[kb][0] - 0.9, cx + dd*0.36, cy + dd*0.30)
        self.particles(out, t, (150, 100, 40))
        # verse
        self.scroll(out, t, [j for j in (i-1, i, i+1) if j >= 2], self.text_lines, 1030, 1392)
        # section transition flash
        if t - ss < 0.35 and i > 0:
            a = int(200*(1 - (t-ss)/0.35))
            out.alpha_composite(Image.new('RGBA', (W, H), (255, 236, 190, a)))
        # progress
        d = ImageDraw.Draw(out); px = int(80 + (W-160)*t/684)
        d.line([(80, H-64), (W-80, H-64)], fill=(150, 116, 64), width=2); d.line([(80, H-64), (px, H-64)], fill=RED, width=4)
        d.regular_polygon((px, H-64, 7), 4, rotation=45, fill=RED)
        return out

    def grid_scene(self, out, t, i, ss):
        if 'grid' not in self.cache:
            g = Image.open(A + '/hanviet.jpg').convert('RGB')
            gw = 650; gh = int(g.height*gw/g.width)
            g = g.resize((gw, gh), Image.LANCZOS)
            fr = Image.new('RGBA', (gw+24, gh+24), BRN+(255,))
            ImageDraw.Draw(fr).rectangle([5, 5, gw+18, gh+18], outline=GOLD, width=3)
            fr.paste(g, (12, 12))
            self.cache['grid'] = fr
        fr = self.cache['grid']
        p = ease((t - ss)/0.8)
        sc = 0.85 + 0.15*p
        im = fr if p >= 1 else fr.resize((int(fr.width*sc), int(fr.height*sc)), Image.BILINEAR)
        if p < 1: im.putalpha(im.split()[3].point(lambda v: int(v*p)))
        x = int(W/2 - im.width/2); y = int(300 + (fr.height - im.height)/2)
        out.alpha_composite(im, (x, y))
        # Phat Thay small circle top-left, Ngai small circle bottom-right
        pc = self.circle_portrait('phatthay', 170, 1.05, t, 0.0)
        out.alpha_composite(pc, (int(115 - pc.width/2), int(380 - pc.height/2)))
        kk = T[i][5]
        glow = (0.6 + 0.4*math.sin(t*3)) if kk else 0.0
        dd = 200 if kk else 180
        kc = self.circle_portrait('kietred', dd, 1.04, t, glow)
        out.alpha_composite(kc, (int(965 - kc.width/2), int(850 - kc.height/2)))
        rib = self.ribbon('Ngài Ngô Tuấn Kiệt', 520)
        rb = rib.resize((int(rib.width*0.55), int(rib.height*0.55)), Image.LANCZOS)
        out.alpha_composite(rb, (int(W - 30 - rb.width), 960))
        pl = text_layer('Phật Thầy', font('DancingScript.ttf', 34), color=BRN)
        out.alpha_composite(pl, (int(105 - pl.width/2), 450))
        if kk:
            kb = i
            while kb > 0 and T[kb-1][5] and T[kb-1][3] == 'pt': kb -= 1
            self.draw_stamp(out, t - T[kb][0] - 0.9, 975, 690, 0.65)

    def render(self, t):
        if t < 20.6:
            out = self.intro(t)
            if t > 20.15:  # golden flash into parchment
                a = int(255*min(1, (t-20.15)/0.45)); out.alpha_composite(Image.new('RGBA', (W, H), (255, 236, 190, a)))
        else:
            out = self.body(t)
        return out.convert('RGB')

def run(f0, f1, outp):
    r = V()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', outp], stdin=subprocess.PIPE)
    for fi in range(f0, f1):
        p.stdin.write(r.render(fi/FPS).tobytes())
        if fi % 500 == 0: print(outp, fi, flush=True)
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    if sys.argv[1] == 'still':
        r = V()
        for ts in sys.argv[3:]:
            r.render(float(ts)).save(f'{sys.argv[2]}/s2_{ts}.jpg', quality=85)
    else:
        run(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
