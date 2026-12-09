#!/usr/bin/env python3
"""Lists the ElevenLabs voices on the account and writes a short sample of each candidate female voice
to previews/auditions/. Runs in GitHub Actions (needs ELEVENLABS_API_KEY)."""
import json, os, urllib.request, urllib.error
K=os.environ["ELEVENLABS_API_KEY"]; H={"xi-api-key":K}
def get(path):
    return json.load(urllib.request.urlopen(urllib.request.Request("https://api.elevenlabs.io"+path,headers=H),timeout=60))
vs=[]
try:
    vs=get("/v1/voices")["voices"]
except Exception as e:
    print("voices list failed",e)
os.makedirs("previews/auditions",exist_ok=True)
rows=[]
for v in vs:
    l=v.get("labels") or {}
    rows.append(f"{v['voice_id']}\t{v['name']}\t{v.get('category')}\t{l.get('gender')}\t{l.get('age')}\t{l.get('accent')}\t{l.get('descriptive') or l.get('description')}\t{l.get('use_case')}")
open("previews/auditions/voices.tsv","w").write("\n".join(rows))
fem=[v for v in vs if (v.get("labels") or {}).get("gender")=="female"]
if not fem:   # key is TTS-only (voices list is 401), so try ElevenLabs' stock female voices by id
    fem=[{"voice_id":i,"name":n} for n,i in [("Sarah","EXAVITQu4vr4xnSDxMaL"),("Jessica","cgSgspJ2msm6clMCkdW9"),("Alice","Xb7hH8MSUJpSbSDYk0k2"),("Matilda","XrExE9yKIg1WjnnlVkGX"),("Rachel","21m00Tcm4TlvDq8ikWAM"),("Lily","pFZP5JQG7iQjIQuC4Bku")]]
pref=["Sarah","Jessica","Alice","Matilda","Rachel","Lily","Bella","Laura"]
fem.sort(key=lambda v:(pref.index(v["name"].split(" -")[0]) if v["name"].split(" -")[0] in pref else 99))
TEXT="Checkpoints you can actually find out the window. Highway crossings, towns, lakes, small airports. Tap suggest, and they land along your course. Plan it. Check it. Fly it. Free to start at easy nav log dot com."
def tts(vid,model,vs):
    body=json.dumps({"text":TEXT,"model_id":model,"voice_settings":vs}).encode()
    rq=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_128",data=body,headers={**H,"Content-Type":"application/json"})
    return urllib.request.urlopen(rq,timeout=90).read()
done=0
for v in fem[:6]:
    nm=v["name"].split(" -")[0].replace(" ","")
    try:
        open(f"previews/auditions/{nm}.mp3","wb").write(tts(v["voice_id"],"eleven_multilingual_v2",{"stability":.4,"similarity_boost":.75,"style":.2,"speed":1.0,"use_speaker_boost":True})); done+=1
        print("ok",nm,v["voice_id"])
    except urllib.error.HTTPError as e: print("fail",nm,e.code,e.read()[:200])
print("female voices:",len(fem),"samples:",done)
