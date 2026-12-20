import subprocess, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD='/tmp/claude-0/s/111633287939/scratchpad/fonts/'
SRC='/home/user/ghost-editor/output/tls/src.mov'
W,H,FPS=1080,1440,30
DUR=47.6
_fc={}
def F(name,size):
    k=(name,size)
    if k not in _fc:
        if name=='exo':
            f=ImageFont.truetype(FD+'Exo2.ttf',size)
            try: f.set_variation_by_name('ExtraBold')
            except Exception: pass
        else: f=ImageFont.truetype(FD+name,size)
        _fc[k]=f
    return _fc[k]
_ec={}
def emoji(ch,size):
    k=(ch,size)
    if k not in _ec:
        f=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',109)
        im=Image.new('RGBA',(160,160),(0,0,0,0))
        ImageDraw.Draw(im).text((80,80),ch,font=f,embedded_color=True,anchor='mm')
        im=im.crop(im.getbbox()); r=size/max(im.size)
        _ec[k]=im.resize((max(1,int(im.width*r)),max(1,int(im.height*r))),Image.LANCZOS)
    return _ec[k]
CAPS=[(0.0,1.7,"Sư Phụ nhất định đưa quả địa cầu này"),(1.7,2.9,"lên 5 chiều"),
(2.9,4.8,"Và 3.000 năm sau"),(5.4,7.6,"sống cuộc đời hạnh phúc, giàu có"),
(8.1,9.6,"Y khoa của"),(10.0,11.6,"người ngoài hành tinh"),(12.6,13.9,"sẽ xuống đây"),
(14.5,17.3,"sẽ trị hết tất cả những bệnh nhỏ nhặt"),(17.3,19.9,"mà hiện giờ chúng ta coi là bệnh lớn"),
(19.9,21.0,"như cancer nè,"),(21.0,22.4,"tiểu đường nè,"),(23.4,24.9,"rồi cao máu..."),(24.9,26.2,"chết vì mấy cái đó nhiều quá"),
(26.8,29.6,"nhưng sau này mấy cái đó không còn là vấn đề gì hết"),
(31.8,34.6,"Thì con nghĩ nhân loại sống tuổi thọ rất là cao"),(34.6,35.6,"và rất là sung sướng"),
(35.6,37.9,"không sống lam lũ cực khổ"),(37.9,40.7,"như thời đại của chúng ta hiện nay"),
(40.7,42.4,"Và đồng thời không cần"),(42.9,45.1,"phải làm nhiều tiền nữa"),(45.1,47.5,"vì lúc đó tiền không còn là nhu cầu nữa")]
def cap_at(t):
    for s,e,txt in CAPS:
        if s<=t<e+0.25:
            ws=txt.split(); n=len(ws); k=min(n-1,int((t-s)/(e-s)*n)) if t<e else n-1
            return txt,ws,k,t-s
    return None
def clamp(x,a=0,b=1): return max(a,min(b,x))
def prog(t,s,d): return clamp((t-s)/d)
def eo(x): return 1-(1-x)**3
def eob(x):
    c1=1.70158;c3=c1+1; return 1+c3*(x-1)**3+c1*(x-1)**2
def wrap(draw,txt,font,maxw):
    ws=txt.split(); lines=[[]]
    for w in ws:
        test=' '.join(lines[-1]+[w])
        if lines[-1] and draw.textlength(test,font=font)>maxw: lines.append([w])
        else: lines[-1].append(w)
    return lines
def paste_alpha(base,im,xy,alpha=1.0,center=True):
    if alpha<=0: return
    if alpha<1:
        im=im.copy(); a=im.split()[3].point(lambda v:int(v*alpha)); im.putalpha(a)
    x,y=xy
    if center: x-=im.width//2; y-=im.height//2
    base.alpha_composite(im,(int(x),int(y)))
def video_reader(vf,w,h):
    p=subprocess.Popen(['ffmpeg','-v','error','-i',SRC,'-t',str(DUR),'-vf',vf+f',fps={FPS}','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    n=w*h*3
    while True:
        b=p.stdout.read(n)
        if len(b)<n: break
        yield Image.frombuffer('RGB',(w,h),b,'raw','RGB',0,1)
def render(out,vf,vw,vh,draw_frame):
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
      '-ss','0','-t',str(DUR),'-i',SRC,'-map','0:v','-map','1:a','-af','loudnorm=I=-14:TP=-1.5,afade=t=out:st=%.2f:d=0.5'%(DUR-0.5),
      '-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
    for i,fr in enumerate(video_reader(vf,vw,vh)):
        im=draw_frame(i/FPS,fr)
        enc.stdin.write(im.convert('RGB').tobytes())
    enc.stdin.close(); enc.wait()
