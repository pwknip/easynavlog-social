"""Full-structure house track: intro, groove, build, drop, breakdown, drop 2. render(style, seed) -> stereo float32."""
import numpy as np, wave, sys
from house import *

CFG = {
 "classic": dict(bpm=124, prog=[(57,"m7"),(53,"M7"),(48,"M7"),(55,"7")], arp=[0,1,2,3,2,1,2,3], cut=1700),
 "deep":    dict(bpm=122, prog=[(50,"m7"),(46,"M7"),(43,"m7"),(45,"7")], arp=[0,2,1,3,2,1,3,2], cut=1400),
 "bright":  dict(bpm=126, prog=[(60,"M7"),(57,"m7"),(53,"M7"),(55,"7")], arp=[0,1,2,3,3,2,1,2], cut=2000),
}
BARS = 28
VOX = False

def pluck(f, n, cut):
    t = np.arange(n)/SR
    x = saw(f, n, (0,.07,-.07)) + .5*np.sin(2*np.pi*f*2*t)
    x = fast_lp(x, cut) * np.exp(-t*9)
    return x

VOW = {"a": (800,1150,2900), "o": (450,800,2830), "e": (500,1750,2450), "u": (330,900,2400)}
def vox(f, n, vowel, glide=True, vib=True):
    t = np.arange(n)/SR
    ff = f*np.where(t < .04, 2**(-1.5/12 + 1.5/12*t/.04), 1) if glide else f*np.ones(n)
    if vib: ff = ff*(1+.006*np.sin(2*np.pi*5.5*t)*np.clip(t*6,0,1))
    ph = 2*np.pi*np.cumsum(ff)/SR
    x = sum(np.sin(k*ph)/k**.9 for k in range(1,26) if k*f < 9000)
    x = x + .03*fast_hp(np.random.default_rng(5).standard_normal(n), 3000)  # breath
    X = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1/SR)
    g = np.zeros_like(fr)
    for fc, w, a in zip(VOW[vowel], (90,110,200), (1,.7,.35)):
        g += a*np.exp(-((fr-fc)/w)**2)
    x = np.fft.irfft(X*(g+.02), n)
    return x/ (np.abs(x).max()+1e-9)

def delay(x, d, fb=.38, taps=4):
    out = x.copy(); sh = int(d*SR)
    for k in range(1, taps+1):
        out[sh*k:] += x[:len(x)-sh*k] * (fb**k)
    return out

