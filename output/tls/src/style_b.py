import sys,math
sys.path.insert(0,'/tmp/claude-0/s/111633287939/scratchpad/r')
from common import *
OR=(255,90,31);NAVY=(16,24,48);INK=(22,22,28);PAPER=(244,241,234)
VX,VY,VW,VH=40,150,1000,620
bg=Image.new('RGBA',(W,H),PAPER+(255,));d=ImageDraw.Draw(bg)
for x in range(0,W,40): d.line((x,0,x,H),fill=(230,226,216),width=1)
for y in range(0,H,40): d.line((0,y,W,y),fill=(230,226,216),width=1)
d.rectangle((0,0,W,118),fill=NAVY);d.rectangle((0,118,W,126),fill=OR)
d.text((40,40),'BẢN TIN',font=F('BeVietnamPro-Black.ttf',34),fill=OR,anchor='lm')
d.text((40,84),'TỪ NĂM 5026',font=F('BeVietnamPro-Black.ttf',40),fill=(255,255,255),anchor='lm')
d.rounded_rectangle((VX-8,VY-8,VX+VW+8,VY+VH+8),radius=26,fill=(255,255,255))
shadow=Image.new('RGBA',(W,H),(0,0,0,0));ImageDraw.Draw(shadow).rounded_rectangle((VX,VY+14,VX+VW,VY+VH+20),radius=26,fill=(0,0,0,70))
bg2=Image.new('RGBA',(W,H),(0,0,0,0));bg2.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(16)));bg2.alpha_composite(bg)
bg=Image.alpha_composite(Image.new('RGBA',(W,H),PAPER+(255,)),bg)
vmask=Image.new('L',(VW,VH),0);ImageDraw.Draw(vmask).rounded_rectangle((0,0,VW-1,VH-1),radius=20,fill=255)
# ticker
TK='  🧠 Tần số thông minh từ 2D lên 5D   •   😊 3000 năm sau: hạnh phúc, giàu có, sống thọ   •   👽 Người ngoài hành tinh xuống trị bệnh   •   💸 Tiền không còn là nhu cầu   •   🤖 Nhà giá rẻ do robot xây   •   ✈️ Du lịch nhanh, tiện, rẻ   •'
def build_ticker():
    f=F('BeVietnamPro-Bold.ttf',32);parts=[];x=0;import re
    segs=re.split(r'(🧠|😊|👽|💸|🤖|✈️)',TK)
    tmp=ImageDraw.Draw(Image.new('RGBA',(1,1)))
    wtot=sum(44 if s in('🧠','😊','👽','💸','🤖','✈️') else int(tmp.textlength(s,font=f)) for s in segs)
    im=Image.new('RGBA',(wtot+10,60),(0,0,0,0));dd=ImageDraw.Draw(im)
    for s in segs:
        if s in('🧠','😊','👽','💸','🤖','✈️'): im.alpha_composite(emoji(s,38),(x,11));x+=44
        else: dd.text((x,30),s,font=f,fill=(255,255,255),anchor='lm');x+=int(tmp.textlength(s,font=f))
    return im
