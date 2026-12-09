#!/usr/bin/env python3
"""Render every spec in reels/pending/ with voice (needs ELEVENLABS_API_KEY), write the mp4 to spec['out'],
move the spec to reels/rendered/, log to reels/render.log. Runs in GitHub Actions."""
import json, glob, os, sys, shutil, time, traceback, subprocess
sys.path.insert(0,".")
import reel_maker
os.makedirs("reels/rendered",exist_ok=True)
log=open("reels/render.log","a"); fails=0
for p in sorted(glob.glob("reels/pending/*.json")):
    spec=json.load(open(p)); out=spec.pop("out"); tmp=p+".run.json"
    json.dump(spec,open(tmp,"w"))
    try:
        os.makedirs(os.path.dirname(out),exist_ok=True)
        reel_maker.main(tmp,out+".new.mp4"); os.replace(out+".new.mp4",out)
        d=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",out],capture_output=True,text=True).stdout.strip()
        shutil.move(p,"reels/rendered/"+os.path.basename(p)); log.write(f"{time.strftime('%F %T')} OK {out} {d}s\n")
    except BaseException as e:
        fails+=1; log.write(f"{time.strftime('%F %T')} FAIL {p}: {e!r}\n{traceback.format_exc()[-600:]}\n")
    finally:
        if os.path.exists(tmp): os.remove(tmp)
    log.flush()
sys.exit(0)
