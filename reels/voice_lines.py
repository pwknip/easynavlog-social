"""Spoken lines per reel, one per scene, in order. Spell the brand 'easy nav log' so the voice says it right.
Only claims from reels/CLAIMS.md. No dashes."""
END="Plan it. Check it. Fly it. It's free to start at easy nav log dot com."
ASK="Not yours? Send it, and we build layouts for classes that ask."
VOICE={
"checkpoints":["Checkpoints you can actually spot out the window.","Highway crossings, towns, lakes, and small airports.","Tap Suggest, and they're laid out along your course.",END],
"airspace":["What are you flying through? Look at it before you fly it.","Class B, C and D, restricted areas and MOAs, along your route.","Stay under a shelf, or route around it. Advisory only. You are the pilot in command.","Plan it. Check it. Fly it. Easy nav log dot com."],
"windtriangle":["Show your work. Every leg, in E six B order.","True course, wind, correction, headings.","Then print it on your form.","Check it by hand. Then stop copying it by hand. Easy nav log dot com."],
"weather":["Weather for when you are going, not just right now.","METARs and TAFs, matched to your ETAs.","Then check what you will fly through.","Plan it. Check it. Fly it. And always get an official briefing."],
"no-account":["Still filling out your navlog by hand? Here is a faster way.","Type a route. Pick your airplane.","Tap Suggest. Checkpoints you can see.","See your flight against the airspace.","Every leg worked like an E six B.",END],
"told":["Worked on your airplane's own charts, not a template with blanks.","Takeoff and landing distances.","Weight and balance, with a warning.","Do the math. Check the math. It warns when a weight cannot apply."],
"four-forms":["Every school has its own navlog. Same flight, different form.","Standard, Kalamazoo, Melbourne, Farmingdale.","Send us your form, and we build the layout."],
"kalamazoo":["Is this your school's navlog? The Kalamazoo layout.","Filled in, in the form's own order.",ASK],
"melbourne":["Is this your school's navlog? The Melbourne layout.","Same flight, different columns.",ASK],
"farmingdale":["Is this your school's navlog? The Farmingdale layout.","Your program's form, filled in.",ASK],
"dubuque":["Is this your school's navlog? The Dubuque layout.","Risk assessment, fuel and weight and balance blocks included.",ASK],
"standard":["The free one. Standard navlogs cost nothing.","Free on every flight.",END],
"checkpoints-2":["Pilotage, made easier. Pick checkpoints you can see.","Drag them. Star the ones you use.","Then work every leg.",END],
"layouts-ask":["Which navlog does your program use? Tell us in the comments.","We add layouts as students send them in.","Send us your form. Direct message a photo of the blank sheet."],
}

# Audio tags for eleven_v4 (delivery direction). Hook gets [thoughtful] or [question], the middle breathes, the sign-off is [happy, helpful].
def _tag():
    for slug,lines in VOICE.items():
        for i,l in enumerate(lines):
            if l.startswith("["): continue
            last=i==len(lines)-1
            if last: lines[i]="[happy, helpful] "+l
            elif i==0: lines[i]=("[question] " if "?" in l.split(".")[0] else "[thoughtful] ")+l
            elif i==2: lines[i]="[pause] "+l
_tag()