TIM=build_ticker()
HEADS=[(0,'ĐỊA CẦU SẼ LÊN','5 CHIỀU'),(2.9,'3.000 NĂM SAU:','HẠNH PHÚC, GIÀU CÓ'),(8.1,'Y KHOA CỦA','NGƯỜI NGOÀI HÀNH TINH'),
(14.5,'BỆNH NAN Y','SẼ ĐƯỢC CHỮA HẾT'),(31.8,'NHÂN LOẠI SỐNG','RẤT THỌ, SUNG SƯỚNG'),(40.7,'TIỀN BẠC','KHÔNG CÒN LÀ NHU CẦU')]
def card(x,y,w,h,em,label,value,al,vcol=INK,strike=0):
    im=Image.new('RGBA',(w+40,h+40),(0,0,0,0));dd=ImageDraw.Draw(im)
    sh=Image.new('RGBA',im.size,(0,0,0,0));ImageDraw.Draw(sh).rounded_rectangle((20,28,20+w,28+h),radius=22,fill=(0,0,0,50))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    dd.rounded_rectangle((20,20,20+w,20+h),radius=22,fill=(255,255,255))
    dd.rounded_rectangle((20,20,20+w,32),radius=6,fill=OR)
    e=emoji(em,62);im.alpha_composite(e,(20+w//2-e.width//2,44))
    dd.text((20+w//2,128),label,font=F('BeVietnamPro-Bold.ttf',28),fill=(90,90,100),anchor='mm')
    dd.text((20+w//2,178),value,font=F('BeVietnamPro-Black.ttf',42),fill=vcol,anchor='mm')
    if strike>0:
        dd.line((40,128,40+(w-40)*strike,128),fill=(230,40,40),width=5)
    paste_alpha(bg_cur[0],im,(x,y),al,center=False)
bg_cur=[None]
def frame(t,vid):
    base=bg.copy();bg_cur[0]=base;d=ImageDraw.Draw(base)
    # live dot + clock
    on=(int(t*2)%2==0)
    d.ellipse((770,48,792,70),fill=(255,50,50) if on else (120,30,30))
    d.text((804,59),'TRỰC TIẾP',font=F('BeVietnamPro-Black.ttf',28),fill=(255,255,255),anchor='lm')
    d.text((1040,95),'20.12.5026 · 08:%02d'%(30+int(t)//60),font=F('BeVietnamPro-Medium.ttf',22),fill=(170,180,210),anchor='rm')
    v=vid.convert('RGBA');v.putalpha(vmask);base.alpha_composite(v,(VX,VY))
    # lower third on video
    p=eo(prog(t,0.3,0.6));lx=VX+30-int(500*(1-p))
    d.rounded_rectangle((lx,VY+VH-120,lx+380,VY+VH-70),radius=8,fill=OR)
    d.text((lx+20,VY+VH-95),'THIÊN LONG SƠN',font=F('BeVietnamPro-Black.ttf',30),fill=(255,255,255),anchor='lm')
    d.rounded_rectangle((lx,VY+VH-66,lx+470,VY+VH-26),radius=8,fill=(255,255,255,235))
    d.text((lx+20,VY+VH-46),'Dự báo đời sống nhân loại tương lai',font=F('BeVietnamPro-Bold.ttf',22),fill=INK,anchor='lm')
    # headline
    cur=[h for h in HEADS if h[0]<=t][-1];hp=prog(t,cur[0],0.5);HY=800
    wbar=int(1000*eo(hp))
    d.rectangle((40,HY,40+wbar,HY+8),fill=OR)
    if hp>0.2:
        a=int(255*prog(t,cur[0]+0.1,0.35))
        d.text((40,HY+42),cur[1],font=F('BeVietnamPro-Bold.ttf',34),fill=(90,90,100,a),anchor='lm')
        d.text((40,HY+100),cur[2],font=F('BeVietnamPro-Black.ttf',60),fill=INK+(a,),anchor='lm')
    # cards
    CY0=960;cw,ch=300,210
    def show(items):
        for i,(st,em,lab,val,col,sk) in enumerate(items):
            q=prog(t,st,0.4)
            if q>0: card(40+i*340,CY0+int(40*(1-eob(q))),cw,ch,em,lab,val,q,col,sk)
    if t<2.9:
        n=min(5,2+int(prog(t,0.6,1.6)*3.99))
        show([(0.4,'🌍','Trái Đất','Địa cầu',INK,0),(0.9,'🧠','Tần số','%dD'%n,OR,0),(1.7,'🚀','Tiến hoá','5 chiều',OR,0)])
    elif t<8.1:
        yr=int(2026+3000*eo(prog(t,2.9,1.8)))
        show([(3.0,'⏳','Mốc thời gian',str(yr),OR,0),(5.4,'😊','Cuộc sống','Hạnh phúc',INK,0),(6.4,'💰','Kinh tế','Giàu có',INK,0)])
    elif t<14.5:
        show([(8.4,'🩺','Ngành','Y khoa',INK,0),(10.0,'👽','Đến từ','Vũ trụ',INK,0),(12.6,'🌍','Sẽ xuống','Trái Đất',OR,0)])
    elif t<31.8:
        def cnt(st):
            k=prog(t,26.8,2.2);return ('0 ca' if k>=1 else ('Bệnh lớn' if k==0 else '%d%%'%int(100*(1-k))))
        cols=lambda: (20,160,90) if t>28.9 else (200,40,40)
        show([(19.9,'🦠','Ung thư',cnt(0),cols(),prog(t,26.8,0.5)),(21.0,'🍬','Tiểu đường',cnt(0),cols(),prog(t,27.2,0.5)),(23.4,'🩸','Cao máu',cnt(0),cols(),prog(t,27.6,0.5))])
        if t<19.9:
            q=prog(t,14.6,0.4);d.text((540,CY0+105),'Bệnh "lớn" hôm nay = bệnh "nhỏ" ngày mai',font=F('BeVietnamPro-Bold.ttf',38),fill=INK+(int(255*q),),anchor='mm')
    elif t<40.7:
        show([(32.2,'❤️','Tuổi thọ','Rất cao',(20,160,90),0),(34.6,'🥳','Tinh thần','Sung sướng',(20,160,90),0),(35.8,'😫','Lam lũ, cực khổ','Không còn',(200,40,40),prog(t,38.0,0.5))])
    else:
        show([(40.8,'💵','Làm nhiều tiền','Không cần',(200,40,40),prog(t,43.2,0.5)),(45.2,'🎯','Tiền bạc','≠ nhu cầu',OR,0)])
    # subtitle
    c=cap_at(t)
    if c:
        txt,ws,k,dt=c;f=F('BeVietnamPro-Bold.ttf',35);lines=wrap(d,txt,f,1000);y0=1262-(len(lines)-1)*46
        idx=0
        for li,line in enumerate(lines):
            lw=d.textlength(' '.join(line),font=f);x=540-lw/2;y=y0+li*46
            for w in line:
                ww=d.textlength(w,font=f)
                if idx==k: d.rounded_rectangle((x-6,y-26,x+ww+6,y+24),radius=8,fill=(255,214,60))
                d.text((x,y),w,font=f,fill=INK,anchor='lm');x+=d.textlength(w+' ',font=f);idx+=1
    # ticker
    d.rectangle((0,1318,W,1384),fill=NAVY);d.rectangle((0,1318,190,1384),fill=OR)
    off=int(t*140)%TIM.width
    for k in (0,1): base.alpha_composite(TIM,(200-off+k*TIM.width,1321)) if 200-off+k*TIM.width<W else None
    d.rectangle((0,1318,190,1384),fill=OR);d.text((95,1351),'DỰ BÁO',font=F('BeVietnamPro-Black.ttf',30),fill=(255,255,255),anchor='mm')
    return base
VF=f'crop=1210:750:405:330,scale={VW}:{VH}'
if __name__=='__main__':
    if len(sys.argv)>2:
        for ts in sys.argv[2:]:
            t=float(ts);g=video_reader(f'trim=start={t},setpts=PTS-STARTPTS,'+VF,VW,VH)
            frame(t,next(g)).convert('RGB').save(f'{sys.argv[1]}_{ts}.jpg',quality=85)
    else: render(sys.argv[1],VF,VW,VH,frame)
