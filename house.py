"""Synthesized house music for reels. house(total_s, style, seed, duck=None) -> float32 stereo array (n,2)."""
import numpy as np

SR = 44100
rng0 = np.random.default_rng

def midi(n): return 440.0 * 2 ** ((n - 69) / 12)

def lowpass(x, fc, sr=SR):
    # one-pole cascaded x2
    a = np.exp(-2 * np.pi * fc / sr)
    for _ in range(2):
        y = np.empty_like(x); s = 0.0
        for i in range(len(x)):
            s = (1 - a) * x[i] + a * s
            y[i] = s
        x = y
    return x

def fast_lp(x, fc):
    # FFT brickish lowpass (fast), smooth rolloff
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / fc) ** 4)
    return np.fft.irfft(X, len(x))

def fast_hp(x, fc):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 - 1 / (1 + (f / fc) ** 4)
    return np.fft.irfft(X, len(x))

def kick(n=int(SR * .4)):
    t = np.arange(n) / SR
    f = 45 + 110 * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 9) * 1.0 + np.random.default_rng(1).standard_normal(n) * np.exp(-t * 120) * .15

def hat(open_, rng):
    n = int(SR * (.22 if open_ else .05))
    t = np.arange(n) / SR
    x = fast_hp(rng.standard_normal(n), 7000)
    return x * np.exp(-t * (14 if open_ else 70))

def clap(rng):
    n = int(SR * .25)
    t = np.arange(n) / SR
    x = fast_hp(fast_lp(rng.standard_normal(n), 3500), 900)
    env = np.exp(-t * 22)
    for d in (0, .011, .022):
        env += np.where(t > d, np.exp(-(t - d) * 90), 0) * .8
    return x * env * .5

def saw(f, n, detune=(0, .1, -.1)):
    t = np.arange(n) / SR
    out = np.zeros(n)
    for d in detune:
        ph = (t * f * 2 ** (d / 12)) % 1.0
        out += 2 * ph - 1
    return out / len(detune)

def adsr(n, a=.005, d=.15, s=.4, r=.05):
    e = np.ones(n) * s
    na, nd, nr = int(a * SR), int(d * SR), int(r * SR)
    e[:na] = np.linspace(0, 1, na, endpoint=False)
    e[na:na + nd] = np.linspace(1, s, nd)[:max(0, n - na)] if na < n else e[na:na + nd]
    if nr: e[-nr:] *= np.linspace(1, 0, nr)
    return e

STYLES = {
    # name: bpm, chord roots (midi, minor/major quality), bass pattern, stab pattern, brightness
    "classic": dict(bpm=124, prog=[(57, "m7"), (53, "M7"), (48, "M7"), (55, "7")], stab=[0, 3, 6, 10], bass="off", cut=2600, clap=True),
    "deep":    dict(bpm=122, prog=[(50, "m7"), (46, "M7"), (43, "m7"), (45, "7")], stab=[2, 5, 10, 13], bass="roll", cut=1500, clap=True),
    "bright":  dict(bpm=126, prog=[(60, "M7"), (57, "m7"), (53, "M7"), (55, "7")], stab=[0, 2, 6, 8, 12, 14], bass="off", cut=4200, clap=True),
}
QUAL = {"m7": [0, 3, 7, 10], "M7": [0, 4, 7, 11], "7": [0, 4, 7, 10]}

