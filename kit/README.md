# Workshop kit: one file per city

The workshop front (attendee guide and access card, slides with the replayed demo, the note to the local organiser, and the `event.md` the skills read) is built from **one cohort file**. A new city or cohort is a new file in `kit/cohorts/`, not edits across every asset.

```
kit/
  defaults.yaml          what every workshop shares (host, brand, offers wording, demo, engine lines)
  cohorts/<slug>.yaml    only what changes: city, dates, sessions, venue, partners, home market, links
  markets/<id>.yaml      market packs: home market (language hint, expansion ideas) or demo market
  demo/clausemate/       the demo script (rounds.json), the Day 2 replay of a made-up week of replies
                         (rounds-day2.json) and of the Part 3 profile check (rounds-part3.json),
                         both two-session formats only, and a FICTIONAL sample dataset
  templates/             guide.html, deck.html, deck-notes.json, event.md, host-message.md
scripts/build-kit.py     renders everything
```

## Private folder (never in this public repo)

Promo links and codes, the real demo run (real companies and people) and the host photo live in a private folder, passed as `--private` (or `$WORKSHOP_KIT_PRIVATE`):

```
<private>/secrets/<slug>.yaml      clay_signup_url, clay_code, lemlist_signup_url, lemlist_code, wifi (in person), links (guide, question board: the guide holds codes)
<private>/datasets/<dataset>/      run.yaml, companies.csv, people.csv  (a real Clay + lemlist run)
                                   people.csv `email` column: `yes` or blank, never the address (the build stops on an `@`). With at least one `yes` the deck demo shows the Clay work-email step; run.yaml `credits_spent_people` = what that step cost (set it, or the people tile repeats `credits_spent`, the company search). People with no email are shown as waiting in pending.csv, as the skill does, so the lemlist draft must hold only the people marked `yes`.
<private>/assets/                  host-photo.jpg, brand-logos.json
<private>/publish.yaml             the permanent artifact URLs every cohort republishes to (see "One set of artifacts")
```

Needs Python 3.9+ and `pip install pyyaml qrcode` (on Windows also `tzdata`). The script refuses any `--out` inside this repo (every output can hold codes or real demo people), and stops if `event.md` or `host-message.md` would contain a code, a promo link or a private link. A strict build checks every output first and writes nothing if anything is unknown or a required secret (codes, sign-up links, WiFi in person) is blank.

## One set of artifacts (Geoffrey, 7 Dec 2026)

