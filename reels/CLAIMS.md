# Rules for automated reels (read before writing any reel)

Reels here post with no human review, so they may only say things that are already true on easynavlog.com
and that are already in this repo's posts. When unsure, leave it out.

## Allowed claims (from the site)
- Type a route, pick an airplane, get the navlog; works the wind triangle for every leg.
- Standard VFR and IFR navlogs are free, no account needed to try. School layouts are part of Pro, with a 14 day free trial.
- Layouts live: Melbourne, Kalamazoo, Farmingdale, Daytona, Lafayette, Dubuque, Grand Forks. Name them by CITY only. Never a school name, mascot or logo.
- Send a photo of your blank form and we will build the layout.
- Suggested VFR checkpoints: highway crossings, towns, lakes, small airports; drag them, star favourites; can route around airspace you choose to avoid.
- Airspace profile: Class B, C, D, restricted areas, MOAs, floors and ceilings. Advisory only; the pilot in command decides.
- Weather: METARs and TAFs matched to ETAs; convective SIGMETs, G-AIRMETs, PIREPs and TFRs on the map. Always get an official briefing.
- Weight and balance, takeoff and landing distances from the airplane's own charts; warns when a weight cannot apply.
- Best altitude comparison using winds aloft; top of climb and top of descent checkpoints; preferred IFR routes; saved aircraft, waypoints and flights; reverse route; share a flight by link.
- Built by a CFI.

## Never
- Em dashes or en dashes anywhere (captions, on-screen text). Use periods or commas.
- School names or logos, Florida Tech, Paragon, or anything from assets/fit-*, assets/fm-* in the site repo.
- Prices, discounts, or promises not listed above. No claims about accuracy, FAA approval, or replacing a briefing or instructor.
- Regulatory or technical lessons (these need a human read). Feature tours and layout posts only.
- Real people, other brands, copyrighted music, or footage not in reel_assets/.

## Every reel
- Ends with the end card (it carries the disclaimer: sample flight, a planning aid, verify with POH, charts and an official briefing).
- 9:16, about 15 to 40 seconds (the voice sets the length), uses only images in reel_assets/. Different hook and caption from reels already in the queue.
- Run `python3 reels/validate.py` before pushing. If it fails, fix it or do not push.

## Voiceover (every reel is voiced and has house music)
- Every scene in extra.json needs a `say` line. Spoken lines obey every rule above (same claims, no dashes, no school names, no prices).
- Write the way a friendly person talks: contractions, short sentences, no "okay so", no slang. Spell the brand "easy nav log" and the site "easy nav log dot com".
- Tags are allowed and expected, kept light: the hook line starts with [thoughtful] (or [question] for a question), the third line may start with [pause], the last line starts with [warm, helpful]. No other tags (no [excited], [laughs], [whispers], [shouting]).
- The last line is the sign-off, e.g. "Plan it. Check it. Fly it. It's free to start at easy nav log dot com."
- Do not run reel_maker or topup in a way that renders locally; topup only writes reels/pending/<id>.json and the queue entry. The render workflow (needs the ELEVENLABS_API_KEY secret) makes the mp4 a few minutes after the push.
- validate.py accepts a queued mp4 that does not exist yet only when its pending spec exists. After pushing, wait about 10 minutes, `git pull`, and check reels/render.log for OK (a FAIL line means fix and re-push).
- Voice settings live in reels/voice.json (Lyan, eleven_v4, stability 0.5, similarity 0.74). Do not change them.
- Pronunciation: spell tricky aviation words for the voice. METAR is written "MEE-tars" in spoken lines (the voice mispronounced "METARs"). Check other new jargon (MOAs, NOTAMs, TFRs) by listening before queueing.
