#!/usr/bin/env python3
"""Add reels from reels/extra.json to the queue, one a day at 12:30 PM Eastern after the last queued reel.
extra.json: [{"slug":"...","bpm":90,"scenes":[...],"caption":"..."}]  (scene format: see reel_maker.py)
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
    json.dump({"bpm":e.get("bpm",92),"seed":len(q)+n,"scenes":e["scenes"]},open(f"reels/{e['slug']}.json","w"),indent=1)
    reel_maker.main(f"reels/{e['slug']}.json",f"media/{name}.mp4")
    q.append({"id":name,"publish_at":f"{day}T12:30:00-05:00","files":[name+".mp4"],"caption":e["caption"],"approved":True})
    print("made",name,flush=True); day+=datetime.timedelta(days=1); n+=1
q.sort(key=lambda p:p["publish_at"])
json.dump(q,open("queue.json","w"),indent=2,ensure_ascii=False); open("queue.json","a").write("\n")
print(n,"added")
