#!/usr/bin/env python3
"""Make a 1080x1920 Reel (H.264 + AAC) from a scene list. Stdlib + Pillow + numpy + ffmpeg.
Usage: python3 reel_maker.py scenes.json out.mp4
scenes.json: {"scenes":[{"kind":"text","text":"...","sub":"...","dur":2.5},
                        {"kind":"shot","image":"reel_assets/x.png","caption":"...","dur":5,"crop":[l,t,r,b]},
                        {"kind":"end","text":"...","sub":"...","dur":3.5}], "bpm":92, "seed":1}
Music is synthesised here, so there is no licence to worry about."""
import sys, json, wave, subprocess, math, os, hashlib, urllib.request, urllib.error
import numpy as np
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=1080,1920,30
FD=os.path.join(os.path.dirname(os.path.abspath(__file__)),"fonts")+"/"
if not os.path.exists(FD+"Inter-Bold.otf"): FD="/usr/share/fonts/opentype/inter/"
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

SR=44100
def _decode(path):
    raw=subprocess.run(["ffmpeg","-v","error","-i",path,"-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True,check=True).stdout
    return np.frombuffer(raw,dtype=np.float32).copy()
def _trim(x):
    idx=np.where(np.abs(x)>0.012)[0]
    if len(idx)==0: return x
    return x[max(0,idx[0]-int(.04*SR)):idx[-1]+int(.12*SR)]
def tts(text,voice,prev=None,nxt=None):
    """ElevenLabs text to speech, cached in voice_cache/ so a line is only ever paid for once."""
    os.makedirs("voice_cache",exist_ok=True)
    h=hashlib.sha1(f"{voice['id']}|{voice.get('model','eleven_multilingual_v2')}|{voice.get('stability',.4)}|{voice.get('style',.35)}|{voice.get('speed',1.05)}|{prev}|{nxt}|{text}".encode()).hexdigest()[:16]
    p=f"voice_cache/{h}.mp3"
    if not os.path.exists(p):
        if os.environ.get("FAKE_VOICE"):   # offline test: syllable-like placeholder, no network
            n=int(max(.8,len(text.split())*.36)*SR); t=np.arange(n)/SR
            rng=np.random.default_rng(len(text)); env=np.abs(np.sin(2*np.pi*3.2*t))**.7
            x=(np.sin(2*np.pi*140*t)+.5*np.sin(2*np.pi*280*t)+.25*np.sin(2*np.pi*560*t))*env*.3
            return x.astype(np.float32)
        key=os.environ["ELEVENLABS_API_KEY"]
        v4=voice.get("model","").startswith(("eleven_v3","eleven_v4"))
        vset={"stability":voice.get("stability",.5),"similarity_boost":voice.get("similarity",.75)} if v4 else None
        if v4: prev=nxt=None   # v3/v4 take direction from audio tags, no style/speed/context params
        body=json.dumps({"text":text,"model_id":voice.get("model","eleven_multilingual_v2"),
            "voice_settings":vset if v4 else{"stability":voice.get("stability",.4),"similarity_boost":voice.get("similarity",.75),"style":voice.get("style",.35),"speed":voice.get("speed",1.05),"use_speaker_boost":True},**({"previous_text":prev} if prev else {}),**({"next_text":nxt} if nxt else {})}).encode()
        rq=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voice['id']}?output_format=mp3_44100_128",data=body,
            headers={"xi-api-key":key,"Content-Type":"application/json","Accept":"audio/mpeg"})
        try: data=urllib.request.urlopen(rq,timeout=90).read()
        except urllib.error.HTTPError as e: raise SystemExit(f"ElevenLabs {e.code}: {e.read()[:300]!r}")
        open(p,"wb").write(data)
    return _trim(_decode(p))
def voice_track(scenes,voice):
    """Fills scene durations from the spoken lines. Returns (voice array, total seconds)."""
    t=0.0; parts=[]
    for i,sc in enumerate(scenes):
        clip=None
        if sc.get("say"):
            pv=next((x["say"] for x in reversed(scenes[:i]) if x.get("say")),None); nx=next((x["say"] for x in scenes[i+1:] if x.get("say")),None)
            clip=tts(sc["say"],voice,pv,nx); clip=clip/(np.sqrt((clip**2).mean())+1e-9)*0.11
            sc["dur"]=max(sc["dur"],.4+len(clip)/SR+(1.4 if sc["kind"]=="end" else .6))
        parts.append((t+.4,clip)); t+=sc["dur"]
    v=np.zeros(int((t+2)*SR),dtype=np.float32)
    for st,c in parts:
        if c is not None: v[int(st*SR):int(st*SR)+len(c)]+=c
    return v,t
