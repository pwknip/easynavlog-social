#!/usr/bin/env python3
"""Make a 1080x1920 Reel (H.264 + AAC) from a scene list. Stdlib + Pillow + numpy + ffmpeg.
Usage: python3 reel_maker.py scenes.json out.mp4
scenes.json: {"scenes":[{"kind":"text","text":"...","sub":"...","dur":2.5},
                        {"kind":"shot","image":"reel_assets/x.png","caption":"...","dur":5,"crop":[l,t,r,b]},
                        {"kind":"end","text":"...","sub":"...","dur":3.5}], "bpm":92, "seed":1}
Music is synthesised here, so there is no licence to worry about."""
import sys, json, wave, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=1080,1920,30
FD="/usr/share/fonts/opentype/inter/"
SKY=(120,190,255); AMB=(255,196,92); WHITE=(255,255,255); SOFT=(200,212,230)
def font(n,s): return ImageFont.truetype(FD+n,s)
def wrap(d,text,f,maxw):
    out=[]
    for para in text.split("\n"):
        line=""
        for w in para.split():
            t=(line+" "+w).strip()
            if d.textlength(t,font=f)<=maxw: line=t
            else: out.append(line); line=w
        out.append(line)
    return out
def bg():
    im=Image.new("RGB",(W,H)); d=ImageDraw.Draw(im)
    for y in range(H): d.line([(0,y),(W,y)],fill=(11+int(y/H*14),22+int(y/H*18),40+int(y/H*30)))
    d.text((70,150),"EASYNAVLOG",font=font("Inter-Bold.otf",40),fill=SKY)
    return im
def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def centered(d,lines,f,y,fill,lh):
    for l in lines:
        d.text((W//2,y),l,font=f,fill=fill,anchor="ma"); y+=lh
    return y
def load(path,crop):
    im=Image.open(path).convert("RGB")
    if crop: im=im.crop(tuple(crop))
    return im
def music(total,bpm,seed):
    sr=44100; n=int(total*sr); t=np.arange(n)/sr
    rng=np.random.default_rng(seed)
    beat=60/bpm; bar=beat*4
    chords=[[110.0,130.81,164.81,196.0,246.94],[87.31,130.81,174.61,220.0,261.63],
            [130.81,164.81,196.0,246.94,293.66],[98.0,146.83,196.0,246.94,293.66]]
    pad=np.zeros(n)
    for i in range(int(total/bar)+1):
        s=int(i*bar*sr); e=min(n,int((i+1)*bar*sr+0.6*sr))
        if s>=n: break
        tt=t[s:e]-i*bar
        env=np.minimum(1,tt/0.5)*np.exp(-np.maximum(0,tt-bar)/0.25)
        for f in chords[i%4]:
            for det in (-0.4,0.4):
                pad[s:e]+=np.sin(2*np.pi*(f+det)*tt)*env*0.05
            pad[s:e]+=np.sin(2*np.pi*f*2*tt)*env*0.012
    kick=np.zeros(n); hat=np.zeros(n)
    for b in range(int(total/beat)):
        s=int(b*beat*sr); L=int(0.22*sr)
        if s+L>n: break
        tt=np.arange(L)/sr
        kick[s:s+L]+=np.sin(2*np.pi*(55+90*np.exp(-tt*30))*tt)*np.exp(-tt*14)*0.5 if b%2==0 else 0
        h=int((b*beat+beat/2)*sr); H2=int(0.05*sr)
        if h+H2<=n:
            hat[h:h+H2]+=rng.standard_normal(H2)*np.exp(-np.arange(H2)/sr*90)*0.04
    x=pad+kick*0.55+hat
    fade=np.minimum(1,t/0.6)*np.minimum(1,(total-t)/1.8)
    x=x*fade; x=x/np.max(np.abs(x))*0.7
    st=np.stack([x,np.roll(x,40)],axis=1)
    return (st*32767).astype(np.int16)
def main(spec_path,out):
    spec=json.load(open(spec_path)); scenes=spec["scenes"]
    total=sum(s["dur"] for s in scenes)
    pcm=music(total,spec.get("bpm",92),spec.get("seed",1))
    wav=out+".wav"
    with wave.open(wav,"wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(44100); w.writeframes(pcm.tobytes())
    base=bg()
    ff=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
        "-i",wav,"-c:v","libx264","-pix_fmt","yuv420p","-crf","20","-preset","veryfast","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",out],stdin=subprocess.PIPE)
    big=font("Inter-Bold.otf",96); mid=font("Inter-Regular.otf",44); cap=font("Inter-Bold.otf",62); small=font("Inter-Regular.otf",30)
    for sc in scenes:
        nfr=int(sc["dur"]*FPS)
        panel=None
        if sc["kind"]=="shot":
            im=load(sc["image"],sc.get("crop"))
            r=min(960/im.width,1060/im.height); im=im.resize((int(im.width*r*1.12),int(im.height*r*1.12)),Image.LANCZOS)
            panel=im; pw,ph=int(im.width/1.12),int(im.height/1.12)
        for i in range(nfr):
            p=i/max(1,nfr-1); tsec=i/FPS
            fin=ease(tsec/0.35); fout=ease((sc["dur"]-tsec)/0.3); a=min(fin,fout)
            fr=base.copy(); d=ImageDraw.Draw(fr)
            if sc["kind"]=="shot":
                z=1.0+0.07*p
                w2,h2=int(pw*z),int(ph*z)
                scaled=panel.resize((w2,h2),Image.BILINEAR)
                x=(W-w2)//2; y=330+(1060-h2)//2 if h2<1060 else 330
                d.rounded_rectangle((x-12,y-12,x+w2+12,y+h2+12),26,fill=WHITE)
                fr.paste(scaled,(x,y))
                lines=wrap(d,sc["caption"],cap,W-160)
                py=1500-int((1-ease(tsec/0.45))*40)
                bh=len(lines)*76+40
                d.rounded_rectangle((60,py-20,W-60,py-20+bh),30,fill=(11,37,69))
                centered(d,lines,cap,py,WHITE,76)
            elif sc["kind"]=="text":
                y=560
                y=centered(d,wrap(d,sc["text"],big,W-140),big,y,WHITE,110)
                if sc.get("sub"): centered(d,wrap(d,sc["sub"],mid,W-180),mid,y+40,SOFT,60)
            else:
                y=640
                y=centered(d,wrap(d,sc["text"],big,W-140),big,y,WHITE,110)
                if sc.get("sub"): y=centered(d,wrap(d,sc["sub"],mid,W-180),mid,y+30,AMB,60)
                d.line([(W//2-130,y+50),(W//2+130,y+50)],fill=AMB,width=5)
                d.text((W//2,y+80),"easynavlog.com",font=font("Inter-Bold.otf",64),fill=WHITE,anchor="ma")
                for k,l in enumerate(wrap(d,sc.get("fine",""),small,W-160)): d.text((W//2,1560+k*40),l,font=small,fill=SOFT,anchor="ma")
            if a<1: fr=Image.blend(base,fr,a)
            ff.stdin.write(fr.tobytes())
    ff.stdin.close(); ff.wait()
    import os; os.remove(wav)
if __name__=="__main__": main(sys.argv[1],sys.argv[2])