def house(total, style="classic", seed=1, duck=None):
    S = STYLES[style]
    rng = rng0(seed)
    bpm = S["bpm"]; beat = 60 / bpm; step = beat / 4
    N = int(total * SR) + SR
    kd = np.zeros(N); drums = np.zeros(N); bass = np.zeros(N); chords = np.zeros(N)
    K = kick(); H_o = hat(True, rng); H_c = hat(False, rng); C = clap(rng)

    def put(buf, snd, pos, g=1.0):
        i = int(pos * SR)
        if i >= len(buf): return
        m = min(len(snd), len(buf) - i)
        buf[i:i + m] += snd[:m] * g

    nbeats = int(total / beat) + 2
    bar_len = 4
    intro_bars = 2  # no bass/stabs in first 2 bars (filtered build)
    for b in range(nbeats):
        t0 = b * beat
        bar = b // 4
        put(drums, K, t0, .95); put(kd, np.ones(int(SR * .22)) * np.linspace(1, 0, int(SR * .22)), t0)
        if b % 4 in (1, 3) and S["clap"] and bar >= 1: put(drums, C, t0, .55)
        put(drums, H_o, t0 + beat / 2, .28)
        if bar >= 1:
            for s in (1, 3):
                put(drums, H_c, t0 + s * step, .10 + .04 * rng.random())
        # bass
        prog = S["prog"][(bar // 2) % 4]
        root = prog[0] - 12
        if bar >= intro_bars:
            if S["bass"] == "off":
                nl = int(step * 2.6 * SR)
                for k, off in enumerate((2, 6, 10, 14)):
                    if b % 4 == k:  # place per beat: offbeat 8th
                        pass
                nn = int(beat * .45 * SR)
                f = midi(root)
                tt = np.arange(nn) / SR
                snd = np.sin(2 * np.pi * f * tt) + .35 * np.sin(4 * np.pi * f * tt)
                snd *= adsr(nn, .004, .09, .7, .04)
                put(bass, snd, t0 + beat / 2, .75)
            else:
                for k in range(4):
                    nn = int(step * 1.6 * SR)
                    f = midi(root + (12 if k == 3 else 0))
                    tt = np.arange(nn) / SR
                    snd = np.sin(2 * np.pi * f * tt) + .3 * np.sin(4 * np.pi * f * tt)
                    put(bass, snd * adsr(nn, .004, .06, .6, .02), t0 + k * step, .7)
        # stabs once per bar on specific 16ths
        if b % 4 == 0 and bar >= intro_bars:
            ch = QUAL[prog[1]]
            for sp in S["stab"]:
                nn = int(step * 1.7 * SR)
                snd = np.zeros(nn)
                for iv in ch:
                    snd += saw(midi(prog[0] + 12 + iv), nn, (0, .08, -.08))
                snd = fast_lp(snd, S["cut"]) * adsr(nn, .003, .1, .35, .04) * .16
                put(chords, snd, t0 + sp * step, 1.0)

    bass = fast_lp(bass, 320)
    # pad underneath after intro, slow chords
    pad = np.zeros(N)
    nb = int(beat * 8 * SR)
    for blk in range(int(total / (beat * 8)) + 2):
        prog = S["prog"][blk % 4]
        snd = np.zeros(nb)
        for iv in QUAL[prog[1]]:
            snd += saw(midi(prog[0] + 12 + iv), nb, (0, .1, -.1))
        snd = fast_lp(snd, 1200) * (np.sin(np.linspace(0, np.pi, nb)) ** .6) * .045
        put(pad, snd, blk * beat * 8 + (intro_bars * 4 * beat if False else 0))
    # filter-sweep intro on pad: simple gain ramp
    ramp = np.clip(np.arange(N) / SR / (intro_bars * 4 * beat), 0, 1)
    pad *= ramp

    # sidechain: smooth duck from kick positions (+ optional voice envelope)
    env = 1 - .75 * np.clip(kd, 0, 1)
    sc = np.convolve(env, np.ones(200) / 200, mode="same")
    bus = (bass * .9 + chords + pad) * sc
    mix = drums + bus
    if duck is not None:
        d = np.zeros(N); m = min(N, len(duck)); d[:m] = duck[:m]
        mix = drums * (1 - .15 * d) + bus * (1 - .45 * d)
    mix = mix[:int(total * SR)]
    # fade out end
    fo = int(1.2 * SR)
    mix[-fo:] *= np.linspace(1, 0, fo)
    mix = np.tanh(mix * 1.3) * .8
    return np.stack([mix, mix], 1).astype(np.float32)

if __name__ == "__main__":
    import sys, wave
    style, secs, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
    y = house(secs, style, 3)
    with wave.open(out, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
