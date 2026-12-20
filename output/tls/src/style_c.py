import sys,math,random
sys.path.insert(0,'/tmp/claude-0/s/111633287939/scratchpad/r')
from common import *
HAND='PatrickHand-Regular.ttf'
INK=(28,40,110);RED=(220,50,50);GRN=(30,150,80);HL=(255,226,70)
bg=Image.new('RGBA',(W,H),(250,246,234,255));d=ImageDraw.Draw(bg)
for y in range(150,H,56): d.line((0,y,W,y),fill=(196,214,236),width=2)
d.line((92,0,92,H),fill=(240,150,150),width=3)
rng=np.random.default_rng(3);noise=(rng.normal(0,5,(H,W,1))).repeat(3,2)
arr=np.clip(np.array(bg.convert('RGB')).astype(float)+noise,0,255).astype('uint8');bg=Image.fromarray(arr).convert('RGBA')
PW,PH=800,700;VW,VH=740,580
def tape(w=170,h=50,ang=0):
    im=Image.new('RGBA',(w,h),(255,236,150,170));
    dd=ImageDraw.Draw(im)
    for x in range(0,w,14): dd.line((x,0,x-10,h),fill=(255,255,255,40),width=4)
    return im.rotate(ang,expand=True,resample=Image.BICUBIC)
T1=tape(ang=35);T2=tape(ang=-30)
def jit(pts,amp=2.0,seed=1):
    r=random.Random(seed);return [(x+r.uniform(-amp,amp),y+r.uniform(-amp,amp)) for x,y in pts]
def draw_path(dr,pts,p,col,w=6):
    if p<=0 or len(pts)<2: return
    L=[math.dist(pts[i],pts[i+1]) for i in range(len(pts)-1)];tot=sum(L);acc=p*tot;out=[pts[0]]
    for i,l in enumerate(L):
        if acc>=l: out.append(pts[i+1]);acc-=l
        else:
            f=acc/l if l else 0;a,b=pts[i],pts[i+1];out.append((a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f));break
    dr.line(out,fill=col,width=w,joint='curve')
    for q in (out[0],out[-1]): dr.ellipse((q[0]-w/2,q[1]-w/2,q[0]+w/2,q[1]+w/2),fill=col)
def circle_pts(cx,cy,r,n=60,a0=-90,turns=1.08,seed=2):
    return jit([(cx+r*math.cos(math.radians(a0+360*turns*i/n)),cy+r*math.sin(math.radians(a0+360*turns*i/n))) for i in range(n+1)],2.5,seed)
_tc={}
def htext(txt,size,col=INK):
    k=(txt,size,col)
    if k not in _tc:
        f=F(HAND,size);bb=ImageDraw.Draw(Image.new('RGBA',(1,1))).textbbox((0,0),txt,font=f)
        im=Image.new('RGBA',(bb[2]-bb[0]+20,bb[3]-bb[1]+30),(0,0,0,0));ImageDraw.Draw(im).text((10-bb[0],10-bb[1]),txt,font=f,fill=col)
        _tc[k]=im
    return _tc[k]
def write(base,txt,size,xy,p,col=INK,center=True,hl=0):
    if p<=0: return None
    im=htext(txt,size,col);w=int(im.width*clamp(p))
    if w<1: return None
    x,y=xy
    if center: x-=im.width//2;y-=im.height//2
    if hl>0:
        dr=ImageDraw.Draw(base);dr.rounded_rectangle((x,y+im.height*0.35,x+im.width*clamp(hl),y+im.height*0.9),radius=6,fill=HL+(190,))
    base.alpha_composite(im.crop((0,0,w,im.height)),(int(x),int(y)))
    return (x,y,im.width,im.height)
def scribble(dr,x0,x1,y,p,col=RED,seed=4):
    r=random.Random(seed);pts=[]
    n=6
    for i in range(n+1):
        pts.append((x0+(x1-x0)*i/n,y+r.uniform(-7,7)+(-8 if i%2 else 8)))
    draw_path(dr,pts,p,col,6)
def tick(dr,x,y,p,s=1.0,col=GRN):
    draw_path(dr,[(x-22*s,y),(x-6*s,y+18*s),(x+28*s,y-26*s)],p,col,8)
def cross(dr,x,y,r,p,col=RED):
    draw_path(dr,jit([(x-r,y-r),(x+r,y+r)],2,5),clamp(p*2),col,9);draw_path(dr,jit([(x+r,y-r),(x-r,y+r)],2,6),clamp(p*2-1),col,9)
def arrow(dr,pts,p,col=INK,w=6):
    draw_path(dr,pts,p,col,w)
    if p>=1:
        (x0,y0),(x1,y1)=pts[-2],pts[-1];a=math.atan2(y1-y0,x1-x0)
        for da in (2.6,-2.6): dr.line((x1,y1,x1+28*math.cos(a+da),y1+28*math.sin(a+da)),fill=col,width=w)