def render(style="classic", seed=3, total_s=None, duck=None):
    """total_s None -> the 28 bar demo arrangement. Otherwise a short-form layout that fits total_s seconds:
    2 bars intro, 3 groove, 2 build, the rest drop (no breakdown)."""
    global BARS
    C = CFG[style]; rng = rng0(seed)
    bpm = C["bpm"]; beat = 60/bpm; step = beat/4; bar = beat*4
    if total_s is None:
        BARS = 28; secs = lambda b: ("intro" if b<4 else "groove" if b<8 else "build" if b<12 else "drop" if b<20 else "break" if b<24 else "drop"); bs, be = 8, 12
    else:
        BARS = max(9, int(np.ceil((total_s+1.2)/bar)))
        i1, g1 = 2, 5
        b1 = 7 if BARS >= 11 else 6; i1, g1 = (2, b1-2) 
        secs = lambda b, g1=g1, b1=b1: ("intro" if b<2 else "groove" if b<g1 else "build" if b<b1 else "drop"); bs, be = g1, b1
    total = BARS*bar + 2.5
    N = int(total*SR)
    L = lambda: np.zeros(N)
    kd, drums, bass, stabs, lead, pad, fx, vocalish = L(),L(),L(),L(),L(),L(),L(),L()
    voxb = L()
    K = kick(); Ho = hat(True, rng); Hc = hat(False, rng); Cl = clap(rng)
    def put(buf, snd, pos, g=1.0):
        i = int(pos*SR)
        if i >= N or i < 0: return
        m = min(len(snd), N-i); buf[i:i+m] += snd[:m]*g
    sections = secs
    for b in range(BARS):
        sec = sections(b); t0 = b*bar
        prog = C["prog"][(b//2)%4]; root = prog[0]-12; ch = QUAL[prog[1]]
        last_bar_of_build = (b == be-1)
        for q in range(4):
            tb = t0 + q*beat
            kick_on = sec in ("intro","groove","drop") or (sec=="build" and b<be-1) 
            if last_bar_of_build and q>=3: kick_on = False
            if kick_on:
                put(drums, K, tb, .95); put(kd, np.linspace(1,0,int(SR*.22)), tb)
            if sec in ("groove","drop") or (sec=="build" and not last_bar_of_build):
                if q in (1,3): put(drums, Cl, tb, .55)
            if sec != "break" and not (last_bar_of_build and q==3):
                put(drums, Ho, tb+beat/2, .26)
            if sec in ("groove","build","drop"):
                for s in (1,3):
                    put(drums, Hc, tb+s*step, .09+.04*rng.random())
            if sec == "break" and q in (0,2):
                put(drums, Hc, tb, .1)
            # bass
            if sec in ("groove","build","drop") and not last_bar_of_build:
                nn = int(beat*.5*SR); tt = np.arange(nn)/SR; f = midi(root)
                s = (np.sin(2*np.pi*f*tt)+.3*np.sin(4*np.pi*f*tt))*adsr(nn,.004,.09,.7,.04)
                put(bass, s, tb+beat/2, .8)
            # lead arpeggio (drop + break)
            if sec in ("drop","break"):
                for s in range(4):
                    idx = C["arp"][(q*4+s)%8]
                    note = prog[0]+12+ch[idx%4]
                    nn = int(step*2.2*SR)
                    put(lead, pluck(midi(note), nn, C["cut"]), tb+s*step, .07 if sec=="drop" else .05)
        # vocal chops / held oohs
        if VOX and sec == "drop":
            for k,(sp,ln,iv,vw) in enumerate([(0,3,0,"o"),(3,2,2,"a"),(6,3,1,"o"),(10,2,3,"e"),(12,4,2,"a")]):
                nn = int(step*ln*SR*.9)
                if b%2: iv = (iv+1)%4
                put(voxb, vox(midi(prog[0]+12+ch[iv]), nn, vw)*adsr(nn,.006,.08,.8,.03), t0+sp*step, .30)
        if VOX and sec == "break" and b%2==0:
            nn = int(bar*2*SR*.95)
            for iv in (0,2):
                put(voxb, vox(midi(prog[0]+ch[iv]), nn, "u", glide=False)*adsr(nn,.25,.3,.8,.5), t0, .16)
        # stabs on the drop and groove
        if sec in ("groove","build","drop") and not last_bar_of_build:
            for sp in ((3,6,10,13) if sec=="drop" else (6,14)):
                nn = int(step*1.8*SR); snd = np.zeros(nn)
                for iv in ch: snd += saw(midi(prog[0]+12+iv), nn, (0,.08,-.08))
                put(stabs, fast_lp(snd, 1800)*adsr(nn,.003,.1,.35,.04)*.10, t0+sp*step)
        # pad (always after intro), longer when break
        if b%2==0 and b>=2:
            nb = int(bar*2*SR); snd = np.zeros(nb)
            for iv in ch: snd += saw(midi(prog[0]+12+iv), nb, (0,.1,-.1))
            g = .09 if sec=="break" else .04
            put(pad, fast_lp(snd,1300)*np.sin(np.linspace(0,np.pi,nb))**.5*g, t0)
        # snare roll through last bar of build, accelerating
        if last_bar_of_build:
            n_hits = 0; pos = 0.0
            while pos < bar:
                prog_ = pos/bar
                put(drums, Cl, t0+pos, .25+.5*prog_)
                pos += beat/(2 + int(prog_*4))*1.0
        # riser noise over the whole build section
        if b == bs:
            n = int(bar*(be-bs)*SR); tt = np.arange(n)/SR
            noise = fast_hp(rng.standard_normal(n), 1500)*(np.linspace(0,1,n)**2)*.28
            f = 200 + 2800*(np.linspace(0,1,n)**2)
            sweep = np.sin(2*np.pi*np.cumsum(f)/SR)*(np.linspace(0,1,n)**2)*.08
            put(fx, noise+sweep, t0)
        # crash at each drop start
        if b in ((12, 24) if total_s is None else (be,)):
            n = int(2.2*SR); put(fx, fast_hp(rng.standard_normal(n),5000)*np.exp(-np.arange(n)/SR*2.2)*.35, t0)
    voxb = delay(voxb, beat*.75, .35, 4)
    lead = delay(lead, beat*.75, .25, 3)
    stabs = delay(stabs, beat*.75, .3, 3)
    sc = np.convolve(1-.75*np.clip(kd,0,1), np.ones(200)/200, mode="same")
    bass = fast_lp(bass, 320)
    bus = (bass*.95 + stabs + lead + pad)*sc + voxb*(.6+.4*sc)
    if duck is not None:
        d = np.zeros(N); m = min(N, len(duck)); d[:m] = duck[:m]
        mix = drums*(1-.2*d) + bus*(1-.5*d) + fx*(1-.4*d)
    else:
        mix = drums + bus + fx
    end = int((total_s if total_s else BARS*bar+1.5)*SR)
    mix = mix[:end]
    fo = int((1.6 if total_s else 2)*SR); mix[-fo:] *= np.linspace(1,0,fo)
    mix = np.tanh(mix*1.25)*.82
    return np.stack([mix,mix],1).astype(np.float32)

if __name__ == "__main__":
    y = render(sys.argv[1]); out = sys.argv[2]
    with wave.open(out,"wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(y,-1,1)*32767).astype("<i2").tobytes())
