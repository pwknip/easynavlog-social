#!/usr/bin/env python3
"""Turn queued silent reels into voiced specs for the render workflow.
  python3 reels/make_pending.py preview          -> previews/checkpoints.mp4 only (not queued)
  python3 reels/make_pending.py all              -> re-render every queued, not yet posted reel with voice
Voice id lives in reels/voice.json."""
import json, sys, os
sys.path.insert(0,"reels")
from voice_lines import VOICE
VJ=json.load(open("reels/voice.json"))
def spec_for(slug,seed_i,out):
    s=json.load(open(f"reels/{slug}.json"))
    lines=VOICE[slug]; assert len(lines)==len(s["scenes"]),slug
    for sc,l in zip(s["scenes"],lines): sc["say"]=l
    s["voice"]=VJ["voice"]; s["style"]=VJ.get("style","bright"); s["seed"]=seed_i; s["out"]=out
    return s
mode=sys.argv[1]
os.makedirs("reels/pending",exist_ok=True)
if mode=="preview":
    json.dump(spec_for("checkpoints",3,"previews/checkpoints.mp4"),open("reels/pending/preview-checkpoints.json","w"),indent=1)
else:
    q=json.load(open("queue.json"))
    for p in q:
        if "-reel-" not in p["id"] or any(d for d in p.get("done",[])): continue
        slug=p["id"].split("-reel-",1)[1]
        if slug not in VOICE: continue
        json.dump(spec_for(slug,hash(slug)%50+1,"media/"+p["files"][0]),open(f"reels/pending/{p['id']}.json","w"),indent=1)
        print("pending",p["id"])
