# Running this pack for another workshop (forking)

The pack has two layers:

- **Engine** (same everywhere): `RULES.md`, the skills in `.claude/skills/` (mirrored to `.agents/skills/` for Codex), `samples/`, `.mcp.json`, `.codex/config.toml`, `.claude/settings.json`. Change these only to improve the product for every workshop, then rerun `python3 scripts/build-codex.py`.
- **Workshop settings** (one file): `event.md`. Host, date, language, goal, `start_mode`, default stack, sign-up links, trials and codes, who helps. Nothing else in the engine names a workshop; the front (guide, deck, organiser note) and `event.md` itself are built from `kit/cohorts/<slug>.yaml` (kit/README.md).

## Make a fork

1. Copy the closest file in `forks/` (today `tashkent.md` for an in-person workshop, `abu-dhabi-2026-12.md` for an online one, `cairo-2026-12.md` (or `yerevan-2026-12.md`) for one over two days) to `forks/<place>-<yyyy-mm>.md` and edit it. Leave a value as `<...>` when you don't know it yet: setup asks the attendee instead of guessing. Codes and promo links never go in this public repo: they are shown to attendees on the access card, so put them there and point the field to it.
2. Copy it over `event.md`.
3. Run `python3 scripts/build-codex.py --check` (it should say up to date).
4. Run safe mode once in Claude Code and once in Codex, and compare with `samples/README.md`.
5. Tag the commit (`git tag fork-<place>-<yyyy-mm>`) and share the ZIP of that tag.

## What usually changes per workshop

| Setting | Example |
|---|---|
| `start_mode` | `safe` for beginners (no accounts on arrival), `live` when attendees set up tools beforehand |
| `default_crm` | `none` (bring your own), `hubspot-demo` when a partner gives portals |
| `clay_signup_url`, `clay_credits` | the partner's promo link |
| `date`, `session_start`, `session_end`, `timezone` | the workshop day, hours and time zone (for an online session, the zone attendees are told) (on that day the skill reads the time to hand over files before the end; the demo runs only when asked) |
| `lemlist_trial`, `lemlist_trial_code` | trial rules or a partner code |
| `language` | the language the assistant talks to attendees in |
| `goal` | what counts as done today (the skill still runs every campaign step it has time for) |
| `session_2` (optional) | a second session on another day: `session_2: <YYYY-MM-DD>, <HH:MM>-<HH:MM>, launch`. Day 1 (`date`, `session_start`, `session_end`) builds the paused campaign and hands over the files with tonight's homework; the `launch` day resumes from those files, runs the final checks, and the founder presses Launch in lemlist themselves (the assistant still never launches or sends). Leave it out for a one-session workshop. See gtm-start, "Two-session events" |
| `progress_checkin` | `none` (or no line), or the host's check-in form link `https://tally.so/r/<id>` (only that host is accepted): at five gates (setup, ICP, lead list, paused, launched) and when someone is stuck, attendees get an optional one-tap link that tells the host where their startup is; the host's dashboard reads the form. One form serves every cohort (the cohort is sent from `fork`). See `.claude/skills/gtm-start/references/progress-checkin.md` |
| `ab_test` (optional) | one variable the whole room tests on the `launch` day: `ab_test: <step> · A: <version A> · B: <version B>` (for example `M1 · A: ends with a question · B: ends with an insight`). The host splits the room into groups A and B; group B switches that one step to B (`go, use B`) on their paused campaign before the click; everyone reads their own arm at `day 7 review`, and the room comparison is the host's. Leave it out for no shared experiment. See gtm-start `references/use-cases/launch-and-learn.md` |

The guide (access card), the deck with the replayed demo, the organiser note and `event.md` itself are built from one cohort file: copy `kit/cohorts/madrid.yaml`, change what differs, and run `scripts/build-kit.py` (see `kit/README.md`). With `--write-event-md` it writes `event.md` and `forks/<slug>.md` for you, so steps 1 and 2 below become one command. Codes and the real demo data stay in the private folder.

## Publish the claude.ai ZIP

After `event.md` is set for the fork and merged to main: Actions > "Release claude.ai ZIP" > Run workflow, tag `<fork>` (for example `tashkent-2026-11`). The attendee link is `https://github.com/<owner>/<repo>/releases/download/<fork>/gtm-start.zip`. Promo codes stay on the access card: the build refuses to package one.