def mix(total,voice_arr,spec):
    import house2
    duck=None
    if voice_arr is not None:
        env=np.abs(voice_arr)>0.02
        k=np.ones(int(.25*SR))/int(.25*SR)
        d=np.convolve(env.astype(np.float32),k,mode="same"); d=np.clip(d*6,0,1)
        d=np.maximum(d,np.roll(d,int(.12*SR)))   # release tail
        duck=d
    m=house2.render(spec.get("style","bright"),spec.get("seed",3),total,duck)[:,0]
    out=m*.42
    if voice_arr is not None:
        n=min(len(out),len(voice_arr)); out[:n]+=voice_arr[:n]*1.0
    out=np.tanh(out*1.1)*.92
    st=np.stack([out,out],axis=1)
    return (st*32767).astype(np.int16)

# ---------- lesson scenes (quiz / faa / answer) ----------
DARK=(11,37,69); INK=(18,28,44); GREY=(96,110,130); PANEL=(24,44,78)
def _pill(d,text,y,fill=AMB):
    f=font("Inter-Bold.otf",34); w=int(d.textlength(text,font=f))+60
    d.rounded_rectangle((W//2-w//2,y,W//2+w//2,y+64),32,fill=fill)
    d.text((W//2,y+14),text,font=f,fill=DARK,anchor="ma")
def _arrow(d,x,y,col,size=26):
    d.polygon([(x+size,y),(x-size*0.7,y-size*0.7),(x-size*0.3,y),(x-size*0.7,y+size*0.7)],fill=col)
def art_timeline(d,sc,p):
    a=sc["a"]; L,R,y=230,850,1240
    d.line([(L,y),(R,y)],fill=SOFT,width=8)
    for x,lab,sub in ((L,a[0],a[1]),(R,a[2],a[3])):
        d.ellipse((x-22,y-22,x+22,y+22),fill=AMB)
        d.text((x,y+50),lab,font=font("Inter-Bold.otf",40),fill=WHITE,anchor="ma")
        d.text((x,y+100),sub,font=font("Inter-Regular.otf",34),fill=SOFT,anchor="ma")
    d.text((W//2,y-250),a[4],font=font("Inter-Bold.otf",64),fill=SKY,anchor="ma")
    d.text((W//2,y-330),a[5],font=font("Inter-Regular.otf",44),fill=WHITE,anchor="ma")
    px=L+(R-L)*ease(p); _arrow(d,int(px),y-70,WHITE,34)
def art_compass(d,sc,p):
    import math
    cx,cy,r=540,1170,260
    d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=SOFT,width=6)
    f=font("Inter-Bold.otf",44)
    for ang,lab in ((0,"N"),(90,"E"),(180,"S"),(270,"W")):
        x=cx+(r+50)*math.sin(math.radians(ang)); y=cy-(r+50)*math.cos(math.radians(ang))
        d.text((x,y),lab,font=f,fill=SOFT,anchor="mm")
    for ang in range(0,360,30):
        x1=cx+(r-30)*math.sin(math.radians(ang)); y1=cy-(r-30)*math.cos(math.radians(ang))
        x2=cx+r*math.sin(math.radians(ang)); y2=cy-r*math.cos(math.radians(ang)); d.line([(x1,y1),(x2,y2)],fill=SOFT,width=4)
    # true north line
    d.line([(cx,cy),(cx,cy-r+10)],fill=WHITE,width=8); d.text((cx+20,cy-r-30),"TRUE N",font=font("Inter-Bold.otf",32),fill=WHITE,anchor="la")
    # magnetic north rotated by variation (west = left)
    v=sc["a"][0]; ang=-v*ease(p*1.6)
    x=cx+(r-10)*math.sin(math.radians(ang)); y=cy-(r-10)*math.cos(math.radians(ang))
    d.line([(cx,cy),(x,y)],fill=AMB,width=8); d.text((x-30,y-50),"MAG N",font=font("Inter-Bold.otf",32),fill=AMB,anchor="ra")
    # course arrow to the right
    d.line([(cx,cy),(cx+r-20,cy)],fill=SKY,width=10); _arrow(d,cx+r-10,cy,SKY,34)
    d.text((cx+40,cy+30),sc["a"][1],font=font("Inter-Bold.otf",40),fill=SKY,anchor="la")
def art_code(d,sc,p):
    a=sc["a"]  # [alt, dir, spd, temp, label]
    d.text((W//2,1000),a[0],font=font("Inter-Bold.otf",56),fill=SOFT,anchor="ma")
    f=font("Inter-Bold.otf",170); parts=[(a[1],SKY),(a[2],AMB),(a[3],WHITE)]
    tot=sum(d.textlength(t,font=f) for t,_ in parts)+2*30; x=W//2-tot/2
    for t,c in parts:
        d.text((x,1030),t,font=f,fill=c,anchor="la"); x+=d.textlength(t,font=f)+30
    if sc.get("reveal"):
        x=W//2-tot/2; fl=font("Inter-Regular.otf",40)
        for (t,c),lab in zip(parts,sc["reveal"]):
            w=d.textlength(t,font=f); d.text((x+w/2,1250),lab,font=fl,fill=c,anchor="ma"); x+=w+30
def art_rows(d,sc,p):
    y=1000; f=font("Inter-Bold.otf",54); g=font("Inter-Regular.otf",46)
    for lab,val in sc["a"]:
        d.rounded_rectangle((120,y,W-120,y+110),26,fill=PANEL)
        d.text((170,y+28),lab,font=g,fill=SOFT); d.text((W-170,y+22),val,font=f,fill=WHITE,anchor="ra"); y+=140
ARTS={"timeline":art_timeline,"compass":art_compass,"code":art_code,"rows":art_rows}
def lesson(d,fr,sc,tsec,p):
    k=sc["kind"]
    if k=="quiz":
        _pill(d,sc.get("tag","PLAN IT  QUICK CHECK"),280)
        y=centered(d,wrap(d,sc["text"],font("Inter-Bold.otf",74),W-140),font("Inter-Bold.otf",74),400,WHITE,92)
        ARTS[sc["art"]](d,sc,p) if sc.get("art") else None
        d.rounded_rectangle((120,1560,W-120,1580),10,fill=PANEL)
        d.rounded_rectangle((120,1560,120+int((W-240)*(1-p)),1580),10,fill=AMB)
    elif k=="fig":
        from PIL import Image as _I
        _pill(d,sc.get("pill","FROM THE HANDBOOK"),300,SKY)
        im=_I.open(sc["img"]).convert("RGB"); mw=W-140; s=min(mw/im.width,1000/im.height); im=im.resize((int(im.width*s),int(im.height*s)))
        pw=im.width+40; ph=im.height+40; x0=(W-pw)//2; y0=max(480,(H-ph-300)//2+140)
        d.rounded_rectangle((x0,y0,x0+pw,y0+ph),28,fill=(246,248,252))
        fr.paste(im,(x0+20,y0+20))
        cf=font("Inter-Regular.otf",34); cl=wrap(d,sc["cite"],cf,W-200); yy=y0+ph+36
        for l in cl: d.text((100,yy),l,font=cf,fill=SOFT); yy+=46
        if sc.get("sub"): centered(d,wrap(d,sc["sub"],font("Inter-Bold.otf",52),W-160),font("Inter-Bold.otf",52),yy+30,AMB,68)
    elif k=="faa":
        _pill(d,"FAA SAYS",440,SKY)
        top=560; f=font("Inter-Regular.otf",56); q=wrap(d,"\u201c"+sc["quote"]+"\u201d",f,W-260)
        cf=font("Inter-Regular.otf",32); cl=wrap(d,sc["cite"],cf,W-260)
        h=len(q)*76+len(cl)*42+150
        d.rounded_rectangle((70,top,W-70,top+h),36,fill=(246,248,252))
        d.rectangle((70,top+36,90,top+h-36),fill=AMB)
        yy=top+60
        for l in q: d.text((130,yy),l,font=f,fill=INK); yy+=76
        yy+=30; d.line([(130,yy),(W-130,yy)],fill=(200,208,220),width=3); yy+=26
        for l in cl: d.text((130,yy),l,font=cf,fill=GREY); yy+=42
        if sc.get("sub"): centered(d,wrap(d,sc["sub"],font("Inter-Regular.otf",44),W-180),font("Inter-Regular.otf",44),top+h+50,SOFT,58)
    else:  # answer
        _pill(d,"ANSWER",560)
        y=centered(d,wrap(d,sc["text"],font("Inter-Bold.otf",150),W-120),font("Inter-Bold.otf",150),700,WHITE,170)
        if sc.get("sub"): y=centered(d,wrap(d,sc["sub"],font("Inter-Regular.otf",50),W-180),font("Inter-Regular.otf",50),y+40,AMB,66)
        if sc.get("art"): ARTS[sc["art"]](d,sc,1.0)
def main(spec_path,out):
    spec=json.load(open(spec_path)); scenes=spec["scenes"]
    if spec.get("voice"):
        va,total=voice_track(scenes,spec["voice"])
        pcm=mix(total,va,spec)
    elif spec.get("music")=="house":
        total=sum(s["dur"] for s in scenes); pcm=mix(total,None,spec)
    else:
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
            elif sc["kind"] in ("quiz","faa","answer","fig"):
                lesson(d,fr,sc,tsec,p)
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
