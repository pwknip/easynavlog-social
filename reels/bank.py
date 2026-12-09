#!/usr/bin/env python3
"""Render the reel bank and queue every reel (approved) at 12:30 PM Eastern, one a day.
Claims here are limited to what easynavlog.com itself says. Run from the repo root:
  python3 reels/bank.py 2026-12-10      (first publish date)"""
import json, sys, datetime, subprocess, os
sys.path.insert(0,".")
import reel_maker
A="reel_assets/"
SHEET_CROP={"standard":(0,0,1632,1150),"kalamazoo":(0,0,1632,1150),"melbourne":(0,0,2112,1150),"farmingdale":(0,0,2112,1150),"dubuque":(0,0,2112,1150)}
def sheet(n,cap,dur=5.5): return {"kind":"shot","image":A+f"sheet-{n}.webp","crop":list(SHEET_CROP[n]),"caption":cap,"dur":dur}
def shot(img,cap,dur=4.8,crop=None):
    s={"kind":"shot","image":A+img,"caption":cap,"dur":dur}
    if crop: s["crop"]=crop
    return s
def text(t,sub=None,dur=2.8): return {"kind":"text","text":t,"sub":sub,"dur":dur}
def end(t,sub,dur=3.5): return {"kind":"end","text":t,"sub":sub,"fine":"Sample flight. A planning aid, not for navigation. Verify with your POH, charts and an official briefing.","dur":dur}
HT="#flighttraining #studentpilot #aviationstudent #navlog #pilotlife"
LAY="Layouts are named by city, with no school names or logos."
R=[
("checkpoints",92,[text("Checkpoints you can actually see?","Not a fix that only exists on a GPS."),
  shot("checkpoints.png","Highway crossings, towns, lakes, small airports.",5.2,[0,0,1076,1290]),
  shot("home.png","Tap Suggest and they land along your course.",4.2,[60,60,1260,1620]),
  end("Plan it.\nCheck it.\nFly it.","Free to start")],
 "Checkpoints you can find out the window.\n\nTap Suggest and EasyNavLog lays highway crossings, towns, lakes and small airports along your course, named like a real navlog. Drag any of them, star the ones you use every week. You make the final call on every checkpoint.\n\neasynavlog.com\n\n#vfr #crosscountry #studentpilot #flighttraining #pilotlife"),
("airspace",96,[text("What are you flying through?","Look at it before you fly it."),
  shot("airspace.png","Class B, C and D, restricted areas and MOAs.",5.2),
  shot("checkpoints.png","Stay under a shelf, or route around it.",4.4,[0,0,1076,1290]),
  end("Plan it.\nCheck it.\nFly it.","Advisory only. You are the PIC.")],
 "Your flight from the side, against the shelves.\n\nEasyNavLog shows Class B, C and D, restricted areas and MOAs along your route at your altitude. If you would rather stay under a shelf, it finds the altitude. If you would rather stay out of it, it finds the route.\n\nAdvisory only. You are still the pilot in command, and the chart and ATC win.\n\neasynavlog.com\n\n#airspace #vfr #studentpilot #flighttraining #checkride"),
("windtriangle",88,[text("Show your work.","Every leg, in E6B order."),
  shot("windtriangle.png","True course, wind, correction, headings.",5.6),
  shot("home.png","Then print it on your form.",4.2,[60,60,1260,1620]),
  end("Check it\nby hand.","Then stop copying it by hand")],
 "The wind triangle, worked for every leg.\n\nTrue course, wind aloft, wind correction, true heading, variation, magnetic heading, ground speed, time and fuel, in the same order you would work it on an E6B, so you can check it against your own math.\n\neasynavlog.com\n\n#groundschool #studentpilot #flighttraining #privatepilot #cfi"),
("weather",100,[text("Weather for when you are going.","Not just right now."),
  shot("weather.png","METARs and TAFs matched to your ETAs.",5.6),
  shot("airspace.png","Then check what you will fly through.",4.2),
  end("Plan it.\nCheck it.\nFly it.","Always get an official briefing")],
 "The forecast for when you are going, not for right now.\n\nMETARs and TAFs for the departure, the destination and the towered fields near your line, each matched to your ETA over that field. Convective SIGMETs, G-AIRMETs, PIREPs and TFRs are drawn on the map.\n\nThis is a sample weather page. Always get an official briefing before flight.\n\neasynavlog.com\n\n#aviationweather #studentpilot #flighttraining #crosscountry #aviationstudent"),
("no-account",92,[text("Still filling out your navlog by hand?","Here is a faster way."),
  shot("home.png","Type a route. Pick your airplane.",4.5,[60,60,1260,1620]),
  shot("checkpoints.png","Tap Suggest. Checkpoints you can see.",5,[0,0,1076,1290]),
  shot("airspace.png","See your flight against the airspace.",4.5),
  shot("windtriangle.png","Every leg worked like an E6B.",4.5),
  end("Plan it.\nCheck it.\nFly it.","Free to start")],
 "Try it right now, no account needed.\n\nPick two airports and your airplane, and EasyNavLog works the wind triangle for every leg and shows the navlog. Standard navlogs are free.\n\nSample flight, not for navigation.\n\neasynavlog.com\n\n"+HT),
("told",84,[text("Worked on your airplane's own charts.","Not a template with blanks."),
  shot("told-tiles.png","Takeoff and landing distances.",5.4,[0,0,702,445]),
  shot("home.png","Weight and balance, with a warning.",4.2,[60,60,1260,1620]),
  end("Do the math.\nCheck the math.","It warns when a weight cannot apply")],
 "Weight and balance, takeoff and landing distances, climb and cruise, worked from your airplane's own charts, with the trace drawn on the chart so you can check it.\n\nIt stops and warns when a weight cannot belong to your airplane. Always check against your POH.\n\neasynavlog.com\n\n#weightandbalance #studentpilot #flighttraining #cfi #aviationstudent"),
("four-forms",96,[text("Every school has its own navlog.","Same flight, different form."),
  shot("four-forms.png","Standard, Kalamazoo, Melbourne, Farmingdale.",6),
  end("Send us\nyour form.","We build the layout")],
 "One flight, four different navlogs.\n\nThis is the same sample flight on the Standard, Kalamazoo, Melbourne and Farmingdale layouts. Same numbers, in the columns and order your program hands out.\n\nStandard is free. School layouts are part of Pro, with a 14 day free trial. "+LAY+"\n\neasynavlog.com\n\n#flightschool #collegiateaviation #studentpilot #aviationstudent #flighttraining"),
("kalamazoo",90,[text("Is this your school's navlog?","The Kalamazoo layout."),
  sheet("kalamazoo","Filled in, in the form's own order.",6),
  end("Not yours?\nSend it.","We build layouts for classes that ask")],
 "Is this your school's navlog?\n\nThis is the Kalamazoo layout in EasyNavLog, filled in for a sample flight. "+LAY+"\n\nDon't see yours? DM us a photo of your blank form and we will build it.\n\neasynavlog.com\n\n#collegiateaviation #flightschool #studentpilot #aviationstudent #flighttraining"),
("melbourne",94,[text("Is this your school's navlog?","The Melbourne layout."),
  sheet("melbourne","Same flight, different columns.",6),
  end("Not yours?\nSend it.","We build layouts for classes that ask")],
 "Is this your school's navlog?\n\nThis is the Melbourne layout in EasyNavLog, filled in for a sample flight. "+LAY+"\n\nDon't see yours? DM us a photo of your blank form and we will build it.\n\neasynavlog.com\n\n#collegiateaviation #flightschool #studentpilot #aviationstudent #flighttraining"),
("farmingdale",86,[text("Is this your school's navlog?","The Farmingdale layout."),
  sheet("farmingdale","Your program's form, filled in.",6),
  end("Not yours?\nSend it.","We build layouts for classes that ask")],
 "Is this your school's navlog?\n\nThis is the Farmingdale layout in EasyNavLog, filled in for a sample flight. "+LAY+"\n\nDon't see yours? DM us a photo of your blank form and we will build it.\n\neasynavlog.com\n\n#collegiateaviation #flightschool #studentpilot #aviationstudent #flighttraining"),
("dubuque",98,[text("Is this your school's navlog?","The Dubuque layout."),
  sheet("dubuque","Risk assessment, fuel and W&B blocks included.",6),
  end("Not yours?\nSend it.","We build layouts for classes that ask")],
 "Is this your school's navlog?\n\nThis is the Dubuque layout in EasyNavLog, filled in for a sample flight. "+LAY+"\n\nDon't see yours? DM us a photo of your blank form and we will build it.\n\neasynavlog.com\n\n#collegiateaviation #flightschool #studentpilot #aviationstudent #flighttraining"),
("standard",90,[text("The free one.","Standard navlogs cost nothing."),
  sheet("standard","Free on every flight.",6),
  end("Plan it.\nCheck it.\nFly it.","Free to start")],
 "The standard EasyNavLog navlog is free.\n\nPick two airports and your airplane, and it works the wind triangle for every leg. School layouts are part of Pro, with a 14 day free trial.\n\nSample flight, not for navigation.\n\neasynavlog.com\n\n"+HT),
("checkpoints-2",102,[text("Pilotage, made easier.","Pick checkpoints you can see."),
  shot("checkpoints.png","Drag them. Star the ones you use.",5.4,[0,0,1076,1290]),
  shot("windtriangle.png","Then work every leg.",4.4),
  end("Plan it.\nCheck it.\nFly it.","Free to start")],
 "Pilotage works when the checkpoints are things you can find out the window.\n\nEasyNavLog suggests highway crossings, towns, lakes and small airports along your course. Drag them, star the ones you use every week, and make the final call yourself.\n\neasynavlog.com\n\n#pilotage #vfr #studentpilot #flighttraining #crosscountry"),
("layouts-ask",90,[text("Which navlog does your program use?","Tell us in the comments."),
  shot("four-forms.png","We add layouts as students send them in.",5.4),
  end("Send us\nyour form.","DM a photo of the blank sheet")],
 "Which navlog does your program hand you?\n\nWe are adding school layouts as students send them in. Live now: Melbourne, Kalamazoo, Farmingdale, Daytona, Lafayette, Dubuque and Grand Forks. "+LAY+"\n\nDM us a photo of your blank form and we will build it. Tell us where you fly in the comments.\n\neasynavlog.com\n\n#collegiateaviation #flightschool #aviationstudent #studentpilot #futurepilot"),
]
def main(start):
    d0=datetime.date.fromisoformat(start)
    q=json.load(open("queue.json")); ids={p["id"] for p in q}
    for i,(slug,bpm,scenes,cap) in enumerate(R):
        date=d0+datetime.timedelta(days=i)
        name=f"{date}-reel-{slug}"
        if name in ids: continue
        assert "—" not in cap and "–" not in cap
        spec={"bpm":bpm,"seed":i+3,"scenes":scenes}
        json.dump(spec,open(f"reels/{slug}.json","w"),indent=1)
        reel_maker.main(f"reels/{slug}.json",f"media/{name}.mp4")
        q.append({"id":name,"publish_at":f"{date}T12:30:00-05:00","files":[name+".mp4"],"caption":cap,"approved":True})
        print("made",name,flush=True)
    json.dump(q,open("queue.json","w"),indent=2,ensure_ascii=False); open("queue.json","a").write("\n")
if __name__=="__main__": main(sys.argv[1])
