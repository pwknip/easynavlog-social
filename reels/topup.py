#!/usr/bin/env python3
"""Add voiced reels from reels/extra.json to the queue, one a day at 12:30 PM Eastern after the last queued reel.
extra.json: [{"slug":"...","scenes":[... every scene has a "say" line ...],"caption":"..."}]  (scene format: see reel_maker.py)
The reel is NOT rendered here: this writes reels/pending/<id>.json and queues the mp4 name. Pushing the pending spec
triggers .github/workflows/render.yml, which voices and renders it (ElevenLabs key lives there) and commits the mp4.
Entries whose slug already exists in the queue are skipped. Run from the repo root."""
import json, sys, datetime, os
sys.path.insert(0,".")
import reel_maker
q=json.load(open("queue.json"))
last=max([p["publish_at"][:10] for p in q if any(f.endswith(".mp4") for f in p.get("files",[]))],default=None)
day=datetime.date.fromisoformat(last)+datetime.timedelta(days=1) if last else datetime.date.today()+datetime.timedelta(days=1)
day=max(day,datetime.date.today()+datetime.timedelta(days=1))
have={p["id"].split("-reel-",1)[1] for p in q if "-reel-" in p["id"]}
n=0
for e in json.load(open("reels/extra.json")):
    if e["slug"] in have: continue
    name=f"{day}-reel-{e['slug']}"
    assert "—" not in e["caption"] and "–" not in e["caption"]
    assert all(s.get("say") for s in e["scenes"]),"every scene needs a say line"
    assert not any("—" in s["say"] or "–" in s["say"] for s in e["scenes"])
    vj=json.load(open("reels/voice.json"))
    os.makedirs("reels/pending",exist_ok=True)
    json.dump({"voice":vj["voice"],"style":vj.get("style","bright"),"seed":len(q)+n,"scenes":e["scenes"],"out":f"media/{name}.mp4"},open(f"reels/pending/{name}.json","w"),indent=1)
    q.append({"id":name,"publish_at":f"{day}T12:30:00-05:00","files":[name+".mp4"],"caption":e["caption"],"approved":True})
    print("pending",name,flush=True); day+=datetime.timedelta(days=1); n+=1
q.sort(key=lambda p:p["publish_at"])
json.dump(q,open("queue.json","w"),indent=2,ensure_ascii=False); open("queue.json","a").write("\n")
print(n,"added")
