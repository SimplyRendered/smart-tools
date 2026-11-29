"""Writes _build/posts-2027-01-18.json and posts/<date>_<slug>_caption.md for T-58..T-60; asserts every caption <= 480 chars."""
import json, pathlib
ROOT = pathlib.Path(__file__).parent.parent
CTA = "⬇️ Free download / use online:\nsimplyrendered.github.io/smart-tools/{slug}\n(tap the link in our bio → {no})"
RCTA = "⬇️ simplyrendered.github.io/smart-tools/{slug}\n(link in bio → {no})\nFollow for a new free architecture tool every Mon, Wed & Fri."
P = [
 dict(date="2027-01-18", slug="glass-weight", no="T-58", name="Glass Pane Weight",
  hook="Can two people really carry that glass?", emoji="🪟",
  sub="Free Glass Pane Weight tool. Weight per pane, kg/m² and the crew or suction cups to lift it.",
  what="Enter size and build-up: single, laminated or double glazed. Get kg per pane and the crew to lift it.",
  ticks=["2.5 kg per m² per mm of glass","Laminated, DGU and triple","Editable lift limit per person"],
  q="Biggest pane on your current job? 👇", save="Save this for your next glazing schedule.",
  list=["Weight of every pane","kg/m² for any build-up","People and suction cups needed","Total weight for the order"],
  steps=["Enter the pane size","Pick the build-up","Set the lift limit","Read weight and crew"],
  shot2=("Compare","Same pane in 11 kinds of glass","glass-weight_data.png"),
  tags="#glass #glazing #doubleglazing #facadedesign #curtainwall #windows #glassinstallation #sitesafety #construction #architecture #architect #architecturestudent #architecturetools #freetools #smarttoolseveryweek",
  alt=["Glass pane elevation with five people needed to lift 108 kg","Full screenshot of the Glass Pane Weight tool","Feature list","Table of the same pane in 11 kinds of glass with weight, people and cups","Four steps to use the tool","Tool running on a phone","Follow @smart_tools_every_week, link in bio"],
  reel="Two people for a big window pane? ❌\nA 2.4 × 1.5 m double glazed unit weighs 108 kg. At 25 kg each that's 5 people ✅\nGlass Pane Weight gives kg per pane, people and suction cups. Free, no sign-up, works offline."),
 dict(date="2027-01-20", slug="polygon-setout", no="T-59", name="Polygon Setting-out",
  hook="Is the radius of an octagon the side length?", emoji="🛖",
  sub="Free Polygon Setting-out tool. Radius, across flats, mitre angle and corner coordinates.",
  what="Pick the sides and one size. Get the corner radius, beam mitre, area and site coordinates.",
  ticks=["Any polygon, 3 to 24 sides","Corner coordinates from a centre peg","Diagonal checks to tape on site"],
  q="Hexagon or octagon gazebo? 👇", save="Save this for your next pavilion.",
  list=["Radius to every corner","Across flats and corners","Beam mitre angle","Coordinates and diagonals"],
  steps=["Enter the number of sides","Give one size","Rotate the first corner","Peg out and check"],
  shot2=("On site","Coordinates from the centre peg","polygon-setout_data.png"),
  tags="#gazebo #pavilion #octagon #settingout #landscapearchitecture #geometry #pergola #timberframe #sitework #architecture #architect #architecturestudent #architecturetools #freetools #smarttoolseveryweek",
  alt=["Octagon setting-out plan with radius, inradius and numbered corners","Full screenshot of the Polygon Setting-out tool","Feature list","Table of corner coordinates measured from the centre peg","Four steps to use the tool","Tool running on a phone","Follow @smart_tools_every_week, link in bio"],
  reel="Radius = side length? ❌\nThat only works for a hexagon. An octagon with 3 m sides needs a 3.92 m radius to every corner ✅\nPolygon Setting-out gives radius, mitre angle and corner coordinates. Free, no sign-up, works offline."),
 dict(date="2027-01-22", slug="footing-volume", no="T-60", name="Sloped Footing Volume",
  hook="Do you average the ends of a sloped footing?", emoji="🏗️",
  sub="Free Sloped Footing Volume tool. Exact prismoidal volume, cement, sand and aggregate.",
  what="Enter base, top and depths. Get the exact concrete volume plus cement, sand and aggregate.",
  ticks=["Prismoidal formula, not the shortcut","Live 3D view and section","PCC bed and mix included"],
  q="Which mix do you take off for footings? 👇", save="Save this for your next estimate.",
  list=["Exact sloped volume","Shortcut error shown","Cement bags, sand, aggregate","PCC bed under the footing"],
  steps=["Enter the base size","Enter the top size","Set depths and count","Pick the mix"],
  shot2=("The working","Every formula, one footing","footing-volume_data.png"),
  tags="#footing #foundation #estimation #quantitysurvey #concrete #civilengineering #construction #costing #rcc #architecture #architect #architecturestudent #architecturetools #freetools #smarttoolseveryweek",
  alt=["3D view and section of a sloped footing with the mid-section marked","Full screenshot of the Sloped Footing Volume tool","Feature list","Table of the volume working for one footing","Four steps to use the tool","Tool running on a phone","Follow @smart_tools_every_week, link in bio"],
  reel="Average the two ends of a sloped footing? ❌\nFor a 2 × 2 m base and 0.5 × 0.5 m top that's 0.956 m³. The exact sloped part is 0.787 m³: the shortcut is 21% high ✅\nSloped Footing Volume gives volume and materials. Free, no sign-up, works offline."),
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
(ROOT/'_build'/'posts-2027-01-18.json').write_text(json.dumps(posts, ensure_ascii=False, indent=1))
