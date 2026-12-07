# Live outreach tracker (host side)

Real-time view of every lead stage, for every startup and campaign in a cohort, plus a day+7 review with a winner. Teams connect with the `outreach-tracking` skill, offered right after their paused campaign is created (or "track my campaign" later), which registers one lemlist webhook for that campaign pointing here. Off by default: nothing happens unless `event.md` sets `tracking_hook_url`.

```
team's lemlist ──webhook──> lemlist-hook (Supabase edge function) ──> Postgres (counts, companies, stages)
                                                                          │
host's claude.ai artifact (dashboard/index.html) <──Supabase connector────┘  execute_sql: tracking_snapshot(fork)
```

## What is stored, and what is not

- Stored: event type and time, campaign id and name, the lead's company name, a hashed lead key (md5 of team and lemlist lead id), its furthest stage and flags (not interested, opted out, bounced).
- Never stored: emails, names, phone numbers, LinkedIn URLs, message subjects or text. The edge function keeps an allowlist of fields (`functions/lemlist-hook/pick.ts`) and drops the raw body before anything is written or logged.
- Deleted on `purge_at` by `purge_due_cohorts()` (run it daily with pg_cron, or by hand). The cohort row stays, marked purged, with only its dates and code hash, so hooks a team forgot to remove get 410 and lemlist switches them off.
- The tracking code is shared by the cohort and sits in each team's lemlist webhook URL, so treat it as low-value: it only lets someone add events under their own lemlist team. Use a new code per cohort.
- The tables have row level security on and no policies, and the public API keys have no rights on them. Only the edge function (service role) writes, and only the project owner reads, through the Supabase connector.

## Stages

A lead counts at its furthest stage and never goes back: added, in sequence, contacted, opened, engaged (clicked, LinkedIn accepted), replied, interested. Not interested, opted out and bounced are flags on top. lemlist sends no event for a booked meeting, so meetings are not tracked here.

## Day+7 review

The review counts each startup's first 7 days from its own first send (`review_days` on the cohort), so a team that launched late is not penalised. Points per lead: contacted 1 (only the first 25 leads count, so a bigger list does not beat better targeting), replied 5, interested 15. LinkedIn accepts are shown but not scored, so email-only teams compete on the same terms. Ties go to the higher interested rate, then the higher reply rate. The dashboard's "Day+7 review" tab shows the leaderboard, the winner and a summary to paste. The top 3 stay provisional until the host checks their lemlist on screen: the hook code is shared with the team, so the webhook proves which lemlist account sent an event, not that the lead is real.

## Reuse for every location

Everything is set up once: one Supabase project, one webhook receiver, one dashboard artifact (keep its link). A new location is a new cohort, never a new tracker:
1. One cohort row (step 3 below) with that workshop's `fork`, dates and a new tracking code.
2. `tracking_hook_url` in the cohort's event.md (the workshop kit, `scripts/build-kit.py`, writes it from the cohort file) and the code on its access card (kept in the kit's private secrets).
3. A day before the workshop, open the dashboard so a free-tier project that paused is awake.
The dashboard's cohort picker switches between workshops; cohorts never mix, and each is deleted on its own `purge_at`. Founders are offered the tracker right after their paused campaign is created (gtm-start campaign step 7, its own `go, track`), so launch day needs no extra step. Cohort names (`fork`) use lowercase letters, digits and dashes only.

## Set up (steps 1, 2 and 5 once; steps 3 and 4 per cohort)

1. Supabase project (once): a new project in an EU region, used only for this tracker. Run `supabase/schema.sql` in its SQL editor (or `apply_migration` through the Supabase connector).
2. Edge function (once): deploy `supabase/functions/lemlist-hook` with JWT verification off (lemlist cannot send a token): `supabase functions deploy lemlist-hook --no-verify-jwt`. It uses the project's built-in `SUPABASE_URL` and secret key (`SUPABASE_SECRET_KEYS`, or the legacy `SUPABASE_SERVICE_ROLE_KEY`).
3. Cohort row: pick a tracking code (10+ random characters) and insert, with `fork` equal to `event.md`'s `fork`:
   ```sql
   insert into cohorts (fork, code_hash, opens_at, closes_at, purge_at)
   values ('<fork>', encode(sha256(convert_to('<code>','UTF8')),'hex'),
           '<first session day>', '<last launch day + review_days + 1>', '<that + 30 days>');
   ```
   `closes_at` must leave every team its full window: the latest day a team may launch, plus `review_days`, plus one. Announce the winner once every launched team shows "day+7 reached" on the review tab.
4. `event.md`: set `tracking_hook_url: https://<project ref>.supabase.co/functions/v1/lemlist-hook`. The code goes on the access card only, never in the repo (it is public).
5. Dashboard: `python3 tracking/dashboard/build.py --project <project ref> --logos <plugify-it logo_data_uris.json>` writes `out/tracker.html`. Publish it as an artifact with `capabilities: {mcp: {servers: [{server: "Supabase", tools: ["execute_sql"]}]}}`. It reads through the viewer's own Supabase connector, so only someone signed in to the project's Supabase account sees live data; anyone else sees a notice. Prospect company names are hidden until the host presses Show companies, so a projected screen never shows one startup's targets to the room. Keep the artifact private: it holds an `execute_sql` grant. Publish it once and keep the link: new cohorts appear in its picker without republishing.

Before the first cohort: register one test webhook from your own lemlist to a `[DEMO]` cohort and send one test email to yourself, to confirm the query string reaches the function and the payload field names match `pick.ts` (lemlist documents the hook, not the event body).

Free-tier Supabase projects pause after about a week of low activity, and a paused project would make lemlist switch off every team's hook. Open the dashboard or run a query in the days before a cohort, or use a paid project for the cohort's weeks.

After `closes_at` the hook answers 410, so lemlist switches the teams' webhooks off by itself. Teams can also say "stop tracking".

## Hook health

The "Hook health" tab lists each startup's last event (amber when silent for 24 hours) and refused events: `bad_code` (wrong code in the hook, counted under one row), `bad_team` (no usable website), `full` (150 teams). The code is shared by the cohort, so a team is its website plus its lemlist team id: if a second lemlist account sends events for the same website, it gets its own row flagged "2 lemlist teams, same website" and can neither block nor inflate the real one. Hide the wrong row with `update teams set hidden = true where id = ...`. The hook answers 200 to everything else, so a bad event never puts a team's hook at risk (lemlist switches a webhook off on 404, 410 or an address that does not resolve).

## Tests (offline, no Supabase, no lemlist)

```
npm i @electric-sql/pglite            # anywhere
SNAPSHOT_OUT=/tmp/snap.json PGLITE=<path>/node_modules/@electric-sql/pglite/dist/index.js \
  node --experimental-strip-types tracking/test/run.mjs     # schema, ingest, privacy, purge
SNAPSHOT=/tmp/snap.json node tracking/test/dashboard.mjs     # dashboard in Chromium with a fake connector (needs Playwright)
```
