import cv2, numpy as np, subprocess
W,H=1080,1920
# edits: frame range, band (y0,y1), keep pieces [(x0,x1)], gap, target centre x, dy
EDITS=[
 dict(f=(300,420), y=(412,468), keep=[(121,224),(281,381),(518,961)], gap=10, cx=540, clear=(100,980)),
 dict(f=(195,300), y=(1303,1376), keep=[(590,800)], gap=0, cx=786, clear=(575,1000), ykeep=(1303,1340)),
 dict(f=(525,660), y=(1265,1306), keep=[(447,921)], gap=0, cx=540, clear=(150,930)),
]
def process(frame,e):
    y0,y1=e['y']; x0,x1=e['clear']
    band=frame[y0:y1].copy()
    L=cv2.cvtColor(band,cv2.COLOR_BGR2GRAY).astype(np.float32)
    bgL=cv2.medianBlur(L.astype(np.uint8),31).astype(np.float32)
    mask=((L-bgL)>18).astype(np.uint8)
    mask[:, :x0]=0; mask[:, x1:]=0
    mask=cv2.dilate(mask,np.ones((5,5),np.uint8))
    bg=cv2.inpaint(band,mask*255,5,cv2.INPAINT_TELEA)
    out=bg.astype(np.float32)
    delta=band.astype(np.float32)-bg.astype(np.float32)
    ky0,ky1=e.get('ykeep',(0,None)) if 'ykeep' in e else (y0,y1)
    total=sum(b-a for a,b in e['keep'])+e['gap']*(len(e['keep'])-1)
    x=int(round(e['cx']-total/2))
    for a,b in e['keep']:
        ra=slice(ky0-y0,(ky1-y0)); 
        piece=delta[ra, a:b]*mask[ra,a:b,None]
        out[ra, x:x+(b-a)]+=piece
        x+= (b-a)+e['gap']
    frame[y0:y1]=np.clip(out,0,255).astype(np.uint8)
dec=subprocess.Popen(["ffmpeg","-v","error","-i","g.mp4","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-preset","veryfast","-crf","16","-pix_fmt","yuv420p","v.mp4"],stdin=subprocess.PIPE)
i=0
while True:
    buf=dec.stdout.read(W*H*3)
    if len(buf)<W*H*3: break
    f=np.frombuffer(buf,np.uint8).reshape(H,W,3).copy()
    for e in EDITS:
        if e['f'][0]<=i<e['f'][1]: process(f,e)
    enc.stdin.write(f.tobytes()); i+=1
enc.stdin.close(); enc.wait(); print("frames",i)
