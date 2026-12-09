#!/usr/bin/env python3
"""Plan It lesson reels. Writes preview specs (NOT queued): reels/pending/preview-lesson-<slug>.json -> previews/lesson-<slug>.mp4
FAA wording is copied from the current handbooks (PHAK 25C 2023, Aviation Weather Handbook 28A 2024). No em or en dashes."""
import json, os, sys
VJ=json.load(open("reels/voice.json"))
PHAK="Pilot’s Handbook of Aeronautical Knowledge, FAA-H-8083-25C (2023)"
AWH="Aviation Weather Handbook, FAA-H-8083-28A (2024)"
END=lambda: {"kind":"end","text":"Plan it.\nCheck it.\nFly it.","sub":"Free to start","fine":"Study aid only. Train with your CFI. Verify with your POH, charts and an official briefing.","dur":3.5,"say":"[warm, helpful] Plan it. Check it. Fly it. It's free to start at easy nav log dot com."}
LESSONS={
"eta":[
 {"kind":"quiz","text":"Next checkpoint: 27 miles. Groundspeed: 90 knots. When do you cross it?","art":"timeline","a":["Last checkpoint","1:00","Next checkpoint","?","27 NM at 90 kt","Distance ÷ groundspeed"],"dur":3.5,"say":"[question] Your next checkpoint is 27 miles ahead, and you're doing 90 knots over the ground. When do you cross it?"},
 {"kind":"faa","quote":"To find the time (T) in flight, divide the distance (D) by the GS.","cite":PHAK+", Chapter 16, Basic Calculations","dur":3,"say":"The handbook gives you the formula. Time is distance divided by groundspeed."},
 {"kind":"text","text":"27 ÷ 90 = 0.3 hour","sub":"0.3 × 60 = 18 minutes","dur":3,"say":"[pause] 27 divided by 90 is point three of an hour. Multiply by 60, and that's 18 minutes."},
 {"kind":"answer","text":"18 minutes","sub":"Passed the last one at 1:00? You cross this one at 1:18.","dur":3,"say":"So if you passed the last checkpoint at one o'clock, you cross this one at one eighteen. Write it on your navlog before you go."},
 END()],
"variation":[
 {"kind":"quiz","text":"True course 090. Variation 10° west. What’s your magnetic course?","art":"compass","a":[10,"TC 090°"],"dur":3.5,"say":"[question] Your true course is oh nine oh, and the variation is ten degrees west. What's your magnetic course?"},
 {"kind":"fig","img":"reels/figs/phak-16-9-isogonic.png","cite":"PHAK, Figure 16-9. Isogonic lines connect points of equal variation.","sub":"Find your route on the chart","dur":3.5,"say":"Variation comes from the isogonic lines on your chart. Find the one nearest your route, and read the number."},
 {"kind":"fig","img":"reels/figs/phak-16-10-variation.png","cite":"PHAK, Figure 16-10. Effect of variation on the compass.","dur":3.5,"say":"East variation puts magnetic north to the east of true north. West variation puts it to the west."},
 {"kind":"faa","quote":"Remember, if variation is west, add; if east, subtract.","cite":PHAK+", Chapter 16, Variation","sub":"East is least, west is best.","dur":3,"say":"The handbook's memory aid is east is least, west is best. This is west variation, so you add."},
 {"kind":"text","text":"090° + 10° = 100°","sub":"West variation: add","dur":3,"say":"[pause] Oh nine oh plus ten is one hundred degrees magnetic."},
 {"kind":"answer","text":"100° magnetic","sub":"10° east instead? Subtract: 080°.","dur":3,"say":"If it were ten degrees east, you'd subtract and get oh eight oh. And read the variation off your chart, because it changes by place."},
 END()],
"windsaloft":[
 {"kind":"quiz","text":"Winds aloft at 6,000 feet reads 1709+06. Which way, and how strong?","art":"code","a":["6,000 FT","17","09","+06"],"dur":3.5,"say":"[question] The winds aloft forecast says one seven zero nine, plus zero six, at six thousand feet. Where's the wind coming from, and how strong is it?"},
 {"kind":"fig","img":"reels/figs/awh-27-1-winds.png","cite":"Aviation Weather Handbook, Figure 27-1. FB Wind and Temperature Aloft display.","sub":"Barbs show direction and speed","dur":3.5,"say":"Here's how the forecast looks on the Aviation Weather Center's map. But your navlog needs the numbers, so let's decode them."},
 {"kind":"faa","quote":"Wind direction is indicated in tens of degrees (two digits) with reference to true north and wind speed is given in knots (two digits).","cite":AWH+", Section 27.2.1.1.1","dur":3.5,"say":"The first two digits are the direction in tens of degrees, true north. The next two are the speed in knots."},
 {"kind":"quiz","tag":"DECODE IT","text":"","art":"code","a":["6,000 FT","17","09","+06"],"reveal":["170° true","9 knots","+6 °C"],"dur":3,"say":"[pause] Seventeen is one seventy degrees. Zero nine is nine knots. And plus zero six is six degrees Celsius."},
 {"kind":"answer","text":"170° at 9 kt","sub":"9900 means light and variable, under 5 knots.","dur":3.5,"say":"So the wind is from one seventy degrees at nine knots. And if you ever see nine nine zero zero, that just means light and variable."},
 END()]}
os.makedirs("reels/pending",exist_ok=True)
for slug,scenes in LESSONS.items():
    for s in scenes:
        t=json.dumps(s,ensure_ascii=False); assert "—" not in t and "–" not in t, slug
        assert s.get("say"),slug
    json.dump({"voice":VJ["voice"],"style":VJ.get("style","bright"),"seed":hash(slug)%50+1,"scenes":scenes,"out":f"previews/lesson-{slug}.mp4"},open(f"reels/pending/preview-lesson-{slug}.json","w"),indent=1,ensure_ascii=False)
    print("wrote",slug)
