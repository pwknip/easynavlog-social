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

F=lambda img,cite,sub,say,dur=3.5:{"kind":"fig","img":"reels/figs/"+img,"cite":cite,"sub":sub,"dur":dur,"say":say}
LESSONS.update({
"windleft":[
 {"kind":"quiz","text":"The wind is from your left. Do you point left or right of your course?","art":"rows","a":[["Course","North"],["Wind","From the west, 25 kt"],["Airspeed","100 kt"]],"dur":3.5,"say":"[question] The wind is coming from your left. Do you point left or right of your course?"},
 F("phak-16-15-drift.png","PHAK, Figure 16-15. Effects of wind drift on maintaining desired course.","Heading is not track","Here's what the wind does. The nose points one way, but the airplane tracks another. Heading is where the nose points. Track is where you actually go."),
 {"kind":"faa","quote":"This is the wind correction angle (WCA) and is expressed in terms of degrees right or left of the TC.","cite":PHAK+", Chapter 16, Effect of Wind","dur":3.5,"say":"The handbook calls the correction the wind correction angle. You point the nose into the wind, so you hold it left."},
 {"kind":"text","text":"About 15° left","sub":"Groundspeed drops to about 97 kt","dur":3,"say":"[pause] With a hundred knots of airspeed and twenty five knots of wind, that's about fifteen degrees left. Your groundspeed drops to about ninety seven knots."},
 {"kind":"answer","text":"Left, into the wind","sub":"Your navlog works it out for every leg.","dur":3,"say":"So you point left, into the wind. Your navlog works this out for every leg, so you're not doing it by hand in the cockpit."},
 END()],
"descent":[
 {"kind":"quiz","text":"5,500 ft down to a 1,500 ft airport. Where do you start down?","art":"rows","a":[["Altitude to lose","4,000 ft"],["Descent rate","500 ft/min"],["Groundspeed","100 kt"]],"dur":3.5,"say":"[question] You're at fifty five hundred feet, the airport is at fifteen hundred, and you want to descend at five hundred feet a minute, doing a hundred knots over the ground. How far out do you start down?"},
 {"kind":"text","tag":"STEP 1","text":"4,000 ÷ 500 = 8 min","sub":"Time to lose the altitude","dur":3,"say":"Four thousand feet to lose, at five hundred a minute, takes eight minutes."},
 {"kind":"text","text":"8 min × 1.7 NM/min","sub":"100 kt is about 1.7 NM every minute","dur":3,"say":"[pause] A hundred knots is about one point seven miles a minute. Eight minutes of that is about thirteen miles."},
 {"kind":"text","text":"Check: 3 NM per 1,000 ft","sub":"4 × 3 = 12 NM. Rule of thumb, not an FAA rule.","dur":3.5,"say":"A quick check: three miles per thousand feet gives you twelve. It's a rule of thumb, not an FAA rule, but it tells you your math is close."},
 {"kind":"answer","text":"About 13 NM out","sub":"Write the top of descent on your navlog.","dur":3,"say":"So start down about thirteen miles out. Write the top of descent on your navlog."},
 END()],
"late":[
 {"kind":"quiz","text":"10 NM to the first checkpoint. Planned 6 min. You took 7. What now?","art":"rows","a":[["Leg 1","10 NM"],["Planned / actual","6 / 7 min"],["Remaining","40 NM"]],"dur":3.5,"say":"[question] The first checkpoint was ten miles out, and you planned six minutes. You hit it at seven. What now?"},
 F("phak-16-26-flightlog.png","PHAK, Figure 16-26. Pilot’s planning sheet and visual flight log.","Estimated vs actual","The handbook's flight log has a column for your estimated time and one for your actual time. That's how you catch this early."),
 {"kind":"faa","quote":"To find the GS, divide the distance flown by the time required.","cite":PHAK+", Chapter 16, Basic Calculations","dur":3.5,"say":"[pause] Then work out your real groundspeed. The handbook says divide the distance flown by the time required."},
 {"kind":"text","text":"10 ÷ 7 × 60 ≈ 86 kt","sub":"40 NM at 86 kt takes about 28 min, not 24","dur":3,"say":"Ten miles in seven minutes is about eighty six knots, not a hundred. So your remaining forty miles takes about twenty eight minutes, not the twenty four you planned."},
 {"kind":"answer","text":"Update your ETAs","sub":"And check your fuel against the new time.","dur":3,"say":"Update your ETAs, and check your fuel against the new time."},
 END()],
"fuel":[
 {"kind":"quiz","text":"2 h 10 min trip, 9 gal/hr, day VFR. Minimum legal fuel?","art":"rows","a":[["Trip time","2 h 10 min"],["Fuel burn","9 gal/hr"],["Conditions","Day VFR"]],"dur":3.5,"say":"[question] Your trip is two hours and ten minutes, you burn nine gallons an hour, and it's daytime VFR. What's the minimum fuel you can legally start with?"},
 {"kind":"faa","quote":"(1) During the day, to fly after that for at least 30 minutes; or (2) At night, to fly after that for at least 45 minutes.","cite":"14 CFR 91.151(a), Fuel requirements for flight in VFR conditions","dur":4,"say":"The rule says enough fuel to reach your first landing point, and then at least thirty minutes more by day, or forty five at night."},
 {"kind":"text","text":"2:10 + 0:30 = 2:40","sub":"2 h 40 min × 9 gal/hr = 24 gal","dur":3,"say":"[pause] Flight time plus the thirty minute day reserve is two hours forty minutes. At nine gallons an hour, that's twenty four gallons."},
 {"kind":"faa","quote":"you must plan for cruise flight as well as startup and taxi, and higher fuel burn during climb.","cite":PHAK+", Chapter 16, Fuel Consumption","dur":3.5,"say":"And the handbook reminds you to plan for startup, taxi, and the higher burn in the climb."},
 {"kind":"answer","text":"24 gallons","sub":"The legal minimum, not a plan.","dur":3,"say":"So twenty four gallons is the legal minimum. Most pilots plan well above it. Check your own airplane's numbers."},
 END()],
"deviation":[
 {"kind":"quiz","text":"Your magnetic heading is 060°. What do you steer on the compass?","dur":3.5,"say":"[question] Your magnetic heading is oh six oh. What heading do you actually steer on the compass?"},
 {"kind":"faa","quote":"The deviation is different for each aircraft, and it also may vary for different headings in the same aircraft.","cite":PHAK+", Chapter 16, Deviation","dur":3.5,"say":"The handbook says deviation is different for every airplane, and changes with heading. That's why there's a card."},
 F("phak-16-12-deviation-card.png","PHAK, Figure 16-12. Compass deviation card.","Find 60 on the top row","Here's a deviation card. The top row is the magnetic heading you want. The bottom row is what to steer by the compass."),
 {"kind":"text","text":"060° → steer 057°","sub":"Between entries? Interpolate.","dur":3,"say":"[pause] On this card, sixty magnetic means steer fifty seven. For headings between the entries, you estimate between them."},
 {"kind":"answer","text":"Steer 057°","sub":"Your airplane's card is different. Use yours.","dur":3,"say":"So you steer oh five seven. This card is only an example. Use the one in your airplane."},
 END()],
"haze":[
 {"kind":"quiz","text":"You picked one checkpoint, and it’s lost in haze. Now what?","dur":3,"say":"[question] You picked one checkpoint, and it's lost in haze. Now what?"},
 {"kind":"faa","quote":"Never place complete reliance on any single checkpoint. Choose ample checkpoints.","cite":PHAK+", Chapter 16, Pilotage","dur":3.5,"say":"[pause] That's why the handbook says never rely on a single checkpoint. Choose plenty."},
 F("phak-16-25-chart.png","PHAK, Figure 16-25. Sectional chart excerpt.","Several checkpoints along the line","Here's the handbook's example, with four checkpoints along the route. Pick things that stand out, like a lake, a highway crossing, or a shaded town, not a small circle that might be three houses."),
 {"kind":"faa","quote":"If possible, select features that make useful boundaries or brackets on each side of the course, such as highways, rivers, railroads, and mountains.","cite":PHAK+", Chapter 16, Pilotage","dur":4,"say":"And choose features on both sides of your route, so you know when you've drifted."},
 {"kind":"answer","text":"If one is missed, look for the next","sub":"Hold your heading.","dur":3.5,"say":"If you miss one, look for the next one, and hold your heading."},
 END()],
"order":[
 {"kind":"quiz","text":"True course, wind, variation, deviation. What order do you apply them?","dur":3.5,"say":"[question] True course, wind, variation, deviation. What order do you apply them in?"},
 F("phak-16-16-corrections.png","PHAK, Figure 16-16. Relationship between true, magnetic, and compass headings.","TH, then MH, then CH","[pause] Start with your true course. Correct for wind to get true heading. Then variation gives magnetic heading, and deviation gives compass heading."),
 {"kind":"faa","quote":"TC ± WCA = TH ± V = MH ± D = CH","cite":PHAK+", Chapter 16, flight planning example","dur":3.5,"say":"The handbook writes it as one line. True course, plus or minus wind correction, equals true heading. Plus or minus variation, equals magnetic heading. Plus or minus deviation, equals compass heading."},
 {"kind":"answer","text":"Wind, variation, deviation","sub":"TC → TH → MH → CH","dur":3,"say":"Wind first, then variation, then deviation. That's the order on every navlog."},
 END()],
})
AFH="Airplane Flying Handbook, FAA-H-8083-3C (2021)"
# descent: handbook imagery plus POH note
D=LESSONS["descent"]
D[1:4]=[
 {"kind":"text","text":"4,000 ÷ 500 = 8 min","sub":"8 min × 1.7 NM/min ≈ 13 NM","dur":3.5,"say":"Four thousand feet to lose, at five hundred a minute, takes eight minutes. [pause] A hundred knots is about one point seven miles a minute, so eight minutes is about thirteen miles."},
 {"kind":"text","text":"Check: 3 NM per 1,000 ft","sub":"4 × 3 = 12 NM. Rule of thumb, not an FAA rule.","dur":3.5,"say":"A quick check: three miles per thousand feet gives you twelve. It's a rule of thumb, not an FAA rule, but it tells you your math is close."}]
