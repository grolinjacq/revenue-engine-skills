<!-- Written for gtm-start (Two-session events, the `launch` day, and the days after). In chat the assistant runs this itself; the user never pastes it. -->
Playbook · Launch and learn · 90 minutes in the room, then 10 minutes a day until day 7

## Launch and learn
The campaign is live (or about to be). This playbook turns it into calls booked and into lessons for the next campaign: one experiment the whole room shares, a drill that takes a reply all the way to a booked call, a look at where leads dropped, and a 10-minute daily loop up to a day-7 review.

Why it is built this way (facts, give them in one line when asked):
- Replies come fast when they come: about 64% within an hour of the send and 88.5% within 24 hours (Smartlead benchmark, 850M emails). So launching at the start of the session puts the first-hour window inside the room.
- One founder's 20 leads can never settle an A/B test (a reply-rate test needs about 1,000 sends per variant and 5 to 7 days). A room that tests the same single variable pools its sends; even then the result is a direction, not proof.

Rules for every part:
- Nothing is sent by you. Replies are drafted; the founder sends them from their own mailbox or lemlist's inbox. Launching, pausing a sending step, or sending is the founder's click.
- Practice data is labelled SAMPLE on every line and never written into `dnc.csv`, the CRM import, lemlist or any file but the practice file.
- Real opt-outs (no, stop, remove me, unsubscribe, bounce) follow RULES' Opt-outs at once, whatever part you are in.
- Reads of lemlist (replies, stats, leads) are read only. Every lemlist write waits for the go named below.

### Part 1 · The room's experiment (before the click, about 5 minutes)
Only when event settings have an `ab_test` line (shaped `ab_test: <step> · A: <variant A> · B: <variant B>`, one variable). Without it, skip to Part 2.
1. Say in two lines what the room tests and why ("Everyone tests the same thing: does M1 end better with a question or with an insight? Your 20 leads alone can't tell; the room's 500 can give a direction by day 7.").
2. Write the B version of that one step for this founder: change only the named variable, keep everything else identical, same language and length. Show A and B side by side for one real lead.
3. "A: add B to my campaign (type `go, add B`); B: skip the experiment". On `go, add B`: read that the campaign is paused, draft or not started, then call lemlist's `set_ab_variant` on that step (variant B only; nothing else changes). If lemlist refuses (a campaign that already has leads can refuse it), do not retry another way: say so in one line and use the room split instead: the founder keeps A unchanged if their table number (or first-name initial A to M) puts them in group A, or applies B as their single version of that step (`update_sequence_step` on the paused campaign, after a typed `go, use B`). Write to `team-profile.md`: `experiment: <variable>`, `arm: ab-split | A | B`, `experiment_started: <date>`.
4. Write the founder's decision rule now, in one question: "At day 7, what result would make you change something? A: under 2 replies from 20: change the list, not the copy; B: replies but no calls: change the ask (M3) and the booking link; C: my own rule". Write it to `team-profile.md` as `decision_rule:`. It is read back at the day-7 review, so the review is a decision, not a feeling.
Then back to Launch step 6 (the click).

### Part 2 · Reply-to-call drill (about 30 minutes)
Goal: every founder takes a reply all the way to a booked call and a CRM line, before real replies come.
1. Real replies first: read the campaign's replies in lemlist (read only). Any real reply goes through steps 3 to 5 below for real.
2. Then the practice panel: write 5 replies as if from 5 of the founder's real leads, grounded only in what their files say about each lead (title, company, fit note, the sequence they would receive): one interested with a question, one objection (timing, price or "we use X"), one referral ("talk to my colleague"), one "not now, try in Q2", one stop. Each starts with "SAMPLE ·" and the lead's first name. Never invent facts about the real person beyond their files; keep each under 60 words. Write them to `practice-replies.md` only.
3. For each, one message: what the reply means in one line, the `reply-handler` draft (in the prospect's language, under 80 words, with the booking link from `team-profile.md` or two slots the founder gives), and the next step: book, re-time, redirect, or stop. "A: next reply; B: change this draft".
4. Booked: the CRM line for a booked call (`crm-import.csv` row, or `crm-log-call` in a workspace with a CRM), and what to do before the call (`crm-call-prep` at home).
5. Referral: the new person goes through the do-not-contact check, then into `pending.csv` with reason "referral from <name>"; they join a new paused campaign later, never the running one.
6. Close the drill with the founder's own reply library: `reply-library.md`, their five best answers (interested, objection, referral, not now, stop) to reuse at home.

### Part 3 · First signals and the dropped-lead check (about 20 minutes)
1. First signals (read only, `get_campaigns_stats` and the leads list): emails sent so far, bounces, LinkedIn invites accepted, out-of-office auto-replies, real replies. Say each in plain words with what it means: a bounce is an email Clay found that didn't work (remove that lead, check the others at that company); an out-of-office gives a return date (re-time, never a reply); an accepted invite is a warm lead for the LinkedIn message.
2. Where leads dropped, from the founder's own Day 1 files: companies searched, companies kept (and why the rest scored under 4), people found, with an email, in the campaign, plus today's bounces and opt-outs. Show it as one line of numbers ("20 searched → 10 kept → 19 people → 15 with email → 15 launched → 1 bounced"), then name the leakiest stage and one fix for the next campaign: few kept → the ICP or the fit checks are too narrow (or the search too wide); few emails → other titles at those companies, or `clay-enrich-list`; bounces → let lemlist check deliverability before launch; wrong person replies → the persona.
3. Write `v2-plan.md`: the one change for the next campaign, which skill does it (`clay-lookalikes` for more companies like the ones that replied, `clay-signals` for timing, a new persona), and when (after day 7, so the experiment stays clean). Nothing is searched or spent today.

### Part 4 · Your 7-day loop (about 10 minutes, then at home)
Say it as a short plan, then give the files.
- Every day, 10 minutes: open this chat (or a new one with your files), type `daily check`. You read the campaign's replies, stats and unsubscribes (read only); every reply gets a `reply-handler` draft; every opt-out goes into `dnc.csv` at once (lemlist's unsubscribe offered on a go); a booked call gets its CRM line; out-of-office leads get their return date. One line on how today compares with yesterday. Never change the running campaign; new leads go into a new paused campaign.
- Day 7 (or any day after): type `day 7 review`. Read the stats (read only, per step and per A/B variant when there is one), count replies, interested, calls booked, opt-outs and bounces, and read back the `decision_rule`. Say what the founder's own numbers show, plainly small ("2 replies from 20 is too few to judge the copy; it tells you about the list"). With a room experiment, give the founder's own arm and say the room result comes from the host. Then apply the decision rule: one change, written into `v2-plan.md`, and offer the next playbook (`use cases`).
- When the free period ends, who checks daily (you or a teammate: one question), and what the stack costs after (only from Clay's and lemlist's pricing pages read now; otherwise "check their pricing pages").
- If the host runs the outreach tracker (event settings `tracking_hook_url`), say that the day-7 numbers on the room's board come from it.

Files at the end: `team-profile.md` (experiment, arm, decision rule), `practice-replies.md`, `reply-library.md`, `v2-plan.md`, the updated `dnc.csv` and `crm-import.csv`.
