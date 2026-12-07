# Workshop kit: one file per city

The workshop front (attendee guide and access card, slides with the replayed demo, the note to the local organiser, and the `event.md` the skills read) is built from **one cohort file**. A new city or cohort is a new file in `kit/cohorts/`, not edits across every asset.

```
kit/
  defaults.yaml          what every workshop shares (host, brand, offers wording, demo, engine lines)
  cohorts/<slug>.yaml    only what changes: city, dates, sessions, venue, partners, home market, links
  markets/<id>.yaml      market packs: home market (language hint, expansion ideas) or demo market
  demo/clausemate/       the demo script (rounds.json) and a FICTIONAL sample dataset
  templates/             guide.html, deck.html, deck-notes.json, event.md, host-message.md
scripts/build-kit.py     renders everything
```

## Private folder (never in this public repo)

Promo links and codes, the real demo run (real companies and people) and the host photo live in a private folder, passed as `--private` (or `$WORKSHOP_KIT_PRIVATE`):

```
<private>/secrets/<slug>.yaml      clay_signup_url, clay_code, lemlist_signup_url, lemlist_code, wifi (in person), links (guide, question board: the guide holds codes)
<private>/datasets/<dataset>/      run.yaml, companies.csv, people.csv  (a real Clay + lemlist run)
<private>/assets/                  host-photo.jpg, brand-logos.json
```

The script refuses to write a guide that holds codes inside this repo, and stops if `event.md` would contain one.

## New workshop in 4 steps

1. `cp kit/cohorts/madrid.yaml kit/cohorts/<city>-<yyyy-mm>.yaml` and change what differs: `slug`, `city`, `home_market`, `online`, `prework`, `venue`, `timezone`, `timezone_label`, `sessions` (one entry per day, each with its agenda), `event`, `contact`, `release.tag`, `engine` (event, host, goal, help). Leave unknowns as `<...>`.
2. Add `<private>/secrets/<slug>.yaml` (copy an existing one: the Clay and lemlist offers are the same for every cohort) and set `links.guide` there once the guide artifact exists.
3. Draft: `python3 scripts/build-kit.py kit/cohorts/<slug>.yaml --private <private> --out <private>/out/<slug> --draft`. Unknown values show as `<...>` or `⟪missing⟫`; `build-report.md` lists them.
4. Final: the same command without `--draft` (it stops on any unknown value), plus `--write-event-md` to update `event.md` and `forks/<slug>.md`. Publish `guide.html` and `deck.html` as private artifacts, cut the release tag (FORKING.md), send `host-message.md`.

Two-day workshops: list both days under `sessions` (day 2 with `kind: launch`). The guide shows one timeline per day (with optional `notes_html` under each), and `event.md` gets a `session_2:` line.

## The demo

The deck replays a real run for the fictional seller Clausemate. The market (`demo.market`) and the dataset (`demo.dataset`) are independent of the city: by default (Geoffrey, 7 Dec 2026) every cohort replays the GCC run of 30 Nov 2026 (Clay workbook "Clausemate demo · GCC CFOs", lemlist draft "Clausemate · CFO · GCC"). Stats, rows, counts and the "yesterday / on 30 Nov" wording are computed from the dataset, so a new run only needs new CSVs and a `run.yaml`. Before each event, check the Clay tables and the lemlist draft still open (the build warns when the run is over 30 days old).

## Regression

Building `kit/cohorts/abu-dhabi-2026-12.yaml` with the private folder reproduces the published Abu Dhabi guide, deck and `forks/abu-dhabi-2026-12.md` byte for byte. Re-check this after any template change.
