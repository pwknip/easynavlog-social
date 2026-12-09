#!/usr/bin/env python3
"""Voice audition v2: Jessica/Sarah, v3 vs v2, more spoken script. Needs ELEVENLABS_API_KEY (Actions)."""
import json, os, urllib.request, urllib.error
K=os.environ["ELEVENLABS_API_KEY"]; H={"xi-api-key":K,"Content-Type":"application/json"}
J,S="cgSgspJ2msm6clMCkdW9","EXAVITQu4vr4xnSDxMaL"
PLAIN="Okay, so, checkpoints. The kind you can actually spot out the window. Highway crossings, towns, lakes, little airports. Just tap Suggest, and they're laid out along your course. Plan it, check it, fly it. It's free to start, at easy nav log dot com."
TAGGED="[warmly] Okay, so, checkpoints. The kind you can actually spot out the window. Highway crossings, towns, lakes, little airports. [cheerfully] Just tap Suggest, and they're laid out along your course. Plan it, check it, fly it. It's free to start, at easy nav log dot com."
CASES=[
 ("jessica-v3-natural",J,"eleven_v3",PLAIN,{"stability":.5,"similarity_boost":.75}),
 ("jessica-v3-tags",J,"eleven_v3",TAGGED,{"stability":.5,"similarity_boost":.75}),
 ("jessica-v3-creative",J,"eleven_v3",TAGGED,{"stability":0.0,"similarity_boost":.75}),
 ("sarah-v3-tags",S,"eleven_v3",TAGGED,{"stability":.5,"similarity_boost":.75}),
 ("jessica-v2-spoken",J,"eleven_multilingual_v2",PLAIN,{"stability":.3,"similarity_boost":.7,"style":0.0,"speed":1.0,"use_speaker_boost":False}),
 ("jessica-flash-spoken",J,"eleven_flash_v2_5",PLAIN,{"stability":.35,"similarity_boost":.7,"style":0.0}),
]
os.makedirs("previews/auditions2",exist_ok=True)
for name,vid,model,text,vs in CASES:
    try:
        rq=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_128",
            data=json.dumps({"text":text,"model_id":model,"voice_settings":vs}).encode(),headers=H)
        open(f"previews/auditions2/{name}.mp3","wb").write(urllib.request.urlopen(rq,timeout=120).read()); print("ok",name)
    except urllib.error.HTTPError as e: print("fail",name,e.code,e.read()[:300])
