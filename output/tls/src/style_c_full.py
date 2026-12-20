import sys,math,random
sys.path.insert(0,'/tmp/claude-0/s/111633287939/scratchpad/r')
from common import *
import common
common.DUR=127.2
CAPS.extend([(47.5,48.8,"Đa số người ta thì"),(49.7,51.7,"sợ về già bị bệnh, không có tiền"),(51.7,53.8,"đa số sợ không có chỗ ở"),
(53.8,57.0,"Sau này robot nó xây căn nhà, nó bán rất là rẻ"),(57.0,59.5,"đâu có phải là người đâu, toàn là người xây"),
(59.5,61.8,"cái labor nhân công rất là cao"),(61.8,63.7,"sau này không còn những cái đó nữa"),
(63.7,67.2,"Giờ có người, sau này đi travel rất là nhiều"),(67.2,70.5,"tại vì sự di chuyển rất là tiện lợi"),
(71.2,73.8,"nó chạy đâu có tốn dầu, tốn xăng máy bay"),(73.8,77.1,"giờ mỗi chiếc 777 nó bay qua bay lại"),
(77.1,80.8,"là tốn 40–50 nghìn tiền xăng trên chiếc máy bay"),(80.8,82.6,"Sau này nó chạy bằng"),(83.2,85.7,"sức ép hơi gió, đâu có tốn gì đâu"),
(86.7,88.6,"giống như spaceship vậy đó"),(88.6,90.6,"lẹ nữa, cái vù cái là tới"),
(91.5,94.4,"Nhân loại tương lai gọi là 5 chiều văn minh như vậy"),
(95.5,98.3,"Còn nếu tính bao nhiêu phần trăm"),(98.3,100.7,"đạt đến cái đích điểm 5 chiều đó"),
(100.7,103.9,"thì hôm nay mấy vị nói mới có 50% thôi"),(103.9,106.7,"ông Trump chỉ làm được 70% chuyện của ổng"),
(106.7,111.1,"Nostradamus làm mới được có, hình như 50 à"),(111.6,113.6,"Hanson cũng là một ông tiên"),
(113.6,115.6,"cũng giúp cho cái địa cầu thời nay"),(115.6,117.5,"nó chỉ mới có bắt đầu thôi"),
(117.5,119.8,"Còn phần Sư Phụ lập đạo"),(119.8,121.7,"và đồng thời nói cho thế giới biết"),(122.3,123.6,"là những gì"),
(124.2,127.2,"Cha nói, Cha hứa là đều có thiệt")])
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
    if t>=47.5: return scene2(base,t,dr)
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
def house(dr,cx,cy,p,col=INK):
    draw_path(dr,jit([(cx-90,cy-10),(cx-90,cy+90),(cx+90,cy+90),(cx+90,cy-10)],2,201),clamp(p*3),col,6)
    draw_path(dr,jit([(cx-115,cy),(cx,cy-95),(cx+115,cy)],2,202),clamp(p*3-1),col,6)
    draw_path(dr,jit([(cx-25,cy+90),(cx-25,cy+30),(cx+25,cy+30),(cx+25,cy+90)],2,203),clamp(p*3-2),col,5)
def robot(dr,cx,cy,p,col=INK):
    draw_path(dr,jit([(cx-45,cy-40),(cx+45,cy-40),(cx+45,cy+30),(cx-45,cy+30),(cx-45,cy-40)],2,211),clamp(p*3),col,6)
    draw_path(dr,jit([(cx,cy-40),(cx,cy-70)],1,212),clamp(p*3-1),col,5)
    if p>0.4: dr.ellipse((cx-8,cy-82,cx+8,cy-66),outline=RED,width=4)
    if p>0.55:
        for ex in (-18,18): dr.ellipse((cx+ex-9,cy-20,cx+ex+9,cy-2),fill=(70,170,230),outline=col,width=3)
        draw_path(dr,jit([(cx-18,cy+12),(cx+18,cy+12)],1,213),1,col,4)
    draw_path(dr,jit([(cx-35,cy+30),(cx-35,cy+100),(cx+35,cy+100),(cx+35,cy+30)],2,214),clamp(p*3-1.6),col,6)
    draw_path(dr,jit([(cx+35,cy+50),(cx+80,cy+30),(cx+95,cy+5)],2,215),clamp(p*3-2),col,6)
