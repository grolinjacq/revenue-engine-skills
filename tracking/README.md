# Live outreach tracker (host side)

Real-time view of every lead stage, for every startup and campaign in a cohort, plus a day+7 review with a winner. Teams connect after they launch with the `outreach-tracking` skill ("track my campaign"), which registers one lemlist webhook pointing here. Off by default: nothing happens unless `event.md` sets `tracking_hook_url`.

```
team's lemlist ──webhook──> lemlist-hook (Supabase edge function) ──> Postgres (counts, companies, stages)
                                                                          │
host's claude.ai artifact (dashboard/index.html) <──Supabase connector────┘  execute_sql: tracking_snapshot(fork)
```

## What is stored, and what is not

- Stored: event type and time, campaign id and name, the lead's company name, a hashed lead key (md5 of team and lemlist lead id), its furthest stage and flags (not interested, opted out, bounced).
- Never stored: emails, names, phone numbers, LinkedIn URLs, message subjects or text. The edge function keeps an allowlist of fields (`functions/lemlist-hook/pick.ts`) and drops the raw body before anything is written or logged.
- Deleted on `purge_at` (`purge_due_cohorts()`), set per cohort.
- The tables have row level security on and no policies, and the public API keys have no rights on them. Only the edge function (service role) writes, and only the project owner reads, through the Supabase connector.

## Stages

A lead counts at its furthest stage and never goes back: added, in sequence, contacted, opened, engaged (clicked, LinkedIn accepted), replied, interested. Not interested, opted out and bounced are flags on top. lemlist sends no event for a booked meeting, so meetings are not tracked here.

## Day+7 review

The review counts each startup's first 7 days from its own first send (`review_days` on the cohort), so a team that launched late is not penalised. Points per lead: contacted 1 (capped at 200 leads), LinkedIn accepted 2, replied 5, interested 10. Ties go to the higher interested rate, then the higher reply rate. The dashboard's "Day+7 review" tab shows the leaderboard, the winner and a summary to paste. The top 3 stay provisional until the host checks their lemlist on screen: the hook code is shared with the team, so the webhook proves which lemlist account sent an event, not that the lead is real.

## Set up for a cohort (host, once per cohort)

1. Supabase project (once): a new project in an EU region, used only for this tracker. Run `supabase/schema.sql` in its SQL editor (or `apply_migration` through the Supabase connector).
2. Edge function (once): deploy `supabase/functions/lemlist-hook` with JWT verification off (lemlist cannot send a token): `supabase functions deploy lemlist-hook --no-verify-jwt`. It uses the project's built-in `SUPABASE_URL` and `SUPABASE_SERVICE_ROLE_KEY`.
3. Cohort row: pick a tracking code (10+ random characters) and insert, with `fork` equal to `event.md`'s `fork`:
   ```sql
   insert into cohorts (fork, code_hash, opens_at, closes_at, purge_at)
   values ('<fork>', encode(sha256(convert_to('<code>','UTF8')),'hex'),
           '<first session day>', '<review day + 1>', '<review day + 30>');
   ```
4. `event.md`: set `tracking_hook_url: https://<project ref>.supabase.co/functions/v1/lemlist-hook`. The code goes on the access card only, never in the repo (it is public).
5. Dashboard: `python3 tracking/dashboard/build.py --project <project ref> --fork <fork> --logos <plugify-it logo_data_uris.json>` writes `out/tracker.html`. Publish it as an artifact with `capabilities: {mcp: {servers: [{server: "Supabase", tools: ["execute_sql"]}]}}`. It reads through the viewer's own Supabase connector, so only someone signed in to the project's Supabase account sees live data; anyone else sees a notice. Keep one tracker artifact and republish it per cohort.

After `closes_at` the hook answers 410, so lemlist switches the teams' webhooks off by itself. Teams can also say "stop tracking".

## Hook health

The "Hook health" tab lists each startup's last event (amber when silent for 24 hours) and refused events: `bad_code` (wrong code in the hook), `team_mismatch` (a second lemlist team used a startup's address), `bad_team` (no usable website), `closed`. The hook answers 200 to everything else, because lemlist disables a webhook that fails.

## Tests (offline, no Supabase, no lemlist)

```
npm i @electric-sql/pglite            # anywhere
SNAPSHOT_OUT=/tmp/snap.json PGLITE=<path>/node_modules/@electric-sql/pglite/dist/index.js \
  node --experimental-strip-types tracking/test/run.mjs     # schema, ingest, privacy, purge
SNAPSHOT=/tmp/snap.json node tracking/test/dashboard.mjs     # dashboard in Chromium with a fake connector (needs Playwright)
```
