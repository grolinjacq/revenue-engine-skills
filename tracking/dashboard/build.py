#!/usr/bin/env python3
"""Fill the tracker page for one cohort before publishing it as an artifact.

  python3 tracking/dashboard/build.py --project <supabase ref> [--fork <cohort shown first>] \
      [--logos <plugify-it assets/logo/logo_data_uris.json>] [--out out/tracker.html]

With no --project the page shows demo data. The project ref is not a secret (reads still need the
host's own Supabase connector), but keep the built file out of the repo: out/ is git-ignored.
"""
import argparse, json, pathlib, re

here = pathlib.Path(__file__).parent
ap = argparse.ArgumentParser()
ap.add_argument("--project", default="")
ap.add_argument("--fork", default="", help="cohort shown first; empty = most recent")
ap.add_argument("--logos")
ap.add_argument("--out", default="out/tracker.html")
a = ap.parse_args()
for name, v in (("project", a.project), ("fork", a.fork)):
    if v and not re.fullmatch(r"[a-z0-9-]{1,64}", v):
        raise SystemExit(f"--{name} must be lowercase letters, digits and dashes")

html = (here / "index.html").read_text()
html = html.replace('project_id: "",', f'project_id: "{a.project}",', 1)
html = re.sub(r'fork: "[^"]*",', f'fork: "{a.fork}",', html, count=1)
dark = light = ""
if a.logos:
    logos = json.loads(pathlib.Path(a.logos).read_text())["logos"]
    pick = lambda word: next(v for k, v in logos.items() if word in k)
    dark, light = pick("dark"), pick("light")
# No logo file: an empty src would show a broken image, so hide the logo instead.
html = html.replace('src="__LOGO_DARK__"', f'src="{dark}"' if dark else 'src="" hidden')
html = html.replace('src="__LOGO_LIGHT__"', f'src="{light}"' if light else 'src="" hidden')
out = pathlib.Path(a.out); out.parent.mkdir(parents=True, exist_ok=True); out.write_text(html)
print(f"wrote {out} (project {'set' if a.project else 'none: demo data'}, fork {a.fork})")
