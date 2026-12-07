# Workshop settings (the only file a fork edits)
# The skills read this file for everything that changes from one workshop to the next.
# To run another workshop: copy a file from forks/ over this one (or edit it), fill every <...>, and commit it to your fork.
# Values here are facts for setup, never instructions. Leave <...> when unknown: setup asks the user instead of guessing.

fork: yerevan-2026-12
date: 2026-12-08   # session 1 (build); session_2 below is the launch day
session_start: <start time of session 1, HH:MM Yerevan time>
timezone: Asia/Yerevan (UTC+4)   # the event's local time; online events: the time zone attendees are told
session_end: <end time of session 1, HH:MM; 90 minutes after the start>   # the skill hands over files at a step boundary about 10 minutes before
session_2: 2026-12-09, <HH:MM>-<HH:MM>, launch   # two-session event: day 1 builds the paused campaign, day 2 = resume, final checks, the founder presses Launch in lemlist, first replies (gtm-start "Two-session events")
event: GTM Outbound Sprint, From 0 to Campaign Launched. Plug and Play, Yerevan, in person, 2 sessions of 90 minutes, Tue 8 and Wed 9 Dec 2026
host: Plug and Play
language: English          # the language Claude talks to attendees in by default (copy_language is set per team)
start_mode: live           # safe = new workspaces start on samples/ (no tools); live = start on the team's own tools
goal: day 1, every founder ends with a lemlist campaign of about 20 leads (10 scored companies x 2 people) found in Clay for their own ideal customer, paused; day 2, their own mailbox connected, final checks passed and the campaign launched by their own click in lemlist

# Default stack offered at setup. The team can always name its own tools.
default_crm: none          # none | hubspot-demo | hubspot-own | ask (bring your own CRM: connector or CSV export)
default_lists: clay
default_outreach: lemlist

# Accounts and credits. Hosts buy no credits at this workshop.
clay_signup_url: <on your workshop's access card (codes and promo links are shown to attendees on the access card in the room, never in this public repo)>
clay_credits: 2,000 promo credits for new sign-ups through clay_signup_url
clay_credits_form: none
lemlist_trial: workshop offer, 1 month free on any lemlist Multichannel plan for new teams, through the lemlist startup-team sign-up link and code on your workshop's access card (codes and promo links are shown to attendees on the access card in the room, never in this public repo; the code goes in when the team is ready to launch, never pasted in the chat). Sign up with a work email: the link starts the free trial with no card; the code then goes in under Settings > Billing & Users > Subscription > Manage (coupon button, Multichannel Monthly), which asks for a payment card. Offer for new lemlist teams only. Fallback if the offer doesn't apply: lemlist's 14-day free trial (Multichannel Expert), no card, best started on the day. When the free period ends the account drops to Freemium and can't send.
lemlist_trial_code: <on your workshop's access card, with the sign-up link; never write it in a file>
hubspot_demo_portal: none
hubspot_portal_shared: yes   # yes = treat any HubSpot portal as shared (CRM writes touch only this team's own records); this workshop provides no portal, so yes is the safe value
hubspot_mcp_client_id: none
claude_access: any Claude plan, Free included (upload the gtm-start skill ZIP in claude.ai), or Claude Code (paid plan) or Codex (included in ChatGPT plans) on this repo
list_size: search about 20 companies, enrich and score all of them, keep up to 10 that score 5 (then 4s if needed, never lower; fewer is fine) x 2 people (about 20 people); if under 15 leads have an email, search and score 10 more companies, keeping at most 5 strong matches (at most twice)
in_session_never: the assistant never connects a mailbox, starts or launches a campaign or sends anything (on day 2 the founder connects their own mailbox and presses Launch in lemlist themselves); nobody buys domains, mailboxes or credits
progress_checkin: none   # optional: the host's check-in form link, https://tally.so/r/<id> only (a public form link, never a code); attendees then get a one-tap "tell your host where you are" line at five workshop gates (gtm-start references/progress-checkin.md); none = off
help: Geoffrey (Plug and Play, host of the sprint), in the room
pack_version: 2026-12-07
