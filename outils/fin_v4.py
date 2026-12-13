import numpy as np, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S="/tmp/claude-0/-home-claude/83fbf10f-2523-5e8f-be19-4648379f0eca/scratchpad/f/"
W,H=1080,1920; ID="/usr/share/fonts/opentype/inter/"
BLACK=ID+"InterDisplay-Black.otf"; MED=ID+"Inter-Medium.otf"; SEMI=ID+"InterDisplay-SemiBold.otf"
AMBRE=(245,165,36); PAPIER=(242,244,245)
F=lambda f,s: ImageFont.truetype(f,s)
yy,xx=np.mgrid[0:H,0:W]
def lamp(cx,cy,p):
    r=np.sqrt(((xx-cx*W)/W)**2+((yy-cy*H)/H)**2)
    return np.array([13,10,8],float)+(np.clip(1-r*1.55,0,1)**1.6*p)[...,None]*np.array([150,80,14],float)
VIG=np.clip(1-(np.sqrt(((xx-W/2)/W)**2+((yy-H/2)/H)**2)-0.25)*1.3,0.35,1)[...,None]
def bg(cx=0.5,cy=0.34,p=1.25):
    return Image.fromarray(np.clip(lamp(cx,cy,p)*VIG,0,255).astype(np.uint8)).convert("RGBA")
def ctext(d,y,s,font,fill):
    bb=d.textbbox((0,0),s,font=font); d.text(((W-(bb[2]-bb[0]))//2-bb[0],y-bb[1]),s,font=font,fill=fill); return bb[3]-bb[1]
def fit(s,font,maxw,start):
    sz=start
    while F(font,sz).getlength(s)>maxw: sz-=2
    return F(font,sz)
def label(d):
    d.text((64,158),"Garage fictif · données de démonstration",font=F(MED,27),fill=(190,184,176))
def shadow_round(im,box,rad,fill):
    sh=Image.new("RGBA",im.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle(box,rad,fill=(255,170,60,90))
    sh=sh.filter(ImageFilter.GaussianBlur(28)); im.alpha_composite(sh)
    ImageDraw.Draw(im).rounded_rectangle(box,rad,fill=fill)

def end_card(out):
    im=bg(); src=Image.open(S+"pp-end-full.png").convert("RGB")
    box=(95,430,985,820); shadow_round(im,box,64,(230,235,238,255))
    inner=src.crop((130,478,960,760)).convert("RGBA")   # icône + mot SIDOKIS (wordmark y 570-669)
    m=Image.new("L",inner.size,0); ImageDraw.Draw(m).rounded_rectangle([0,0,inner.width,inner.height],40,fill=255)
    m=m.filter(ImageFilter.GaussianBlur(6)); inner.putalpha(m)
    im.alpha_composite(inner,(130,455))   # wordmark -> y 547-646, x 380-917
    d=ImageDraw.Draw(im)
    tag="L’excellence technologique."
    f=fit(tag,SEMI,917-380,60); tw=f.getlength(tag)
    bb=d.textbbox((0,0),tag,font=f); d.text((917-tw, 690-bb[1]),tag,font=f,fill=(15,58,140))
    label(d)
    f1=fit("Essai gratuit 30 jours",BLACK,930,110); ctext(d,930,"Essai gratuit 30 jours",f1,PAPIER)
    f2=fit("sur sidokis.fr",BLACK,700,110); ctext(d,1060,"sur sidokis.fr",f2,AMBRE)

    ctext(d,1240,"Ouverture le 11 janvier · sans engagement",F(MED,40),PAPIER)
    im.convert("RGB").save(out)

def hook_qmd(out):
    im=bg(0.5,0.30,1.15); src=Image.open(S+"qmd-7.png").convert("RGB")
    a=np.array(src).astype(int); m=a.min(axis=2)>235
    rows=np.where(m.sum(axis=1)>800)[0]; top,bot=rows.min(),rows.max()
    card=src.crop((60,top,1020,bot+1)).convert("RGBA")
    mk=Image.new("L",card.size,0); ImageDraw.Draw(mk).rounded_rectangle([0,0,card.width,card.height],34,fill=255); card.putalpha(mk)
    y0=640; shadow_round(im,(60,y0,60+card.width,y0+card.height),34,(255,255,255,255)); im.alpha_composite(card,(60,y0))
    d=ImageDraw.Draw(im); label(d)
    ctext(d,250,"QUI ME DOIT",fit("QUI ME DOIT",BLACK,980,150),PAPIER)
    ctext(d,420,"DE L’ARGENT ?",fit("DE L’ARGENT ?",BLACK,980,150),AMBRE)
    ctext(d,y0+card.height+50,"Sidokis répond avec les chiffres du garage.",F(MED,40),PAPIER)
    im.convert("RGB").save(out); print("card",top,bot,card.size)

end_card(S+"end-card.png"); hook_qmd(S+"hook-qmd.png")
