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
- 9:16, 5 to 25 seconds, uses only images in reel_assets/. Different hook and caption from reels already in the queue.
- Run `python3 reels/validate.py` before pushing. If it fails, fix it or do not push.