ZY=1035
def scene(base,t):
    dr=ImageDraw.Draw(base)
    if t<2.9:
        draw_path(dr,circle_pts(300,ZY,105),prog(t,0.1,0.9),INK,6)
        draw_path(dr,jit([(200,ZY-30),(400,ZY-30)],3,7),prog(t,0.9,0.3),INK,4);draw_path(dr,jit([(195,ZY+35),(405,ZY+35)],3,8),prog(t,1.0,0.3),INK,4)
        draw_path(dr,jit([(300,ZY-105),(250,ZY),(300,ZY+105)],3,9),prog(t,1.1,0.3),INK,4)
        write(base,'Địa cầu',40,(300,ZY+150),prog(t,0.6,0.5))
        write(base,'2D',70,(520,ZY),prog(t,1.2,0.25),(120,120,140))
        arrow(dr,jit([(580,ZY),(700,ZY-5),(780,ZY)],2,3),prog(t,1.5,0.4),INK)
        r=write(base,'5D',110,(880,ZY),prog(t,1.8,0.3),RED)
        draw_path(dr,circle_pts(880,ZY,90,seed=11),prog(t,2.1,0.5),RED,5)
        write(base,'5 chiều!',44,(880,ZY+130),prog(t,2.2,0.4),RED)
    elif t<8.0:
        y=ZY-50
        write(base,'2026',64,(200,y),prog(t,2.9,0.3))
        arrow(dr,jit([(290,y),(500,y-12),(760,y)],3,12),prog(t,3.2,0.9),INK)
        write(base,'3.000 năm',38,(525,y-55),prog(t,3.4,0.5),RED)
        write(base,'5026',64,(870,y),prog(t,4.0,0.3),RED)
        for i,(tx,st) in enumerate([('hạnh phúc',5.5),('giàu có',6.6)]):
            x=280+i*420;yy=ZY+90
            write(base,tx,56,(x+30,yy),prog(t,st,0.5),INK,hl=prog(t,st+0.4,0.4))
            tick(dr,x-120,yy,prog(t,st+0.5,0.3))
    elif t<14.4:
        # UFO doodle
        p0=prog(t,8.1,1.2);cx,cy=300,ZY-30
        draw_path(dr,jit([(cx-60,cy-18),(cx-40,cy-62),(cx,cy-75),(cx+40,cy-62),(cx+60,cy-18)],2,21),p0,INK,6)
        draw_path(dr,circle_pts(cx,cy,1,n=40)[:1]+[(cx+150*math.cos(a/40*6.3),cy+30*math.sin(a/40*6.3)) for a in range(41)],prog(t,8.6,0.8),INK,6)
        for i in range(-2,3):
            q=prog(t,9.3+0.1*(i+2),0.2)
            if q>0: dr.ellipse((cx+i*50-9,cy-9,cx+i*50+9,cy+9),fill=HL+(255,),outline=INK,width=3)
        for k,dx in enumerate((-70,0,70)):
            draw_path(dr,jit([(cx+dx*0.4,cy+40),(cx+dx*1.6,cy+175)],3,30+k),prog(t,12.6+0.15*k,0.4),(80,170,120),5)
        write(base,'Y khoa',56,(740,ZY-80),prog(t,8.1,0.5))
        write(base,'người ngoài hành tinh',50,(740,ZY),prog(t,10.0,0.9),RED,hl=prog(t,10.9,0.5))
        write(base,'↓ sẽ xuống đây',48,(740,ZY+90),prog(t,12.6,0.7))
    elif t<30.6:
        write(base,'Trị hết bệnh:',56,(300,ZY-120),prog(t,14.5,0.6),INK,hl=prog(t,15.2,0.5))
        if t<19.9: write(base,'"bệnh lớn" bây giờ',44,(730,ZY-120),prog(t,17.3,0.8),RED)
        items=[('ung thư',19.9),('tiểu đường',21.0),('cao máu',23.4)]
        for i,(tx,st) in enumerate(items):
            y=ZY-30+i*80;bx=200
            draw_path(dr,jit([(bx-60,y-22),(bx-20,y-22),(bx-20,y+18),(bx-60,y+18),(bx-60,y-22)],2,40+i),prog(t,st,0.3),INK,4)
            r=write(base,tx,54,(bx,y),prog(t,st,0.6),INK,center=False) if False else write(base,tx,54,(bx+10+htext(tx,54).width//2,y),prog(t,st,0.6))
            sp=prog(t,26.8+i*0.4,0.5)
            if sp>0:
                scribble(dr,bx+10,bx+20+htext(tx,54).width,y,sp,RED,50+i);tick(dr,bx-40,y-4,prog(t,27.0+i*0.4,0.3),0.7)
        q=prog(t,28.2,0.6)
        if q>0:
            draw_path(dr,circle_pts(800,ZY+40,120,seed=60),q,GRN,6)
            write(base,'không còn',46,(800,ZY+15),prog(t,28.4,0.5),GRN);write(base,'là vấn đề!',46,(800,ZY+70),prog(t,28.8,0.5),GRN)
    elif t<40.8:
        if t<35.7:
            write(base,'tuổi thọ',64,(300,ZY-40),prog(t,31.8,0.6),INK,hl=prog(t,32.5,0.5))
            for k in range(3): arrow(dr,jit([(560+k*70,ZY+40),(560+k*70,ZY-90)],2,70+k),prog(t,33.4+0.25*k,0.3),RED,7)
            write(base,'rất cao',56,(880,ZY-30),prog(t,34.0,0.4),RED)
            # heart
            hp=[(540+40*16*math.sin(a)**3/16*1.6,ZY+130-40*(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))/16*1.6) for a in np.linspace(0,6.283,50)]
            draw_path(dr,jit(hp,1.5,80),prog(t,34.6,0.7),RED,6)
            write(base,'sung sướng',50,(300,ZY+120),prog(t,34.7,0.6))
        else:
            write(base,'lam lũ, cực khổ',56,(300,ZY-40),prog(t,35.6,0.8),INK)
            cross(dr,300,ZY-40,90,prog(t,37.5,0.6))
            write(base,'(như bây giờ)',40,(300,ZY+100),prog(t,37.9,0.6),(120,120,140))
            arrow(dr,jit([(500,ZY-20),(600,ZY-40),(680,ZY-20)],2,90),prog(t,38.6,0.5),INK)
            write(base,'sung sướng',58,(850,ZY-30),prog(t,39.0,0.6),GRN,hl=prog(t,39.5,0.5))
    else:
        cx,cy=280,ZY-10
        draw_path(dr,jit([(cx-110,cy-60),(cx+110,cy-60),(cx+110,cy+60),(cx-110,cy+60),(cx-110,cy-60)],2,100),prog(t,40.7,0.6),GRN,6)
        draw_path(dr,circle_pts(cx,cy,32,seed=101),prog(t,41.1,0.4),GRN,5)
        write(base,'$',60,(cx,cy),prog(t,41.3,0.3),GRN)
        cross(dr,cx,cy,120,prog(t,43.4,0.6))
        write(base,'làm nhiều tiền?',50,(780,ZY-90),prog(t,40.9,0.8))
        write(base,'không cần nữa',56,(780,ZY-15),prog(t,42.9,0.7),RED,hl=prog(t,43.6,0.5))
        write(base,'tiền ≠ nhu cầu',58,(780,ZY+80),prog(t,45.2,0.7),INK)
def frame(t,vid):
    base=bg.copy();dr=ImageDraw.Draw(base)
    # title
    hp=prog(t,0.2,0.8)
    write(base,'Đời sống nhân loại tương lai',62,(540,80),1.0,INK,hl=hp)
    # polaroid
    pol=Image.new('RGBA',(PW,PH),(255,255,255,255));pol.paste(vid,((PW-VW)//2,30))
    ImageDraw.Draw(pol).text((PW//2,PH-45),'Thiên Long Sơn · 19/12/26',font=F(HAND,40),fill=(70,70,90),anchor='mm')
    ang=-2.2+0.5*math.sin(t*0.8)
    big=Image.new('RGBA',(PW+80,PH+80),(0,0,0,0));sh=Image.new('RGBA',big.size,(0,0,0,0))
    ImageDraw.Draw(sh).rectangle((44,50,44+PW,50+PH),fill=(0,0,0,70));big.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)));big.alpha_composite(pol,(40,40))
    big=big.rotate(ang,resample=Image.BICUBIC,expand=True)
    base.alpha_composite(big,(540-big.width//2,505-big.height//2))
    base.alpha_composite(T1,(150,140));base.alpha_composite(T2,(800,140))
    scene(base,t)
    c=cap_at(t)
    if c:
        txt,ws,k,dt=c;f=F(HAND,56);lines=wrap(dr,txt,f,960);y0=1330-(len(lines)-1)*58;idx=0
        for li,line in enumerate(lines):
            lw=dr.textlength(' '.join(line),font=f);x=540-lw/2;y=y0+li*58
            for w in line:
                ww=dr.textlength(w,font=f)
                if idx==k: dr.rounded_rectangle((x-6,y-14,x+ww+6,y+22),radius=6,fill=HL+(200,))
                dr.text((x,y),w,font=f,fill=(30,30,40),anchor='lm');x+=dr.textlength(w+' ',font=f);idx+=1
    return base
VF=f'crop=1150:901:435:179,scale={VW}:{VH}'
if __name__=='__main__':
    if len(sys.argv)>2:
        for ts in sys.argv[2:]:
            t=float(ts);g=video_reader(f'trim=start={t},setpts=PTS-STARTPTS,'+VF,VW,VH)
            frame(t,next(g)).convert('RGB').save(f'{sys.argv[1]}_{ts}.jpg',quality=85)
    else: render(sys.argv[1],VF,VW,VH,frame)