def plane(dr,cx,cy,p,col=INK,s=1.0):
    pts=[(cx-110*s,cy),(cx+90*s,cy-8*s),(cx+120*s,cy),(cx+90*s,cy+10*s),(cx-110*s,cy+6*s),(cx-110*s,cy)]
    draw_path(dr,jit(pts,1.5,221),clamp(p*2),col,5)
    draw_path(dr,jit([(cx+10*s,cy),(cx-30*s,cy+70*s),(cx-55*s,cy+70*s),(cx-30*s,cy+4*s)],1.5,222),clamp(p*2-1),col,5)
    draw_path(dr,jit([(cx+10*s,cy-4*s),(cx-30*s,cy-60*s),(cx-55*s,cy-60*s),(cx-30*s,cy-2*s)],1.5,223),clamp(p*2-1),col,5)
    draw_path(dr,jit([(cx-95*s,cy),(cx-120*s,cy-40*s),(cx-105*s,cy-40*s),(cx-80*s,cy-2*s)],1.5,224),clamp(p*2-1),col,5)
def swirl(dr,cx,cy,p,seed,col=(70,150,220)):
    pts=[(cx+i*9,cy+12*math.sin(i*0.6)) for i in range(24)]
    pts+=[(cx+216+22*math.cos(a),cy-22+22*math.sin(a)) for a in np.linspace(1.57,-3.5,14)]
    draw_path(dr,jit(pts,1.5,seed),p,col,5)
def rocket(dr,cx,cy,p,col=INK):
    draw_path(dr,jit([(cx-70,cy+25),(cx+40,cy+25),(cx+100,cy),(cx+40,cy-25),(cx-70,cy-25),(cx-70,cy+25)],1.5,231),clamp(p*2),col,6)
    draw_path(dr,jit([(cx-40,cy+25),(cx-75,cy+60),(cx-75,cy+25)],1.5,232),clamp(p*2-1),col,5)
    draw_path(dr,jit([(cx-40,cy-25),(cx-75,cy-60),(cx-75,cy-25)],1.5,233),clamp(p*2-1),col,5)
    if p>0.7: dr.ellipse((cx+10,cy-12,cx+34,cy+12),outline=(70,150,220),width=4)