Keep the portfolio lean: every cohort is published as a **new version of the same artifacts**, never as new ones. `<private>/publish.yaml` lists them; a strict build fills the guide link from it (and stops if the secrets file names another), and its report says which file goes to which URL. Draft and fictional-data builds are marked NOT FOR PUBLISHING. The guide URL (and so the deck's QR code) stays the same from one cohort to the next. Republish only after the previous cohort no longer needs its version.

## New workshop in 4 steps

With no cohort argument the script builds Madrid, the default.

1. `cp kit/cohorts/madrid.yaml kit/cohorts/<city>-<yyyy-mm>.yaml` and change what differs: `slug`, `city`, `home_market`, `online`, `prework`, `timezone`, `timezone_label`, `format` and `dates` (or your own `sessions`), optionally `venue` and `starts`, `event`, `contact`, `release.tag`, `engine` (event, host, goal, help), optionally `progress_checkin` (host check-in form) and `tracking_hook_url` (outreach tracking endpoint, once deployed; its tracking code stays in the secrets file). Leave unknowns as `<...>`. Times may be quoted or not.
2. Add `<private>/secrets/<slug>.yaml` (copy an existing one: the Clay and lemlist offers are the same for every cohort) and set `links.guide` there (the permanent guide URL from `publish.yaml`). Add `wifi` only if you want it on the guide.
3. Draft: `python3 scripts/build-kit.py kit/cohorts/<slug>.yaml --private <private> --out <private>/out/<slug> --draft`. Unknown values show as `<...>` or `⟪missing⟫`; `build-report.md` lists them. Without `--private` a draft uses the FICTIONAL sample dataset, labelled as such: never present that deck.
4. Final: the same command without `--draft`. It lists every unknown value at once and writes nothing until they are filled. Add `--write-event-md` to update `event.md` and `forks/<slug>.md` (review with `git diff`; undo with `git checkout -- event.md`). Cut the release tag first (FORKING.md: the guide's download link points to it), then republish `guide.html` and `deck.html` to the artifacts in `publish.yaml`, then send `host-message.md`. A tag is frozen: the ZIP is built from the tagged commit. Tag only after every skill and guide change for the cohort is on main; a change merged later needs a new tag (`<slug>-v2`), `release.tag` bumped in the cohort file, a strict rebuild and a republish of the guide.

Formats (Geoffrey, 7 Dec 2026): a cohort usually says `format: one-day` (the 75-minute sprint) or `format: two-day` (build, then launch) plus `dates: [...]`; the agendas live in `kit/formats/`. Start times (`starts: ["10:00", ...]`), `venue` and `wifi` are optional: without them the guide and deck show each day as "Day 1 · 90 min" with minute marks, there is no Where or WiFi row, and `event.md` leaves the times as `<...>` for the host (the engine never invents them). A cohort can still list its own `sessions` instead of a format.

Guide structure (Geoffrey, 14 Dec 2026): founders follow the chat, not the page. Start here and 1. Set up are the only numbered tabs. Set up step 1 is the skill (the ZIP, then `start here`). Steps 2 (Clay) and 3 (lemlist) hold the links and codes, folded shut with "Claude sends you here", because the skill walks founders through them at its Connect step. Then the session tabs, with no step number: Day 1 · Build and Day 2 · Launch (or How the workshop works). Everything to look up is one last tab, FAQ (Geoffrey, 16 Dec 2026: an FAQ spread over several tabs was strange): a search box, then folding questions in groups (The ZIP, Your first campaign, Your mailbox: send without burning it, After the session, Costs and tools). Old links to `#zip`, `#first`, `#more` and `#stack` still work: each opens its question in the FAQ. The mailbox group (burning a mailbox, outreach domain, SPF/DKIM/DMARC, lemwarm, daily limits) cites lemlist and Google help pages and changes no skill behaviour: the skill still checks the warm-up score at Launch step 1.

Two-day workshops: list both days under `sessions` (day 2 with `kind: launch`), or use `format: two-day`. The guide shows one timeline per day (with optional `notes_html` under each), the launch-day wording replaces "press Launch later" (mailbox and Launch on day 2), the deck gets an agenda slide for both days and a "tonight / tomorrow" close, and `event.md` gets a `session_2:` line. The two-day format also splits both outputs into Day 1 and Day 2: the guide gets a "Day 2 · Launch" tab (six launch steps) after "Day 1 · Build", and the deck gets the Day 2 slides after the close (open the deck at `#d2-cover` to start day 2). One-day builds get none of it. Day 2 is the "reply desk" design (Geoffrey, 7 Dec 2026; engine playbook `launch-and-learn.md`): final checks and one PRACTICE reply, a day-7 decision rule, the founder's own Launch click, the reply desk (replies reach you, a daily slot, booking link, reply library, where leads dropped), then `daily check` until `day 7 review`, then Part 3: the founder's LinkedIn profile check (engine playbook `profile-check.md`, 15 minutes, six slides from `#p3-cover` before the close, including the team slide `#p3-team` (team pass, real HappyRobot headlines as the example), with a Claude chat replay of the check on a made-up profile after `#p3-checks` (`kit/demo/<pack>/rounds-part3.json`, two-session formats only), and a Part 3 paragraph in the guide's Day 2 tab; the two-day and long-one-day agendas both give it the last 15 minutes); four backup theory slides follow the close. Optional cohort keys: `ab_test` (one line, the room test, shown on the decision-rule slide and in `event.md`) and `progress_checkin` (the host's one-tap check-in form at the setup, ICP, lead list, paused and launched gates; `none` = off). `format: long-one-day` runs the same two sessions on one date (`dates: [one date]`): copy says "after the break" instead of "tomorrow" and the days read "Session 1 / Session 2"; `event.md` gets a same-date `session_2`; a long-one-day cohort should also write its own `engine.event` and goal lines (the Yerevan ones name two dates). Two sessions on one date otherwise need `same_day: true` in the cohort. Agenda items may carry a `short:` label: the deck agenda slide shows it (the guide keeps the full label).

Agnostic by default (Geoffrey, 7 Dec 2026): published copy names no program, city, date or time. `show: {when: true, where: true}` in a cohort brings back the dates, times, city and venue (the Abu Dhabi regression cohort does). `event.md` still gets the real dates and times when known, because the engine needs them. Hands-on minutes come from day 1's agenda (guide: setup to stop; deck: start here to stop) unless set.

## The demo

The deck replays a real run for the fictional seller Clausemate. The market (`demo.market`) and the dataset (`demo.dataset`) are independent of the city: by default (Geoffrey, 7 Dec 2026) every cohort replays the GCC run of 30 Nov 2026 (Clay workbook "Clausemate demo · GCC CFOs", lemlist draft "Clausemate · CFO · GCC"). Stats, rows, counts and the run date (shown only when `show.when` is on) are computed from the dataset, so a new run only needs new CSVs and a `run.yaml`. The employee column of the v2 dataset holds Clay's size bands, and the "what they do" line is our summary (Clay files most of them as IT Services): the speaker notes say so. Before each event, open the Clay tables and the lemlist draft from the deck and check they still exist and match (the build warns when the run is over 30 days old). The deck notes take what is known about the real lemlist draft from `draft_note` in the dataset's `run.yaml`: keep it free of dates and names.

## Regression

Building `kit/cohorts/abu-dhabi-2026-12.yaml` with the private folder reproduces `forks/abu-dhabi-2026-12.md` byte for byte, and reproduced the published Abu Dhabi guide byte for byte until the 14 Dec 2026 guide restructure (ZIP first, grouped tab bar; one FAQ tab since 16 Dec), which changes the guide on purpose; since then compare the guide against that baseline only outside the Start here and Set up tabs and the tab bar. The deck differs only by the review fixes of 7 Dec 2026 (the LinkedIn QR label, "at most one person per company", "9 of 10 companies", "first name and surname initial"). Re-check after any template change against the baselines kept in the private folder (`<private>/regression/abu-dhabi/guide-ad.html` and `gtm-sprint-abu-dhabi-deck.html`; `event.md` compares with `forks/abu-dhabi-2026-12.md`).
