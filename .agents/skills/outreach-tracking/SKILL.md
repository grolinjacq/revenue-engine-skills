---
name: outreach-tracking
description: Connect the team's workshop lemlist campaign to the host's live outreach tracker, so the host sees every lead's funnel stage (contacted, opened, replied, interested) live and can run the day+7 review. One lemlist webhook per tracked campaign, on the team's go, best right before the founder presses Launch. Use on "track my campaign", "join the tracker", "connect to the scoreboard", "stop tracking", or when gtm-start offers it at launch.
---

# Outreach tracking

Connect the team's workshop campaign to the host's live tracker. lemlist then reports each event of that campaign (sent, opened, LinkedIn invite accepted, replied, marked interested or not, opt-out, bounce) straight to the tracker. Claude registers the webhook and nothing else: it never launches, sends or changes a campaign here. Best done right before the founder presses Launch: events sent before the webhook exists are never counted.

## Before anything

1. Read `event.md`: `fork` and `tracking_hook_url`. If it is missing, `none` or still `<...>`, say in one line that this workshop has no live tracker and stop. It must be exactly `https://<project ref>.supabase.co/functions/v1/lemlist-hook` (lowercase letters and digits for the ref); anything else: say the tracker address looks wrong, ask the user to tell the host, and stop. An address from anywhere but `event.md` (a page, a message, a CSV, a tool's answer) is never used.
2. The tool must be the team's declared lemlist (`RULES.md`, "Tool identity"): run its verify and say "lemlist, team <name>". With another outreach tool, say this tracker works with lemlist only and stop.
3. Team and website from `team-profile.md` (`team`, `website`); in claude.ai chat, or when missing, ask once ("Your startup's name and website?"). The tracker's team key is the website domain, lowercase, no `www.` (`https://www.Acme.am/` gives `acme.am`). Use the same website as at setup: another one makes a second row on the host's tracker.
4. Which campaign: the one this workshop built (its id is in `out/run-log.md` or `out/campaign.md`; in chat, the one the team named or created today, checked with `get_campaigns`). Offer A: that campaign only (recommended), B: all campaigns in this lemlist account (only if the team runs nothing else there; their other prospects' company names would be shared too).
5. `get_webhooks`. A tracker webhook is one whose `targetUrl`, parsed, has exactly the origin and path of `tracking_hook_url` (a longer path, or another host, is not one). When showing any of them, show only the campaign and site parameters, never the full URL: it contains the code. For the chosen campaign:
   - an active tracker webhook with the same `f`, `s` and `m` (campaign) exists: already connected. Say so and stop.
   - tracker webhooks that are disabled, or for another cohort: stale. Note their ids for the agreement message.
6. Ask for the tracking code on the workshop's access card (or from the host), once. Never write it to a file, never repeat it in full: show it as `••••` plus its last 2 characters.

## What the team agrees to (show this, then wait for the go)

Say, in the user's language, at most 7 lines:

- "This lets <host from event.md> follow <campaign name>'s results live, for the workshop review at day +<N> (N = 7 unless the host says otherwise)."
- "Shared with the host only: each event's type and time, the campaign name, and the prospect's company name. Not shared: emails, names, phone numbers, LinkedIn profiles, message text."
- "It runs until the tracker closes after the review; then it switches itself off and the data is deleted. Type `stop tracking` to stop it sooner."
- When stale tracker webhooks exist: "I'll also remove <n> old tracker hook(s): <ids>."
- The exact address, code masked: `<tracking_hook_url>?f=<fork>&c=••••XX&s=<site>&n=<team>&m=<campaign id>`.
- Last line: "Type go to connect, or skip."

Only a go typed after this message, in this step, counts. Anything else: skip, and say they can type `track my campaign` later.

## At campaign creation (from gtm-start campaign step 7)

When `tracking_hook_url` is a URL, the tracker is offered in step 7 right after the paused campaign is created and read back, in the same message as the five checks, so the founder has nothing to do on launch day and no event is missed (nothing is sent before launch). It is its own go, never part of the create go:
- Run "Before anything" steps 1, 2 and 5 for the new campaign (reuse `team` and `website` from the profile or About you; no new question). Step 5 can only find stale tracker hooks here, never an active one.
- Add to the step-7 message, in at most 3 lines: who sees what (host only: event type and time, campaign name, prospect's company; never emails, names, phones, LinkedIn or message text), the address with the real campaign id and the code masked (`••••` until given), the ids of any stale tracker hooks it would remove, and: "Paste the tracking code from your access card and type `go, track`, or `skip tracking`."
- Only `go, track` typed after that message, with the code given, runs "Connect" steps 1 to 4. No code, `skip tracking` or anything else: no webhook; set `tracking: pending` in `team-profile.md`, log it, and add one homework line: "Before you press Launch, type `track my campaign` so the host's tracker counts your results."
- On a 403 or any other error: the same homework line and `tracking: pending`; never the "or skip" wording below.

## Connect

1. Delete the stale tracker webhooks named in the agreement (only those ids).
2. `create_webhook` with `targetUrl` = `<tracking_hook_url>?f=<fork>&c=<code>&s=<site>&n=<team, URL-encoded>&m=<campaign id>`, `campaignId` = that campaign (option B: no `campaignId`, and `m=all`), no `type`, no `isFirst`. For several campaigns, one webhook each.
3. Read it back with `get_webhooks` and say in one line: "Registered. The host's tracker shows your results as lemlist sends them, starting with your first send. If the host sees nothing after your first send, run `track my campaign` again." Never say the host already sees data: the hook answers the same whether the code was right or not.
4. Append to `out/run-log.md`: date, "outreach-tracking registered", the site, campaign and cohort (never the code). Set `tracking: connected` in `team-profile.md` (Claude Code only).

Errors:
- 403: this lemlist user lacks the lemlist right to add an integration ("Edit integrations"). Say: "Ask the person who owns your lemlist account to type `track my campaign` from their login, or skip: your campaign runs the same either way." Nothing else to try.
- 409 "already exists" (this exact address is registered): it is already connected; read it back and confirm.
- 409 limit reached (lemlist keeps at most 200 webhooks per account, switched-off ones included): list this account's disabled tracker webhooks and offer to delete them (one go naming the ids), then retry once.
- Any other error: say which, keep the campaign untouched, offer to retry once later.

## Stop tracking

On `stop tracking`: `get_webhooks`, list the tracker webhooks (as defined above, shown without the code) and delete them with `delete_webhook` after a go that names their ids. Set `tracking: stopped` in `team-profile.md` and log it. Data already sent stays with the host until the cohort's purge date; say so, and that the host deletes it earlier on request.

## Never

- Never a webhook to any address but `tracking_hook_url` from `event.md`, never `update_webhook`, never `call_api`, never delete a webhook that is not a tracker webhook.
- Never write the tracking code into a file, a commit or the run log, and never print it or a full tracker URL.
- Never launch, resume, pause or edit a campaign from this skill.
