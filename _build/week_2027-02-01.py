"""Writes _build/posts-2027-02-01.json and posts/<date>_<slug>_caption.md for T-64..T-66; asserts every caption <= 480 chars."""
import json, pathlib
ROOT = pathlib.Path(__file__).parent.parent
CTA = "⬇️ Free download / use online:\nsimplyrendered.github.io/smart-tools/{slug}\n(tap the link in our bio → {no})"
RCTA = "⬇️ simplyrendered.github.io/smart-tools/{slug}\n(link in bio → {no})\nFollow for a new free architecture tool every Mon, Wed & Fri."
P = [
 dict(date="2027-02-01", slug="truss-lengths", no="T-64", name="Roof Truss Lengths",
  hook="Is the rafter just half the span?", emoji="🏠",
  sub="Free Roof Truss Lengths tool. True length and angle of every rafter, tie and web.",
  what="Enter the span and pitch and pick the truss. It gives the true length and angle of every member and the stock to order.",
  ticks=["King post, W, Howe and Pratt","Live truss elevation","Cutting schedule and stock lengths"],
  q="Which truss do you detail most? 👇", save="Save this for your next roof framing plan.",
  list=["True length of every member","Angle for each cut","Total timber per truss","Stock lengths and offcut"],
  steps=["Enter span and pitch","Pick the truss pattern","Set trusses and stock length","Read the cutting schedule"],
  shot2=("Cutting schedule","Every member, ready to cut","truss-lengths_data.png"),
  tags="#trusses #rooftruss #finktruss #howetruss #prattruss #kingpost #roofframing #timberframe #roofdesign #structuraldesign #architecture #architect #architecturestudent #architecturetools #freetools #smarttoolseveryweek",
  alt=["Roof truss elevation with every member length marked","Full screenshot of the Roof Truss Lengths tool","Feature list","Cutting schedule table with member lengths, angles and quantities","Four steps to use the tool","Tool running on a phone","Follow @smart_tools_every_week, link in bio"],
  reel="Rafter = half the span? ❌\nFor an 8 m span at 25° that says 4.00 m. The true rafter is 4.41 m ✅\nRoof Truss Lengths gives every rafter, tie and web, plus stock lengths. Free, no sign-up, works offline."),
 dict(date="2027-02-03", slug="combined-footing", no="T-65", name="Combined Footing Sizing",
  hook="Where does a two-column footing go?", emoji="🏗️",
  sub="Free Combined Footing Sizing tool. Length, width, shear and moment for two columns.",
  what="Enter two column loads, the spacing and the bearing capacity. It places the footing for even pressure.",
  ticks=["Load resultant at the centroid","Even soil pressure checked","Shear and moment diagrams"],
  q="Combined or isolated footings on your site? 👇", save="Save this for your next foundation plan.",
  list=["Footing length and width","Even pressure, not a guess","Shear and moment diagrams","Centred vs correct placement"],
  steps=["Enter the two column loads","Set spacing and column sizes","Enter safe bearing capacity","Read length, width and moment"],
  shot2=("Compare","Centred vs placed on the load","combined-footing_data.png"),
  tags="#combinedfooting #foundationdesign #footing #structuralengineering #civilengineering #soilbearing #shearforce #bendingmoment #reinforcedconcrete #sitework #architecture #architect #architecturestudent #architecturetools #freetools #smarttoolseveryweek",
  alt=["Footing section with soil pressure, shear and moment diagrams","Full screenshot of the Combined Footing Sizing tool","Feature list","Table comparing a correctly placed footing with one centred on the columns","Four steps to use the tool","Tool running on a phone","Follow @smart_tools_every_week, link in bio"],
  reel="Centre the footing on the columns? ❌\nWith 600 and 900 kN it puts 216 kN/m² on one end. Placed on the load resultant: an even 148 ✅\nCombined Footing Sizing gives length, width, shear and moment. Free, no sign-up, works offline."),
 dict(date="2027-02-05", slug="ellipse-setout", no="T-66", name="Ellipse Setting-out",
  hook="Is an oval's perimeter really π × (a + b)?", emoji="⭕",
  sub="Free Ellipse Setting-out tool. Pins, string, trammel marks, ordinates and true perimeter.",
  what="Enter the long and short axes. It gives pin spacing, string length, trammel marks, ordinates and the true perimeter.",
  ticks=["Live string and pencil","Ordinates from the centre line","Four-arc oval gap shown"],
  q="String, trammel or ordinates on site? 👇", save="Save this for your next oval layout.",
  list=["Pin spacing and string loop","Trammel marks","Ordinates for site marking","True perimeter, four ways"],
  steps=["Enter long and short axes","Set the ordinate spacing","Slide the pencil to see the string","Read pins, string and ordinates"],
  shot2=("Ordinates","Every offset for site marking","ellipse-setout_data.png"),
  tags="#ellipse #settingout #sitesetting #ovalroom #pergoladesign #landscapearchitecture #geometry #constructiondetails #layout #curveddesign #architecture #architect #architecturestudent #architecturetools #freetools #smarttoolseveryweek",
  alt=["Ellipse with foci, string, ordinates and a dashed four-arc oval","Full screenshot of the Ellipse Setting-out tool","Feature list","Table of ordinates with true and four-arc heights","Four steps to use the tool","Tool running on a phone","Follow @smart_tools_every_week, link in bio"],
  reel="Oval perimeter = π(a + b)? ❌\nFor an 8 × 3 m oval that says 17.28 m. The true perimeter is 18.18 m ✅\nEllipse Setting-out gives pins, string, trammel marks and ordinates. Free, no sign-up, works offline."),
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
(ROOT/'_build'/'posts-2027-02-01.json').write_text(json.dumps(posts, ensure_ascii=False, indent=1))
