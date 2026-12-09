#!/usr/bin/env python3
"""Voice audition v2: Jessica/Sarah, v3 vs v2, more spoken script. Needs ELEVENLABS_API_KEY (Actions)."""
import json, os, urllib.request, urllib.error
K=os.environ["ELEVENLABS_API_KEY"]; H={"xi-api-key":K,"Content-Type":"application/json"}
J,S="cgSgspJ2msm6clMCkdW9","EXAVITQu4vr4xnSDxMaL"
T="Checkpoints you can actually spot out the window. Highway crossings, towns, lakes, and small airports. Tap Suggest, and they're laid out along your course. Plan it. Check it. Fly it. It's free to start at easy nav log dot com."
V2={"stability":.55,"similarity_boost":.75,"style":0.0,"speed":0.98,"use_speaker_boost":True}
V3={"stability":.5,"similarity_boost":.75}
M="eleven_multilingual_v2"
CASES=[
 ("matilda-v2","XrExE9yKIg1WjnnlVkGX",M,T,V2),
 ("rachel-v2","21m00Tcm4TlvDq8ikWAM",M,T,V2),
 ("serena-v2","pMsXgVXv3BLzUgSXRplE",M,T,V2),
 ("sarah-v2","EXAVITQu4vr4xnSDxMaL",M,T,V2),
 ("lily-v2","pFZP5JQG7iQjIQuC4Bku",M,T,V2),
 ("matilda-v3","XrExE9yKIg1WjnnlVkGX","eleven_v3",T,V3),
 ("dorothy-v2","ThT5KcBeYPX3keUQqHPh",M,T,V2),
]
os.makedirs("previews/auditions3",exist_ok=True)
for name,vid,model,text,vs in CASES:
    try:
        rq=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_128",
            data=json.dumps({"text":text,"model_id":model,"voice_settings":vs}).encode(),headers=H)
        open(f"previews/auditions3/{name}.mp3","wb").write(urllib.request.urlopen(rq,timeout=120).read()); print("ok",name)
    except urllib.error.HTTPError as e: print("fail",name,e.code,e.read()[:300])