D[3:3]=[
 dict(pill="FROM A REAL POH",**F("poh-archer-5-25-descent.png","Piper PA-28-181 Archer II POH, Figure 5-25. Time, distance and fuel to descend.","Your POH has a chart like this","Your P O H often has a time, distance, and fuel chart for descent, like this one from the Archer. It gives you numbers for your own airplane, so use it if you have one.",4.5)),
 {"kind":"text","text":"Read it twice, subtract","sub":"POH example: 17 − 10.5 = 6.5 min, 40.5 − 25.5 = 15 mi, 1.7 − 1.0 = 0.7 gal","dur":4.5,"say":"You read it once at cruise altitude and once at the airport elevation, then subtract. In the Archer's own example, that works out to six and a half minutes, fifteen miles, and seven tenths of a gallon."}]
E=LESSONS["fuel"]
E[3:4]=[E[3],
 F("phak-11-25-climb-chart.png","PHAK, Figure 11-25. Fuel, time, and distance climb chart.","Your POH has a chart like this","Your P O H has a climb chart like this one, with fuel, time, and distance to your cruise altitude. Add that climb fuel to your plan.",4)]
T=LESSONS["eta"]
T[3:3]=[{"kind":"text","text":"Climbing first?","sub":"Take climb time and distance from your POH, then use cruise math.","dur":3.5,"say":"If you're climbing first, take the climb time and distance from your P O H, then use this math for the cruise."}]
os.makedirs("reels/pending",exist_ok=True)
for slug,scenes in LESSONS.items():
    if len(sys.argv)>1 and slug not in sys.argv[1:]: continue
    for s in scenes:
        t=json.dumps(s,ensure_ascii=False); assert "—" not in t and "–" not in t, slug
        assert s.get("say"),slug
    json.dump({"voice":VJ["voice"],"style":VJ.get("style","bright"),"seed":hash(slug)%50+1,"scenes":scenes,"out":f"previews/lesson-{slug}.mp4"},open(f"reels/pending/preview-lesson-{slug}.json","w"),indent=1,ensure_ascii=False)
    print("wrote",slug)
