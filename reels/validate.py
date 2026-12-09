#!/usr/bin/env python3
"""Sanity-check queue.json and every queued file. Exit 1 on any problem. Run from the repo root."""
import json, os, subprocess, sys
q=json.load(open("queue.json")); bad=[]
ids=set()
for p in q:
    i=p["id"]
    if i in ids: bad.append(f"duplicate id {i}")
    ids.add(i)
    cap=p.get("caption","")
    if "—" in cap or "–" in cap: bad.append(f"{i}: dash in caption")
    if len(cap)>2200: bad.append(f"{i}: caption too long")
    for f in p.get("files",[]):
        path="media/"+f
        if not os.path.exists(path):
            if f.endswith(".mp4") and os.path.exists(f"reels/pending/{i}.json"): continue   # waiting for the render workflow
            bad.append(f"{i}: missing {path}"); continue
        if f.lower().endswith(".mp4"):
            out=subprocess.run(["ffprobe","-v","error","-show_entries","stream=codec_type,codec_name,width,height:format=duration","-of","json",path],capture_output=True,text=True).stdout
            j=json.loads(out); st={s["codec_type"]:s for s in j["streams"]}; dur=float(j["format"]["duration"])
            if "audio" not in st: bad.append(f"{i}: no audio")
            v=st.get("video",{})
            if (v.get("width"),v.get("height"))!=(1080,1920) or v.get("codec_name")!="h264": bad.append(f"{i}: not 1080x1920 h264")
            if not 3<=dur<=90: bad.append(f"{i}: duration {dur}")
        elif not f.lower().endswith(".jpg"): bad.append(f"{i}: unsupported {f}")
        elif os.path.getsize(path)>8_000_000: bad.append(f"{i}: image over 8 MB")
reels=sorted(p["publish_at"] for p in q if any(f.endswith(".mp4") for f in p.get("files",[])))
days=[r[:10] for r in reels]
if len(days)!=len(set(days)): bad.append("two reels on one day")
print(len(q),"items,",len(reels),"reels, last reel day",days[-1] if days else "-")
print("\n".join(bad) or "OK"); sys.exit(1 if bad else 0)
