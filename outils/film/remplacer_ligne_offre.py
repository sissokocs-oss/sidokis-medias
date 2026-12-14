import math, numpy as np, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W,H,FPS=1080,1920,30; BPM=72; BAR=4*60/BPM; FINAL0=12*BAR; END=49.0
ID="/usr/share/fonts/opentype/inter/"; BOLD=ID+"InterDisplay-Bold.otf"
AMBRE=(245,165,36); OR_=(255,205,120)
def ease(x): x=max(0.,min(1.,x)); return x*x*(3-2*x)
yy,xx=np.mgrid[0:H,0:W]
def lamp(cx,cy,p):
    r=np.sqrt(((xx-cx*W)/W)**2+((yy-cy*H)/H)**2)
    return np.array([10,8,7],float)+(np.clip(1-r*1.4,0,1)**1.8*p)[...,None]*np.array([150,82,18],float)
VIG=np.clip(1-(np.sqrt(((xx-W/2)/W)**2+((yy-H/2)/H)**2)-.28)*1.25,.3,1)[...,None]
BG_A=lamp(.5,.44,1.0)*VIG; BG_B=lamp(.5,.40,1.45)*VIG
rng=np.random.default_rng(14)
def sprite(r):
    s=Image.new("L",(r*4,r*4),0); ImageDraw.Draw(s).ellipse([r,r,3*r,3*r],fill=255)
    s=s.filter(ImageFilter.GaussianBlur(r*.7)); im=Image.new("RGBA",s.size,OR_+(0,)); im.putalpha(s); return im
SPR=[sprite(r) for r in (3,5,8)]
PART=[(rng.uniform(0,W),rng.uniform(0,H),rng.uniform(-6,6),rng.uniform(-28,-10),rng.integers(0,3),rng.uniform(.25,.8),rng.uniform(0,6.28)) for _ in range(70)]
def particles(im,t,k=1.):
    for (x0,y0,vx,vy,s,a,ph) in PART:
        x=(x0+vx*t+20*math.sin(t*.5+ph))%W; y=(y0+vy*t)%H
        sp=SPR[s]; al=a*k*(.6+.4*math.sin(t*1.3+ph))
        if al<=.02: continue
        tmp=sp.copy(); tmp.putalpha(sp.split()[3].point(lambda v,al=al:int(v*al)))
        im.alpha_composite(tmp,(int(x-sp.width/2),int(y-sp.height/2)))
font=ImageFont.truetype(BOLD,56)
TXT=sys.argv[1]
def text_c(im,y,s,alpha,spacing=2):
    if alpha<=0: return
    layer=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(layer)
    widths=[d.textlength(ch,font=font) for ch in s]; total=sum(widths)+spacing*(len(s)-1); x=(W-total)/2
    for ch,w in zip(s,widths): d.text((x,y),ch,font=font,fill=AMBRE+(int(255*alpha),)); x+=w+spacing
    sh=Image.new("RGBA",(W,H),(0,0,0,0)); sh.putalpha(layer.split()[3].point(lambda v:v*.6))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); im.alpha_composite(layer)
Y0,Y1=932,1044
src=sys.argv[2]; dst=sys.argv[3]
dec=subprocess.Popen(["ffmpeg","-v","error","-i",src,"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-preset","veryfast","-crf","16","-pix_fmt","yuv420p",dst],stdin=subprocess.PIPE)
mask=np.ones((Y1-Y0,1,1),float); f=8
mask[:f,0,0]=np.linspace(0,1,f); mask[-f:,0,0]=np.linspace(1,0,f)
i=0
while True:
    buf=dec.stdout.read(W*H*3)
    if len(buf)<W*H*3: break
    t=i/FPS; fr=np.frombuffer(buf,np.uint8).reshape(H,W,3).copy()
    if t>=41.0:
        bg=BG_A*(1-ease((t-FINAL0)/2))+BG_B*ease((t-FINAL0)/2)
        pulse=1+.05*math.sin(t*2*math.pi/(60/BPM))
        grain=rng.normal(0,4,(H//2,W//2,1)).repeat(2,0).repeat(2,1)
        band=np.clip(bg[Y0-40:Y1+40]*pulse+grain[Y0-40:Y1+40],0,255).astype(np.uint8)
        im=Image.new("RGBA",(W,H),(0,0,0,255)); im.paste(Image.fromarray(np.clip(bg*pulse,0,255).astype(np.uint8)).convert("RGBA"))
        particles(im,t,1.0)
        tf=t-FINAL0
        text_c(im,960,TXT,ease((tf-1.6)/.6))
        fade=ease((t-(END-1.2))/1.2)
        arr=np.asarray(im.convert("RGB")).astype(float)*(1-fade)
        patch=arr[Y0:Y1]
        fr[Y0:Y1]=(patch*mask+fr[Y0:Y1].astype(float)*(1-mask)).astype(np.uint8)
    enc.stdin.write(fr.tobytes()); i+=1
enc.stdin.close(); enc.wait(); print("frames",i)
