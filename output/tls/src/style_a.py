import sys,random,math
sys.path.insert(0,'/tmp/claude-0/s/111633287939/scratchpad/r')
from common import *
random.seed(7)
CY,R=560,360
CYAN=(79,243,255);MAG=(255,91,216);GOLD=(255,214,102)
# background
bg=Image.new('RGBA',(W,H))
a=np.linspace(0,1,H)[:,None]
top=np.array([6,9,32]);bot=np.array([30,12,64])
arr=(top*(1-a)+bot*a)[:,None,:].repeat(W,1).reshape(H,W,3)
bg=Image.fromarray(arr.astype('uint8')).convert('RGBA')
neb=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(neb)
for cx,cy,r,c in [(180,300,330,(120,40,200,90)),(900,250,300,(20,120,220,80)),(800,1100,380,(200,40,160,70)),(200,1200,300,(40,90,220,70))]:
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=c)
bg.alpha_composite(neb.filter(ImageFilter.GaussianBlur(120)))
stars=[(random.uniform(0,W),random.uniform(0,H),random.uniform(0.6,2.6),random.uniform(0,6.28),random.uniform(8,40)) for _ in range(260)]
# circle mask
mask=Image.new('L',(2*R,2*R),0);ImageDraw.Draw(mask).ellipse((0,0,2*R-1,2*R-1),fill=255)
mask=mask.filter(ImageFilter.GaussianBlur(1.5))
# rings
def ring(col,width,r,arcs):
    im=Image.new('RGBA',(2*r+80,2*r+80),(0,0,0,0));d=ImageDraw.Draw(im)
    for s,e in arcs: d.arc((40,40,40+2*r,40+2*r),s,e,fill=col+(255,),width=width)
    g=im.filter(ImageFilter.GaussianBlur(14));g.alpha_composite(im);return g
ring1=ring(CYAN,6,R+16,[(0,110),(140,200),(230,330)])
ring2=ring(MAG,4,R+34,[(20,80),(120,250),(290,340)])
dots=Image.new('RGBA',(2*R+200,2*R+200),(0,0,0,0));dd=ImageDraw.Draw(dots)
for k in range(72):
    an=k*5*math.pi/180;rr=R+58;x=R+100+rr*math.cos(an);y=R+100+rr*math.sin(an);s=3 if k%6 else 6
    dd.ellipse((x-s,y-s,x+s,y+s),fill=(255,255,255,140 if k%6 else 230))
def glow_text(txt,font,col,blur=10):
    d0=ImageDraw.Draw(Image.new('RGBA',(1,1)));bb=d0.textbbox((0,0),txt,font=font)
    w,h=bb[2]-bb[0]+80,bb[3]-bb[1]+80
    im=Image.new('RGBA',(w,h),(0,0,0,0));ImageDraw.Draw(im).text((40-bb[0],40-bb[1]),txt,font=font,fill=col+(255,))
    g=im.filter(ImageFilter.GaussianBlur(blur));g.alpha_composite(im);g.alpha_composite(im);return g
