"""Resserre l'ouverture : coupe de N images au début, zoom lent facultatif sur le premier plan (plans Y, U, V traités directement)."""
import subprocess,sys,json,numpy as np,cv2
cv2.setNumThreads(1)
S="/home/claude/medias-debut/videos/"
# nom: (images coupées, zoom max, image source de fin de montée, images de retour (0 = coupe franche), centre)
P={"2026-12-27-combien-reste-dans-le-fut":(15,.05,75,0,(540,900)),
"2026-12-28-factures-pour-le-comptable":(0,.05,75,0,(540,900)),
"2026-12-29-deux-voitures-un-pont":(12,0,0,0,None),
"2027-01-01-chut-ca-dort":(42,.05,88,18,(540,1000)),
"2027-01-02-jamais-dit-oui":(12,0,0,0,None)}
W,H=1080,1920; sm=lambda x:(lambda x:x*x*(3-2*x))(max(0,min(1,x)))
for n in sys.argv[1:]:
    cut,z,fin,ret,ctr=P[n]; src=S+n+".mp4"; out=S+n+"-serre.mp4"
    st=json.loads(subprocess.check_output(["ffprobe","-v","error","-select_streams","v","-show_entries","stream=color_range,color_space,color_transfer,color_primaries,nb_frames","-of","json",src]))["streams"][0]
    tot=int(st["nb_frames"]); d=(tot-cut)/30; tags=[]
    for k,o in (("color_range","-color_range"),("color_space","-colorspace"),("color_transfer","-color_trc"),("color_primaries","-color_primaries")):
        if st.get(k,"unknown")!="unknown": tags+=[o,st[k]]
    dec=subprocess.Popen(["ffmpeg","-v","error","-i",src,"-map","0:v","-pix_fmt","yuv420p","-f","rawvideo","-"],stdout=subprocess.PIPE)
    enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","yuv420p","-s","1080x1920","-r","30","-i","-","-ss",f"{cut/30:.5f}","-i",src,"-map","0:v","-map","1:a",
      "-af",("afade=t=in:d=0.03,alimiter=limit=0.7:level=false" if cut else "anull"),"-c:v","libx264","-preset","medium","-crf","17","-pix_fmt","yuv420p",*tags,"-c:a","aac","-b:a","192k","-ar","44100","-t",f"{d:.5f}","-movflags","+faststart",out],stdin=subprocess.PIPE)
    sz=W*H*3//2; i=0
    while True:
        b=dec.stdout.read(sz)
        if len(b)<sz: break
        if i>=cut:
            s=1.
            if z and i<fin: s=1+z*(i-cut)/(fin-1-cut)
            elif z and ret and i<fin+ret: s=1+z*(1-sm((i-fin+1)/ret))
            if s>1.00001:
                a=np.frombuffer(b,np.uint8); r=[]; o=0
                for w,h,q in ((W,H,1),(W//2,H//2,2),(W//2,H//2,2)):
                    pl=a[o:o+w*h].reshape(h,w); o+=w*h; cx,cy=ctr[0]/q,ctr[1]/q
                    r.append(cv2.warpAffine(pl,np.float64([[s,0,cx*(1-s)],[0,s,cy*(1-s)]]),(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).tobytes())
                b=b"".join(r)
            enc.stdin.write(b)
        i+=1
    enc.stdin.close(); assert enc.wait()==0 and dec.wait()==0 and i==tot,(i,tot)
    print("ok",n,tot,"->",tot-cut,d,tags,flush=True)
