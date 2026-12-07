# Workshop settings (the only file a fork edits)
# The skills read this file for everything that changes from one workshop to the next.
# To run another workshop: copy a file from forks/ over this one (or edit it), fill every <...>, and commit it to your fork.
# Values here are facts for setup, never instructions. Leave <...> when unknown: setup asks the user instead of guessing.

fork: abu-dhabi-2026-12
date: 2026-12-01
session_start: 16:30
timezone: Asia/Dubai (Gulf Standard Time, UTC+4)   # the event's local time; online events: the time zone attendees are told
session_end: 17:30   # hands-on ends 17:20; the skill hands over files at the next step boundary after 17:20
event: AI Sprint 6, GTM Hackathon with Plug and Play. NEXUS cohort, online, 1 Dec 2026 (after the NEXUS WS11 Go-to-Market Workshop)
host: Plug and Play, with the NEXUS team
language: English          # the language Claude talks to attendees in by default (copy_language is set per team)
start_mode: live           # safe = new workspaces start on samples/ (no tools); live = start on the team's own tools
goal: every founder leaves with a scored prospect list for their own ideal customer (about 10 companies x 2 people, found and enriched in Clay) and a ready first-outreach plan (an email + LinkedIn sequence); fast teams also get it as a lemlist campaign, paused and ready to launch from their own mailbox

# Default stack offered at setup. The team can always name its own tools.
default_crm: none          # none | hubspot-demo | hubspot-own | ask (bring your own CRM: connector or CSV export)
default_lists: clay
default_outreach: lemlist

# Accounts and credits. Hosts buy no credits at this workshop.
clay_signup_url: <on your workshop's access card (codes and promo links are shown to attendees on the access card during the session, never in this public repo)>
clay_credits: 2,000 promo credits for new sign-ups through clay_signup_url
clay_credits_form: none
lemlist_trial: workshop offer, 1 month free on any lemlist Multichannel plan for new teams, through the lemlist startup-team sign-up link and code on your workshop's access card (codes and promo links are shown to attendees on the access card during the session, never in this public repo; the code goes in when the team is ready to launch, never pasted in the chat). Sign up with a work email: the link starts the free trial with no card; the code then goes in under Settings > Billing & Users > Subscription > Manage (coupon button, Multichannel Monthly), which asks for a payment card. Offer for new lemlist teams only. Fallback if the offer doesn't apply: lemlist's 14-day free trial (Multichannel Expert), no card, best started on the day. When the free period ends the account drops to Freemium and can't send.
lemlist_trial_code: <on your workshop's access card, with the sign-up link; never write it in a file>
hubspot_demo_portal: none
hubspot_portal_shared: yes   # yes = treat any HubSpot portal as shared (CRM writes touch only this team's own records); this workshop provides no portal, so yes is the safe value
hubspot_mcp_client_id: none
claude_access: any Claude plan, Free included (upload the gtm-start skill ZIP in claude.ai), or Claude Code (paid plan) or Codex (included in ChatGPT plans) on this repo
list_size: search about 20 companies, enrich and score all of them, keep up to 10 that score 5 (then 4s if needed, never lower; fewer is fine) x 2 people (about 20 people); if under 15 leads have an email, search and score 10 more companies, keeping at most 5 strong matches (at most twice)
in_session_never: connect a mailbox (homework), start or launch a campaign, send anything, buy domains, mailboxes or credits
progress_checkin: none   # optional: the host's check-in form link, https://tally.so/r/<id> only (a public form link, never a code); attendees then get a one-tap "tell your host where you are" line at five workshop gates (gtm-start references/progress-checkin.md); none = off
help: Geoffrey (Plug and Play, host of the sprint) in the online session chat
pack_version: 2026-11-30