hdr=glow_text('ĐỜI SỐNG NHÂN LOẠI TƯƠNG LAI',F('exo',50),(255,255,255),8)
sub=glow_text('THIÊN LONG SƠN  ·  19/12/26',F('exo',26),CYAN,6)
def chip(txt,em,col,fs=38):
    f=F('BeVietnamPro-Bold.ttf',fs);d0=ImageDraw.Draw(Image.new('RGBA',(1,1)))
    tw=d0.textlength(txt,font=f);e=emoji(em,fs+10) if em else None
    w=int(tw+(fs+30 if e else 0)+56);h=fs+40
    im=Image.new('RGBA',(w+30,h+30),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle((15,15,15+w,15+h),radius=h//2,fill=(255,255,255,28),outline=col+(255,),width=3)
    x=15+28
    if e: im.alpha_composite(e,(x,15+(h-e.height)//2));x+=e.width+14
    d.text((x,15+h//2),txt,font=f,fill=(255,255,255),anchor='lm');return im
def strike(im,p,col=(255,80,100)):
    if p<=0: return im
    im=im.copy();d=ImageDraw.Draw(im);y=im.height//2
    d.line((20,y,20+(im.width-40)*p,y),fill=col+(255,),width=7);return im
CH={}
def gc(k,*a):
    if k not in CH: CH[k]=chip(*a)
    return CH[k]
def scene(base,t):
    d=ImageDraw.Draw(base);ZY=1050
    # 0-2.9 dimension meter
    if t<3.1:
        al=1-prog(t,2.8,0.3)
        labels=['2D','3D','4D','5D']
        for i,l in enumerate(labels):
            on=prog(t,0.3+i*0.55,0.25);x=540+(i-1.5)*200;y=ZY-30
            sc=1+0.25*math.sin(math.pi*on) 
            s=int(70*sc);col=tuple(int(a*(1-on)+b*on) for a,b in zip((70,80,120),CYAN if i<3 else GOLD))
            box=Image.new('RGBA',(200,200),(0,0,0,0));bd=ImageDraw.Draw(box)
            bd.rounded_rectangle((100-s,100-s,100+s,100+s),radius=22,outline=col+(255,),width=5,fill=col+(int(60*on),))
            bd.text((100,100),l,font=F('exo',56),fill=(255,255,255,int(120+135*on)),anchor='mm')
            if on>0: g=box.filter(ImageFilter.GaussianBlur(12));g.alpha_composite(box);box=g
            paste_alpha(base,box,(x,y),al)
        p=prog(t,1.7,0.4)
        if p>0: paste_alpha(base,glow_text('ĐỊA CẦU LÊN 5 CHIỀU',F('exo',58),GOLD,12),(540,ZY+120),eo(p)*al)
    elif t<8.0:
        al=1-prog(t,7.7,0.3);p=eo(prog(t,2.9,1.6));yr=int(2026+3000*p)
        paste_alpha(base,glow_text(f'NĂM {yr}',F('exo',110),CYAN,16),(540,ZY-50),al)
        paste_alpha(base,glow_text('+3.000 NĂM',F('exo',36),GOLD,8),(540,ZY+40),al*prog(t,3.5,0.4))
        for i,(tx,em) in enumerate([('Hạnh phúc','😊'),('Giàu có','💰')]):
            q=prog(t,5.5+i*0.9,0.35)
            if q>0: paste_alpha(base,gc('h'+tx,tx,em,GOLD),(540+(i-0.5)*360,ZY+135+40*(1-eob(q))),al*q)
    elif t<14.4:
        al=1-prog(t,14.1,0.3)
        p=eob(prog(t,8.1,0.6));paste_alpha(base,glow_text('Y KHOA',F('exo',48),CYAN,8),(540,ZY-60),al*p)
        q=prog(t,10.0,0.5);paste_alpha(base,glow_text('NGƯỜI NGOÀI HÀNH TINH',F('exo',64),(255,255,255),12),(540+60*(1-eo(q)),ZY+20),al*q)
        r=prog(t,12.6,0.6)
        if r>0: paste_alpha(base,gc('xd','sẽ xuống Trái Đất','👽',MAG,40),(540,ZY+140),al*r)
    elif t<30.6:
        al=1-prog(t,30.3,0.3)
        paste_alpha(base,glow_text('TRỊ HẾT BỆNH',F('exo',60),CYAN,10),(540,ZY-75),al*eob(prog(t,14.5,0.5)))
        q=prog(t,17.3,0.4)
        if q>0 and t<19.9: paste_alpha(base,gc('bl','kể cả "bệnh lớn" hiện nay','🏥',(255,255,255),36),(540,ZY+40),al*q*(1-prog(t,19.5,0.4)))
        items=[('Ung thư',19.9,'🦠'),('Tiểu đường',21.0,'🍬'),('Cao máu',23.4,'🩸')]
        for i,(tx,st,em) in enumerate(items):
            q=prog(t,st,0.35)
            if q<=0: continue
            c=strike(gc('d'+tx,tx,em,(255,120,140),34),eo(prog(t,26.8+i*0.35,0.4)))
            y=ZY+30+i*0  ;x=[220,540,860][i]
            paste_alpha(base,c,(x,ZY+40+30*(1-eob(q))),al*q)
        z=prog(t,27.9,0.5)
        if z>0: paste_alpha(base,glow_text('KHÔNG CÒN LÀ VẤN ĐỀ',F('exo',50),(110,255,170),12),(540,ZY+145),al*eob(z))
    elif t<40.8:
        al=1-prog(t,40.5,0.3)
        if t<35.7:
            paste_alpha(base,glow_text('TUỔI THỌ',F('exo',58),CYAN,10),(540,ZY-75),al*prog(t,31.8,0.4))
            p=eo(prog(t,33.3,1.4));x0,x1,y=170,910,ZY+20
            d.rounded_rectangle((x0,y-22,x1,y+22),radius=22,outline=(255,255,255,160),width=3)
            if p>0: d.rounded_rectangle((x0+5,y-17,x0+5+(x1-x0-10)*p,y+17),radius=17,fill=GOLD+(255,))
            paste_alpha(base,emoji('❤️',64),(x0+(x1-x0)*p,y),al*prog(t,33.3,0.2))
            paste_alpha(base,glow_text('RẤT CAO · RẤT SUNG SƯỚNG',F('exo',40),GOLD,8),(540,ZY+120),al*prog(t,34.6,0.4))
        else:
            al2=al*prog(t,35.7,0.3)
            paste_alpha(base,emoji('😫',120),(300,ZY),al2*(1-0.6*prog(t,37.9,0.5)))
            s=strike(Image.new('RGBA',(200,60),(0,0,0,0)),prog(t,37.4,0.4))
            paste_alpha(base,glow_text('lam lũ, cực khổ',F('BeVietnamPro-Bold.ttf',34),(255,170,170),6),(300,ZY+110),al2)
            paste_alpha(base,glow_text('➜',F('BeVietnamPro-Bold.ttf',90),CYAN,8),(540,ZY),al*prog(t,37.9,0.3))
            q=eob(prog(t,38.2,0.5))
            paste_alpha(base,emoji('😌',int(120*max(q,0.01))),(780,ZY),al*prog(t,38.2,0.2))
            paste_alpha(base,glow_text('thảnh thơi',F('BeVietnamPro-Bold.ttf',34),(150,255,200),6),(780,ZY+110),al*prog(t,38.4,0.3))
    else:
        p=prog(t,40.7,0.4)
        sh=6*math.sin(t*30)*(1-prog(t,43.5,0.3))
        paste_alpha(base,emoji('💵',150),(540+sh,ZY-30),p)
        q=eo(prog(t,43.6,0.4))
        if q>0:
            d.line((540-110,ZY-30-110,540-110+220*q,ZY-30-110+220*q),fill=(255,80,100),width=14)
            d.line((540+110,ZY-30-110,540+110-220*q,ZY-30-110+220*q),fill=(255,80,100),width=14)
        paste_alpha(base,glow_text('KHÔNG CẦN LÀM NHIỀU TIỀN',F('exo',48),(255,255,255),10),(540,ZY+90),prog(t,42.0,0.4))
        paste_alpha(base,glow_text('Tiền không còn là nhu cầu',F('BeVietnamPro-Bold.ttf',40),GOLD,8),(540,ZY+160),prog(t,45.2,0.4))
def captions(base,t):
    c=cap_at(t)
    if not c: return
    txt,ws,k,dt=c;f=F('BeVietnamPro-ExtraBold.ttf',44);d=ImageDraw.Draw(base)
    lines=wrap(d,txt,f,960);y0=1345-(len(lines)-1)*58;idx=0
    al=min(1,dt/0.12)
    for li,line in enumerate(lines):
        lw=d.textlength(' '.join(line),font=f);x=540-lw/2;y=y0+li*60
        for w in line:
            col=CYAN if idx==k else (255,255,255)
            if idx>k: col=(200,200,220)
            d.text((x+2,y+3),w,font=f,fill=(0,0,0,int(180*al)),anchor='lm')
            d.text((x,y),w,font=f,fill=col+(int(255*al),),anchor='lm')
            x+=d.textlength(w+' ',font=f);idx+=1
def frame(t,vid):
    base=bg.copy();d=ImageDraw.Draw(base)
    for x,y,s,ph,sp in stars:
        yy=(y+t*sp)%H;a=int(150+105*math.sin(t*2+ph))
        d.ellipse((x-s,yy-s,x+s,yy+s),fill=(255,255,255,a))
    paste_alpha(base,sub,(540,80));paste_alpha(base,hdr,(540,130))
    # portal
    pulse=1+0.012*math.sin(t*3)
    base.alpha_composite(dots.rotate(-t*6,resample=Image.BICUBIC),(540-dots.width//2,CY-dots.height//2))
    v=vid.convert('RGBA');v.putalpha(mask);base.alpha_composite(v,(540-R,CY-R))
    r1=ring1.rotate(t*40,resample=Image.BICUBIC);base.alpha_composite(r1,(540-r1.width//2,CY-r1.height//2))
    r2=ring2.rotate(-t*28,resample=Image.BICUBIC);base.alpha_composite(r2,(540-r2.width//2,CY-r2.height//2))
    # UFO beam
    if 9.8<t<14.4:
        p=eo(prog(t,9.8,1.2));al=1-prog(t,14.0,0.4);ux=540;uy=int(-80+(CY-R+40+80)*p)
        beam=Image.new('RGBA',(W,H),(0,0,0,0));bd=ImageDraw.Draw(beam)
        if p>0.8: bd.polygon([(ux-40,uy+30),(ux+40,uy+30),(ux+260,CY+R-40),(ux-260,CY+R-40)],fill=(140,255,220,int(70*al*(p-0.8)/0.2)))
        base.alpha_composite(beam.filter(ImageFilter.GaussianBlur(10)))
        paste_alpha(base,emoji('🛸',150),(ux+12*math.sin(t*4),uy),al)
    scene(base,t);captions(base,t)
    return base
if __name__=='__main__':
    if len(sys.argv)>2:
        import itertools
        for ts in sys.argv[2:]:
            t=float(ts);g=video_reader(f'trim=start={t},setpts=PTS-STARTPTS,crop=680:680:680:340,scale={2*R}:{2*R}',2*R,2*R)
            frame(t,next(g)).convert('RGB').save(f'{sys.argv[1]}_{ts}.jpg',quality=85)
    else:
        render(sys.argv[1],f'crop=680:680:680:340,scale={2*R}:{2*R}',2*R,2*R,frame)