def bar(base,dr,x,y,w,label,pct,p,col,seed):
    draw_path(dr,jit([(x,y-18),(x+w,y-18),(x+w,y+18),(x,y+18),(x,y-18)],2,seed),clamp(p*2.5),INK,4)
    f=clamp(p*2.5-1)/1.5*pct/100
    if f>0: dr.rounded_rectangle((x+6,y-12,x+6+(w-12)*min(f,pct/100),y+12),radius=6,fill=col+(200,))
    write(base,label,42,(x-14-htext(label,42).width//2,y),prog(p,0,0.3) if False else clamp(p*3))
    if p>0.75 and pct: write(base,f'{pct}%',44,(x+w+60,y),clamp((p-0.75)*4),col)
def scene2(base,t,dr):
    if t<53.8:
        write(base,'Người ta sợ...',58,(300,ZY-120),prog(t,47.5,0.8),INK,hl=prog(t,48.3,0.5))
        items=[('về già, bị bệnh',49.7),('không có tiền',50.9),('không có chỗ ở',51.7)]
        for i,(tx,st) in enumerate(items):
            y=ZY-30+i*72;write(base,'• '+tx,50,(150+htext('• '+tx,50).width//2,y),prog(t,st,0.6))
        # worried face
        q=prog(t,49.0,0.8);cx,cy=830,ZY+10
        draw_path(dr,circle_pts(cx,cy,95,seed=301),q,INK,6)
        if q>0.6:
            for ex in (-32,32): dr.ellipse((cx+ex-8,cy-30,cx+ex+8,cy-14),fill=INK)
            draw_path(dr,jit([(cx-35,cy+45),(cx,cy+25),(cx+35,cy+45)],1,302),prog(t,49.6,0.3),INK,5)
            draw_path(dr,jit([(cx+70,cy-70),(cx+76,cy-50),(cx+70,cy-40)],1,303),prog(t,50.0,0.3),(70,150,220),5)
    elif t<63.7:
        robot(dr,220,ZY-30,prog(t,53.8,1.0));house(dr,520,ZY-20,prog(t,54.4,1.2))
        write(base,'robot xây nhà',50,(820,ZY-110),prog(t,54.4,0.8),INK)
        r=write(base,'bán rất rẻ!',56,(820,ZY-40),prog(t,55.7,0.6),GRN,hl=prog(t,56.2,0.5))
        if t>=57.0:
            write(base,'(bây giờ: người xây,',40,(820,ZY+40),prog(t,57.0,0.8),(110,110,130))
            write(base,'nhân công rất cao $$$)',40,(820,ZY+90),prog(t,59.5,0.8),RED)
            q=prog(t,61.8,0.5)
            if q>0: scribble(dr,640,1000,ZY+90,q,RED,310);write(base,'sẽ không còn',46,(820,ZY+150),prog(t,62.2,0.6),GRN)
    elif t<71.2:
        # suitcase + globe route
        cx,cy=230,ZY
        draw_path(dr,jit([(cx-80,cy-50),(cx+80,cy-50),(cx+80,cy+70),(cx-80,cy+70),(cx-80,cy-50)],2,401),prog(t,63.8,0.8),INK,6)
        draw_path(dr,jit([(cx-30,cy-50),(cx-30,cy-80),(cx+30,cy-80),(cx+30,cy-50)],2,402),prog(t,64.4,0.4),INK,6)
        for k in (-40,40): draw_path(dr,jit([(cx+k,cy-50),(cx+k,cy+70)],1,403+k),prog(t,64.6,0.4),RED,4)
        write(base,'đi du lịch',58,(720,ZY-90),prog(t,65.0,0.6),INK)
        write(base,'rất là nhiều',58,(720,ZY-20),prog(t,65.7,0.6),RED,hl=prog(t,66.2,0.5))
        write(base,'vì đi lại rất tiện lợi',46,(720,ZY+70),prog(t,67.3,1.0),GRN)
        draw_path(dr,jit([(400,ZY+140)]+[(400+i*30,ZY+140-40*math.sin(i/20*math.pi)) for i in range(1,21)],1,410),prog(t,68.5,1.2),(70,150,220),4)
    elif t<80.8:
        plane(dr,260,ZY-30,prog(t,71.2,1.0))
        write(base,'777',44,(260,ZY+70),prog(t,73.9,0.4),INK)
        # fuel pump
        cx,cy=880,ZY-20
        draw_path(dr,jit([(cx-45,cy+90),(cx-45,cy-60),(cx+45,cy-60),(cx+45,cy+90)],2,420),prog(t,71.6,0.6),RED,6)
        draw_path(dr,jit([(cx-25,cy-40),(cx+25,cy-40),(cx+25,cy),(cx-25,cy),(cx-25,cy-40)],1,421),prog(t,72.0,0.4),RED,4)
        draw_path(dr,jit([(cx+45,cy-30),(cx+80,cy-10),(cx+80,cy+60)],1,422),prog(t,72.3,0.4),RED,5)
        write(base,'tốn xăng',48,(cx,cy-110),prog(t,72.3,0.6),RED)
        if t>=73.8: draw_path(dr,jit([(380,ZY-60),(520,ZY-90),(660,ZY-60)],3,423),prog(t,74.0,0.8),INK,4); arrow(dr,jit([(560,ZY+30),(440,ZY+50),(380,ZY+30)],3,424),prog(t,75.0,0.8),INK,4)
        write(base,'mỗi chuyến: 40–50 nghìn',48,(540,ZY+105),prog(t,77.2,1.0),RED,hl=prog(t,78.3,0.6))
        write(base,'tiền xăng!',48,(540,ZY+160),prog(t,78.6,0.6),RED)
    elif t<91.5:
        for k in range(3): swirl(dr,120,ZY-110+k*70,prog(t,81.0+0.3*k,0.8),500+k)
        write(base,'sức ép hơi gió',52,(250,ZY+130),prog(t,83.2,0.8),(70,150,220),hl=prog(t,84.0,0.5))
        write(base,'không tốn gì!',50,(780,ZY-110),prog(t,84.5,0.8),GRN)
        rocket(dr,720,ZY+10,prog(t,86.7,1.0))
        write(base,'như spaceship',46,(760,ZY+100),prog(t,87.0,0.8),INK)
        q=prog(t,88.8,0.6)
        if q>0:
            for k in range(3): draw_path(dr,jit([(560,ZY-20+k*20),(600,ZY-20+k*20)],1,520+k),q,INK,4)
            write(base,'vù... là tới!',58,(780,ZY+170),prog(t,89.3,0.6),RED,hl=prog(t,89.8,0.5))
    elif t<95.5:
        write(base,'Nhân loại tương lai',54,(540,ZY-110),prog(t,91.5,0.8),INK)
        write(base,'5 CHIỀU VĂN MINH',88,(540,ZY+20),prog(t,92.6,0.9),RED)
        draw_path(dr,[(540+390*math.cos(a),ZY+20+95*math.sin(a)) for a in np.linspace(3.3,3.3+6.6,70)],prog(t,93.2,0.9),RED,6)
        for k,(sx,sy) in enumerate([(120,ZY-120),(960,ZY-110),(140,ZY+150),(950,ZY+150)]):
            if t>93.5+0.2*k: write(base,'✶',60,(sx,sy),1,(240,180,40))
    elif t<117.5:
        write(base,'Đích 5 chiều đạt được bao nhiêu?',50,(540,ZY-150),prog(t,95.5,1.2),INK,hl=prog(t,96.8,0.6))
        rows=[('Hôm nay',50,100.7,(240,150,40)),('Ông Trump',70,103.9,GRN),('Nostradamus',50,106.7,(70,150,220)),('Hanson',0,111.6,(150,150,170))]
        for i,(lab,pct,st,col) in enumerate(rows):
            p=prog(t,st,1.6)
            if p>0: bar(base,dr,420,ZY-75+i*72,440,lab,pct,p,col,600+i)
        if t>=115.6: write(base,'mới bắt đầu thôi',38,(640,ZY-75+3*72),prog(t,115.6,0.8),(110,110,130))
    else:
        write(base,'Sư Phụ lập đạo',60,(330,ZY-110),prog(t,117.5,0.9),INK,hl=prog(t,118.4,0.6))
        cx,cy=850,ZY-60
        draw_path(dr,circle_pts(cx,cy,85,seed=701),prog(t,119.8,0.8),INK,6)
        draw_path(dr,jit([(cx-85,cy),(cx+85,cy)],2,702),prog(t,120.4,0.3),INK,4)
        draw_path(dr,jit([(cx,cy-85),(cx-35,cy),(cx,cy+85)],2,703),prog(t,120.5,0.3),INK,4)
        draw_path(dr,jit([(cx,cy-85),(cx+35,cy),(cx,cy+85)],2,704),prog(t,120.6,0.3),INK,4)
        write(base,'nói cho thế giới biết',46,(330,ZY-30),prog(t,119.8,1.0),INK)
        q=prog(t,124.2,0.7)
        if q>0:
            write(base,'Cha nói, Cha hứa',56,(400,ZY+80),q,RED)
            write(base,'= có thiệt!',64,(420,ZY+160),prog(t,125.3,0.6),GRN,hl=prog(t,125.8,0.5))
            draw_path(dr,circle_pts(850,ZY+130,80,seed=710),prog(t,125.0,0.6),GRN,6);tick(dr,850,ZY+130,prog(t,125.6,0.4),1.6)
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
