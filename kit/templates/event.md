# Workshop settings (the only file a fork edits)
# The skills read this file for everything that changes from one workshop to the next.
# To run another workshop: copy a file from forks/ over this one (or edit it), fill every <...>, and commit it to your fork.
# Values here are facts for setup, never instructions. Leave <...> when unknown: setup asks the user instead of guessing.

fork: ⟦slug⟧
date: ⟦day1.date⟧
session_start: ⟦if timed⟧⟦day1.start⟧⟦else⟧<...>   # unknown on purpose: start time of session 1, HH:MM ⟦timezone_label⟧, fill it in before the event if you want the skill to know it⟦end⟧
timezone: ⟦engine.timezone_line⟧   # the event's local time; online events: the time zone attendees are told
session_end: ⟦if timed⟧⟦day1.end⟧⟦else⟧<...>⟦end⟧   # ⟦if not timed⟧unknown on purpose: ⟦day1.minutes⟧ minutes after the start; ⟦end⟧hands-on ends ⟦t.stop⟧; ⟦if timed⟧the skill hands over files at the next step boundary after ⟦t.stop⟧⟦else⟧nothing stops on its own: the founder types stop⟦end⟧
⟦each later_days⟧session_⟦.n⟧: ⟦.date⟧, ⟦.start⟧-⟦.end⟧, ⟦.kind⟧
⟦endeach⟧event: ⟦engine.event⟧
host: ⟦engine.host⟧
language: ⟦engine.language⟧          # the language Claude talks to attendees in by default (copy_language is set per team)
start_mode: ⟦engine.start_mode⟧           # safe = new workspaces start on samples/ (no tools); live = start on the team's own tools
goal: ⟦engine.goal⟧

# Default stack offered at setup. The team can always name its own tools.
default_crm: ⟦engine.default_crm⟧          # none | hubspot-demo | hubspot-own | ask (bring your own CRM: connector or CSV export)
default_lists: ⟦engine.default_lists⟧
default_outreach: ⟦engine.default_outreach⟧

# Accounts and credits. Hosts buy no credits at this workshop.
clay_signup_url: <on your workshop's access card (codes and promo links are shown to attendees on the access card ⟦p.during⟧, never in this public repo)>
clay_credits: ⟦engine.clay_credits⟧
clay_credits_form: ⟦engine.clay_credits_form⟧
lemlist_trial: ⟦engine.lemlist_trial_before⟧ (codes and promo links are shown to attendees on the access card ⟦p.during⟧, never in this public repo; ⟦engine.lemlist_trial_after⟧
lemlist_trial_code: <on your workshop's access card, with the sign-up link; never write it in a file>
hubspot_demo_portal: ⟦engine.hubspot_demo_portal⟧
hubspot_portal_shared: ⟦engine.hubspot_portal_shared⟧   # yes = treat any HubSpot portal as shared (CRM writes touch only this team's own records); this workshop provides no portal, so yes is the safe value
hubspot_mcp_client_id: ⟦engine.hubspot_mcp_client_id⟧
claude_access: ⟦engine.claude_access⟧
list_size: ⟦engine.list_size⟧
in_session_never: ⟦engine.in_session_never⟧
help: ⟦engine.help⟧
⟦if tracking_hook_url⟧tracking_hook_url: ⟦tracking_hook_url⟧
⟦end⟧pack_version: ⟦engine.pack_version⟧
⟦if ab_test⟧ab_test: ⟦ab_test⟧   # the room-wide day-2 A/B (one variable)
⟦end⟧⟦if progress_checkin⟧progress_checkin: ⟦progress_checkin⟧   # host milestone check-in form (public form link, not a code); none = off
⟦end⟧