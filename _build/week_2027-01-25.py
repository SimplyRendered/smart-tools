"""Writes _build/posts-2027-01-25.json and posts/<date>_<slug>_caption.md for T-61..T-63; asserts every caption <= 480 chars."""
import json, pathlib
ROOT = pathlib.Path(__file__).parent.parent
CTA = "⬇️ Free download / use online:\nsimplyrendered.github.io/smart-tools/{slug}\n(tap the link in our bio → {no})"
RCTA = "⬇️ simplyrendered.github.io/smart-tools/{slug}\n(link in bio → {no})\nFollow for a new free architecture tool every Mon, Wed & Fri."
P = [
 dict(date="2027-01-25", slug="wardrobe-layout", no="T-61", name="Wardrobe Layout Planner",
  hook="Does a 2.4 m wardrobe really hang a long coat?", emoji="👗",
  sub="Free Wardrobe Layout Planner. Long and short hanging space, shelves and drawers, bay by bay.",
  what="Enter the size and your bays. It checks long and short hanging space, depth and rail length on a live elevation.",
  ticks=["Long and short hang checked","Elevation and side section","Editable ergonomic sizes"],
  q="How tall is your loft box? 👇", save="Save this for your next interior layout.",
  list=["Long and double-hang spaces checked","Shelf and drawer bays laid out","Rail length and garment count","Depth and rod-span checks"],
  steps=["Enter width, height and depth","Set the loft and plinth","Pick the bays you want","Read the checks"],
  shot2=("Bay by bay","Every bay checked against its need","wardrobe-layout_data.png"),
  tags="#wardrobedesign #wardrobe #closetdesign #interiordesign #modularwardrobe #bedroomdesign #interiordetailing #carpentry #loftstorage #architecture #architect #architecturestudent #architecturetools #freetools #smarttoolseveryweek",
  alt=["Front elevation of a wardrobe with long hang, double hang and drawer bays","Full screenshot of the Wardrobe Layout Planner","Feature list","Table of every bay with space, need and result","Four steps to use the tool","Tool running on a phone","Follow @smart_tools_every_week, link in bio"],
  reel="2.4 m wardrobe = 2.4 m hang? ❌\nAfter the plinth, a 450 mm loft and the shelves, a long hang gets 1764 mm. A long coat needs about 1880 ✅\nWardrobe Layout Planner checks every bay. Free, no sign-up, works offline."),
 dict(date="2027-01-27", slug="courtyard-sun", no="T-62", name="Courtyard Sun Penetration",
  hook="How much sun does your courtyard really get?", emoji="☀️",
  sub="Free Courtyard Sun Penetration tool. Sunlit floor by hour and month, for any city.",
  what="Enter the courtyard, wall height, city and date. It shows the sunlit floor hour by hour and month by month.",
  ticks=["Plan and section with shadow","Any city, any date","Every month compared"],
  q="Open court or closed in your plans? 👇", save="Save this for your next courtyard house.",
  list=["Sun altitude and bearing","Sunlit floor in plan and section","Hour by hour table","Month by month average"],
  steps=["Pick the city and date","Enter courtyard size","Set the wall height","Slide the time of day"],
  shot2=("Hour by hour","How much floor the sun reaches","courtyard-sun_data.png"),
  tags="#courtyard #courtyardhouse #passivedesign #sunpath #daylighting #sustainablearchitecture #indianarchitecture #chowk #solarstudy #architecture #architect #architecturestudent #architecturetools #freetools #smarttoolseveryweek",
  alt=["Courtyard plan with the sunlit floor in yellow and the section with the sun ray over the wall","Full screenshot of the Courtyard Sun Penetration tool","Feature list","Hour by hour table of sun altitude and sunlit floor","Four steps to use the tool","Tool running on a phone","Follow @smart_tools_every_week, link in bio"],
  reel="Open to the sky = full sun? ❌\nIn Delhi on 21 December at noon, 6 m walls round an 8 × 8 m courtyard leave 4% of the floor in sun. With 3 m walls it is 52% ✅\nCourtyard Sun Penetration shows it by hour and month. Free, no sign-up, works offline."),
 dict(date="2027-01-29", slug="mezzanine-headroom", no="T-63", name="Mezzanine & Loft Headroom",
  hook="Is half the height the right level for a mezzanine?", emoji="🪜",
  sub="Free Mezzanine & Loft Headroom tool. Headroom above and below, and the levels that work.",
  what="Enter the room height and floor build-up. It gives headroom below and above and the levels that pass.",
  ticks=["Section with people to scale","Range of levels that pass","Floor cover check"],
  q="What headroom do you design for? 👇", save="Save this for your next double-height room.",
  list=["Headroom below and above","Range of levels that work","Mezzanine cover of the floor","Every level in a table"],
  steps=["Enter the total height","Add slab and ceiling drops","Set the minimum headrooms","Move the level"],
  shot2=("Every level","Pass or fail at each height","mezzanine-headroom_data.png"),
  tags="#mezzanine #mezzaninefloor #loftdesign #doubleheight #headroom #interiorarchitecture #apartmentdesign #smallspaces #spaceplanning #architecture #architect #architecturestudent #architecturetools #freetools #smarttoolseveryweek",
  alt=["Section of a double-height room with a mezzanine, two people to scale and the headroom dimensions","Full screenshot of the Mezzanine and Loft Headroom tool","Feature list","Table of mezzanine levels with headroom below and above","Four steps to use the tool","Tool running on a phone","Follow @smart_tools_every_week, link in bio"],
  reel="Mezzanine at half the height? ❌\nIn a 4800 mm room that's 2400, and a 200 mm slab plus 100 mm ducts leave 2100 mm below. Levels 2500 to 2600 pass ✅\nMezzanine & Loft Headroom checks both floors. Free, no sign-up, works offline."),
]
posts = []
for p in P:
    cap = f"{p['hook']} {p['emoji']}\nNew free tool: {p['name']}.\n{p['what']}\n" + "\n".join("✅ "+t for t in p['ticks']) + "\n" + CTA.format(**p) + f"\n{p['q']}\n{p['save']}"
    rcap = p['reel'] + "\n" + RCTA.format(**p)
    assert len(cap) <= 480, (p['slug'], len(cap)); assert len(rcap) <= 480, (p['slug'], 'reel', len(rcap))
    k, t, img = p['shot2']
    posts.append(dict(date=p['date'], slug=p['slug'], no=p['no'], name=p['name'], slides=[
        dict(t="hook", title=p['hook'], sub=p['sub'], img=f"{p['slug']}_views.png"),
        dict(t="shot", kicker="The tool", title=f"{p['name']}, live", img=f"{p['slug']}_top.png"),
        dict(t="list", kicker="What it does", title="What you get", items=p['list']),
        dict(t="shot", kicker=k, title=t, img=img),
        dict(t="steps", kicker="How to use", title="Four steps", items=p['steps']),
        dict(t="phone", kicker="On site", title="Works on your phone and offline.", img=f"{p['slug']}_phone.png"),
        dict(t="cta")], caption=cap, hashtags=p['tags'], alt=p['alt']))
    md = (f"# {p['no']} {p['name']} — post {p['date']} (carousel), reel the next day\n\n## Carousel caption ({len(cap)} characters)\n\n```\n{cap}\n```\n\n"
          f"## First comment (hashtags)\n\n```\n{p['tags']}\n```\n\n## Reel caption ({len(rcap)} characters)\n\n```\n{rcap}\n```\n\n"
          f"## Reel first comment (hashtags)\n\n```\n{p['tags'].replace('#architecturestudent','#architecturereels')}\n```\n\n## Alt text per slide\n\n" + "\n".join(f"{i+1:02d}. {a}" for i, a in enumerate(p['alt'])) + "\n")
    (ROOT/'posts'/f"{p['date']}_{p['slug']}_caption.md").write_text(md)
    print(p['slug'], len(cap), len(rcap))
(ROOT/'_build'/'posts-2027-01-25.json').write_text(json.dumps(posts, ensure_ascii=False, indent=1))
