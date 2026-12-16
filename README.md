# Revenue engine skills: Claude Code and Codex workspace

> Claude: if this session was not started in this folder (you cloned it, or opened it from its parent; a `cd` doesn't count), stop. Tell the user: "This workspace only works in a session started on its own folder: the Lemlist server, the permission gates and the Clay plugin load only then. Start a new session on this folder (Desktop app: quit fully and reopen on it; terminal: `cd` into it, then `claude`; claude.ai/code: a new session with this repository), then type `set me up`." Ask no setup question, write no file, run no tool CLI and call no connector here, even if asked to carry on.

One folder that turns Claude Code or Codex into an outbound GTM engine: find the right people in Clay, write the sequence, push it to lemlist (paused, nothing sent without your go), and log the results back to your CRM, whatever CRM you use, or none. Built for hands-on workshops; this workshop's settings are in `event.md`.

## Start here: one drop, then type `start`

| Your assistant | What you do | Plan needed |
|---|---|---|
| claude.ai (web or desktop chat) | Settings > Capabilities: turn on "Create and edit files" (older accounts: "Code execution and file creation"). New chat: drop `gtm-start.zip` in (download it from this repo's Releases page, or your workshop's access card), type `start here`. No install first: after a first win the skill offers once to keep it (Plugins > Add > Upload plugin, or on older layouts Customize > Skills > + > Create skill > Upload a skill). | Any, Free included |
| ChatGPT (chat) | New chat: attach `gtm-start.zip`, type `start here`. Clay and lemlist connect through their ChatGPT apps. Newer route, not yet tested in a workshop. | A plan with file uploads |
| Claude Code or Codex, ZIP drop | Put `gtm-start.zip` in a new folder, start a session there, type `start here`. Claude Code uses your claude.ai account's connectors; the skill offers once to copy itself to `~/.claude/skills/` (Codex: `~/.agents/skills/`). | Paid Claude plan, or a ChatGPT plan with Codex |
| Claude Code (advanced: this workspace) | Open a session on this folder (claude.ai/code: pick this repository), type `start` | Paid Claude plan or Console |
| Codex (advanced: this workspace) | Unzip, open the folder, trust it, type `start` | Any ChatGPT plan with Codex |

`start` runs the `gtm-start` flow, in a coach's voice: it opens with a short walkthrough of what's inside and what happens, then asks one question at a time as A, B or C, with A already filled in from what it can see (your website, your git email domain in Claude Code, earlier files), so you mostly press A, and pressing A on a step moves straight into the next one; safety settings are fixed defaults, never questions. It covers questions about you (website to target, stack, channels, your goal right now), connecting Clay, lemlist (with LinkedIn) and your CRM, then straight into your first campaign (ideal customer with up to 2 fit checks built from your must-haves, buyer persona, companies from Clay, an enrich-and-score step where Claude reads each company's site (Clay research for the rest) to answer the fit checks and score 1 to 5 with sources, people from Clay, a 5-step sequence to book 15-minute calls, built on P-L-V-A (Pitch, Legitimacy, Value, Ask spread across a connection note, an opener, a proof, an ask and a breakup, each message standing alone, all shown to you at once, written out for one of your real leads, so you review and comment in one go), inside a branching email + LinkedIn sequence (built with its LinkedIn steps even if LinkedIn isn't connected yet: you connect it through lemlist's Chrome extension before launch) that uses lemlist's conditions (has a LinkedIn URL, invite accepted) so each lead gets the best channel available, a paused lemlist campaign), then more use cases. It reads your lemlist plan itself (no question), and on the 14-day trial, or when it can't tell, it keeps the sequence inside the trial: the last step goes out no later than 12 days after sign-up, on the target market's working days (Monday to Friday by default, Sunday to Thursday for Egypt or Saudi Arabia; lemlist's tools can't set the days, so the assistant names them and you set them in the campaign's sending schedule). For a sign-up on Wednesday 18 Nov and a weekend launch, that is Monday 23 to Monday 30 Nov. If that leaves under 6 sending days, you need the workshop offer's month or a paid plan. An existing lemlist team on a plan that can't send campaigns (Freemium, an ended trial) is flagged at Connect on day 1, not at the launch. A free address (Gmail, Outlook) is not launched from in the room. Nothing is sent: you press Launch yourself, later.

Buyers not on LinkedIn (clinics, workshops, family firms): when Clay finds nobody at a good company, it looks for the decision-maker for the company's size on the company's website or a public registry, keeps a name only with the page that names them, and gets the email from Clay (never guessed, never info@). Those people get "are you the right person?" in the first message. Rules: `.claude/skills/gtm-start/references/no-linkedin-fallback.md`.

After each step it gives you the link to what it made (the Clay table or search, the lemlist campaign) when the tool returns one, so you can click straight to it. What it checks for you: only your own company's Clay and lemlist accounts; the emails Clay finds go into the campaign (for people found on a company's website, only emails on that company's domain; only ones Clay marks invalid or undeliverable are left out; people with no email wait in `pending.csv`); business contacts only; opt-outs and existing customers removed. In claude.ai chat it asks the time once (chat has no clock); answer honestly, and if you're past the room's stop time, pick "keep going now" or "resume at home". After that, the host calls time: type `stop` to get your files. Connecting LinkedIn through lemlist's Chrome extension is optional in the room (the campaign gets its LinkedIn steps anyway) and goes first in the homework. The first campaign's Clay steps are sized to fit the workshop's free credits, so they run without a cost question; other playbooks show the cost and wait for your go. If the session ends before you're done, it hands you every file and the step to resume at home. In claude.ai chat, files don't persist between chats: keep the files it gives you and upload them to a new chat to resume.

While it runs, three things are worth remembering (`help` shows them, plus the create phrase below):

| Type | What it does |
|---|---|
| `use cases` | Switch to another playbook at any time (first campaign, international expansion, account research, signal-based outreach, investors and partners, launch and learn). It gives you your files first, cancels anything waiting for your go, and asks before reusing your ICP and persona. While a playbook is in progress, A is to resume where you left off: pick it to go back to your step, with the same campaign (never a second one). |
| `where am I` | The step you're on and the files so far. |
| `stop` | Stops and gives you every file so far. Nothing is launched. One message before your paused campaign exists, it first offers to finish that step (about 3 minutes). |
| `daily check` | After you launch: 10 minutes a day. Opt-outs first, then every reply waiting, with a draft you send yourself, and your daily log. |
| `day 7 review` | On day 7: your numbers against the rule you set before launch, and one change for the next campaign. |
| `profile check` | Once your sequence exists (Day 2 Part 3 in a two-day workshop): checks your own LinkedIn profile and company page against your message 1 and buyer, from the PDF and screenshots you upload (it never opens LinkedIn), 10 checks with 6 musts, then text to paste, plus an optional team pass when several of you are on LinkedIn. You make every edit yourself. |

Everything else, say in your own words and your own language ("email only", "change the persona", "resume" after uploading your files in a new chat). These exact phrases change lemlist: `go, create paused, 24 leads` creates the campaign, paused, `go, add 6 leads` adds missing leads to your paused campaign, each with the number it shows you, and `go, update M3` puts a booking link you paste later into your paused campaign. After an opt-out, `go, unsubscribe <name>` blocks that person team-wide in lemlist, and `go, end <name>` ends one person's sequence in this campaign without blocking them (a "not now", or a colleague of someone who opted out). On launch day, `go, add sender <mailbox>` makes your connected mailbox the campaign's sender, `go, remove N leads` drops the leads you flagged, and `go, pause` pauses it; Launch itself is always your own click in lemlist. `next`, `yes` or `ok` never create a campaign, and a bare `go` at the create step just shows the preview again. In the workshop you never deal with Clay credits: the run is sized to fit them: about 20 companies searched, every one enriched and scored, up to 10 kept (only strong matches, scoring 5, then 4; fewer if fewer match), 2 people at each (about 20 people), and up to two top-ups (each searches and scores 10 more companies and keeps at most 5 strong matches) if fewer than 15 people come back with an email.

In the workshop, today's goal is the one in `event.md` (`goal`; in Tashkent the paused campaign, in the online Abu Dhabi session your scored prospect list and outreach plan, with the paused campaign for fast teams; over two days in Yerevan and Cairo, the paused campaign on day 1 and your own launch on day 2); the assistant keeps going through the campaign steps while time allows, and whatever doesn't fit, you finish at home. Typing `start` again asks whether to restart (your old files kept as `-v1`) or continue. Each playbook names its files with its own prefix (`expansion-leads.csv`), so switching never overwrites another playbook's work, and a switch waits until a campaign the assistant created reads paused or draft.

## For hosts: test the workspace in safe mode (no accounts)

Attendees get no demo: the host runs it live in the session, and `start` goes straight from the questions about you into the campaign. To test the workspace yourself, open the folder in Claude Code or Codex and type `safe mode`: the loop runs on the sample startup Karvon AI and the sample files in `samples/`, with no credits and nothing sent, and its files land in `out/safe/` (`samples/README.md` lists what a correct run produces).

## Claude Code or Codex

| | Claude Code | Codex (included with ChatGPT plans) |
|---|---|---|
| Rules | `CLAUDE.md` (loads `RULES.md`) | `AGENTS.md` (same rules) |
| Skills | `.claude/skills/` (all skills) | `.agents/skills/` (the engine skills listed in `scripts/build-codex.py`; most `hubspot-*` skills stay in Claude) |
| lemlist | `.mcp.json` (server `lm`), sign in with `/mcp` | `.codex/config.toml`, sign in with `codex mcp login lm` (trust the folder first) |
| Clay | Clay plugin or Clay connector | `clay` CLI |
| Safe mode | yes | yes |

Plain ChatGPT chat (without Codex) can't open this folder or run the skills: use Codex on the unzipped folder.

## Before you start

- **For this folder (Claude Code)**: a paid Claude account (Pro, Max, Team or Enterprise) or an Anthropic Console (API) account. On the free Claude plan, use the `gtm-start.zip` skill in claude.ai instead (Start here, above).
- **Log in with your Claude account, not an API key**, if you can. With an API key, the HubSpot and Clay connectors from your Claude settings don't load (setup will tell you what to do instead).
- **A laptop**: macOS 13+, Windows 10/11, or Linux. No admin rights needed.
- **One copy of the folder per laptop.** Don't share it through Google Drive, Dropbox or OneDrive: two laptops writing the same files will overwrite each other's setup. On Windows, unzip it to a plain folder such as `C:\revenue-engine`, not Desktop or Documents (often synced to OneDrive), and open a new PowerShell window after installing Claude Code.

## In the workshop (in the room or online)

Nothing is needed before the session: everything is handed out in the session, on the workshop's guide page (the Starter Kit, also called the access card). Its Set up tab has three steps in this order: 1, drop `gtm-start.zip` into a new chat and type `start here` (no install first; the skill offers once, later, to keep itself); 2, Clay; 3, lemlist. Do step 1 only, then follow the chat: at its Connect step the skill walks you through creating your Clay and lemlist accounts with the workshop links, signing in and connecting them (`gtm-start` `references/accounts.md`), and sends you back to steps 2 and 3 for each link and code. Each account check names the account it reads. After you sign up through the link in the chat and type `done` with your new workspace or team name, A means yes, it is yours. When a Clay workspace or lemlist team was already signed in (a shared laptop, say), the check asks the other way round: A means no or not sure and helps you sign up with the workshop link, and you confirm it is yours only with B plus your company's name, so a quick A never works in someone else's account; for an existing Clay workspace the skill then asks whether it came from the workshop link (A, no or not sure, tells the host). On day 2 or a `resume`, an account that matches the name saved on day 1 is confirmed with A. The guide's other tabs show what happens on each day, then one FAQ tab holds everything to look up (the ZIP, the first campaign, your mailbox and warm-up, more playbooks, costs), searchable, so nobody works ahead of the chat. In the workshop, use the claude.ai route on that page: it needs no install, and installs on shared wifi or during a short online session are slow. The workshop's date, hours, time zone and goal are in `event.md`; the assistant reads them to know when to hand over your files. A two-day workshop adds a `session_2` line: day 1 ends with your files and a 10-minute homework (check 5 leads); on day 2 you upload the files (with the ZIP, unless you kept it; or open the same chat), type `resume`, connect your mailbox, run the final checks and press Launch in lemlist yourself. Before the click you practise one reply (a neighbour types it); after it, a 20-minute "reply desk" (replies reach you, a daily slot, booking link works, a reply library, where leads dropped), then Part 3, a 15-minute LinkedIn profile check (`profile check`: your profile and company page against your message 1 and buyer). Then, until day 7, type `daily check` for 10 minutes a day and `day 7 review` at the end: your numbers against the rule you set before launch, and one change for the next campaign. Follow `event.md` for lemlist: sign up through the workshop's link (on your access card) to start the 14-day trial; the code for the free month is added later, when you are ready to launch.

## Start (about 5 minutes)

1. Install Claude Code, or skip this and use the Claude Desktop app (Code tab, no terminal needed).
   - macOS or Linux, in Terminal: `curl -fsSL https://claude.ai/install.sh | bash`
   - Windows, in PowerShell: `irm https://claude.ai/install.ps1 | iex`
2. Get the folder: on GitHub, click the green **Code** button, then **Download ZIP**, and unzip it (or `git clone https://github.com/grolinjacq/revenue-engine-skills`). Then open a terminal in it (Windows: open the folder, then type `powershell` in the address bar) and run `claude`. In the Desktop app, open the folder instead. Open the folder that contains `CLAUDE.md`: a GitHub ZIP often unzips as `revenue-engine-skills-main` inside another `revenue-engine-skills-main`, so go one level down. If Claude doesn't mention setup when you say hello, you're in the wrong folder. Asked Claude to clone it for you? Start a new session on the cloned folder: carrying on in the session that cloned it (opened on the parent folder) leaves the Lemlist server, the permission gates and the Clay plugin unloaded, and setup will stop and ask you to reopen.
3. Trust the folder, and approve the Lemlist server and the Clay plugin when asked. Already have a CRM or outreach tool? Name it at setup and Claude will use it. Clay can slot in alongside. Claude never uses a CRM or outreach tool you didn't name.
4. Type `set me up`. Claude checks your machine and asks one question at a time, starting with your company's website (proposed from your git email when it can). It reads your site, then checks what it read with you point by point, five quick A/B/C questions: what you sell, who buys it today and your proof, today's target, who to contact, and the outreach angle. Change any point, or name a different target (a new country, a new segment). Then it asks your stack and your goal. Then it installs what's needed and walks you through the sign-ins.
5. Your voice: Claude infers your tone and words to avoid from your website, and asks you to confirm them in one question just before it writes the sequence. Later, `make it ours` (10 minutes) adds your own trigger phrases, so one spoken sentence is enough from then on.

## What only you can do (Claude will tell you when)

| When | What you click |
|---|---|
| Lemlist sign-in | `set me up` walks you through this, after Clay (`gtm-start` `references/accounts.md`). No account yet? Sign up the way `event.md` says (`lemlist_trial`: the sign-up link and code on your access card; when you're ready to launch, enter the code in lemlist under Settings > Billing & Users > Subscription > Manage, with the coupon button, on Multichannel Monthly; the free month runs from then, and that step asks for a payment card). Then `/mcp`, choose `lm` (the lemlist server), Authenticate, approve in the browser. To send anything (even to teammates), connect a sending mailbox in lemlist's settings; a paused campaign is a fine finish without one |
| HubSpot sign-in | Only if HubSpot is your CRM. No account yet? Use the HubSpot link in `event.md` if your workshop gives one, or a free HubSpot account. Then https://claude.ai/settings/connectors, add HubSpot, sign in to that account, then restart Claude Code |
| Clay sign-in | `set me up` walks you through this first (`gtm-start` `references/accounts.md`). New to Clay? Sign up with your workshop's Clay link (`clay_signup_url` in `event.md`, or the access card when it shows a placeholder), so the workshop's credits (`clay_credits`) apply. Already on Clay? Keep your workspace and submit its workspace ID on the credits form (`clay_credits_form` in `event.md`); the organisers send it to the Clay community, which loads the credits. Then approve the browser login that Clay's setup opens (or add the Clay connector at the same settings page) |
| After a restart | Terminal: type `/exit`, then `claude` again. Desktop app: quit it fully and reopen it on the same folder. Then type `set me up`: Claude picks up where it stopped |

Everything else (installing the Clay plugin and CLI, checking each connection, saving your preferences) Claude does itself. In Claude Code, lemlist reads (team, campaigns, leads, status) run without a prompt, every lemlist action that creates or changes something asks you to approve it first, and sends are blocked (`.claude/settings.json`).

## Optional: block launching from your assistant

By default the skills never launch, send or connect a mailbox, because their rules say so and Claude reads back that each campaign is paused. `gtm-start` mentions it in one line in your homework at the end of the session (never as a question in the room). One-to-one sends (`send_message`, `send_task`) are already blocked in this workspace's settings. If you want a hard block on top, so your assistant can't do these even by mistake, switch it on yourself (you edit the file; the assistant won't). After that, you launch, connect a mailbox and change a campaign's state only in lemlist itself, pausing included: if a campaign is ever running by mistake, pause it in lemlist yourself.

- **Claude Code:** add these to the `permissions.deny` list of `.claude/settings.local.json` in this folder (create the file if it is missing; it stays on your machine). A new file looks like:
  ```json
  {"permissions": {"deny": ["mcp__lm__launch_campaign", "mcp__lm__set_campaign_state", "mcp__lm__connect_email_account",
    "mcp__lemlist__launch_campaign", "mcp__lemlist__set_campaign_state", "mcp__lemlist__connect_email_account",
    "mcp__claude_ai_Lemlist__launch_campaign", "mcp__claude_ai_Lemlist__set_campaign_state", "mcp__claude_ai_Lemlist__connect_email_account"]}}
  ```
  Then restart Claude Code; it tells you if the file is invalid.
- **Codex:** in `.codex/config.toml`, add `"launch_campaign", "set_campaign_state", "connect_email_account"` to the `disabled_tools` list under `[mcp_servers.lm]`, then restart Codex. The file is part of the workspace, so keep your edit when you update it.
- **claude.ai:** in Settings > Connectors, open `lm`. If it lets you turn off single tools, turn off `launch_campaign`, `set_campaign_state` and `connect_email_account`. If it doesn't, answer Deny or no whenever a launch, start, resume or mailbox connection is asked for (approving a pause is fine; with these tools turned off, pause in lemlist yourself).

## Your own stack

Already have a CRM or outreach tool? Name it at setup and Claude will use it. Clay can slot in alongside. HubSpot, Clay and Lemlist are the tested path today; with any other tool, Claude reads it (through its Claude connector if it has one, or its CSV export) and prepares everything, and you do the final import or launch click yourself.

| Step | Tested path | Your own tool |
|---|---|---|
| CRM | HubSpot (event portal or your own) | Pipedrive, Salesforce, Attio, Odoo...: Claude reads it (or its CSV export) to find your best customers and skip people you already have. Updates come back as a file you import. Want to see a live update? Add the event's HubSpot portal too, when your workshop gives one |
| Lists and enrichment | Clay | Apollo, Lusha, Sales Navigator...: drop in the CSV export, Claude maps the columns, and Clay can enrich it |
| Outreach | Lemlist (Claude builds the campaign, paused) | HeyReach, Instantly, Smartlead...: Claude writes the messages and the list of people to import, and you click launch |

For the loop, Claude only uses the tools you name at setup, checked by their address, not their name: an outreach tool or CRM you didn't name is never used, even if it's switched on in your Claude account.

Working on your company's real CRM? Your own CRM is always read-only here, and if it's a HubSpot portal setup asks whether to use it read-only. If the event's demo portal is shared between teams, don't import your real customer data into it: Claude keeps your own data in your folder (`out/`) instead.

## Skills at a glance

48 skills in `.claude/skills/` (Claude Code); the 38 engine skills are mirrored to `.agents/skills/` for Codex. The full list, with what each does, is in `SKILLS.md`.

| Group | Skills |
|---|---|
| Start and setup | `gtm-start` (type `start`; also `gtm-start.zip`, dropped into any chat), `hackathon-setup` (the setup and sign-in steps `gtm-start` runs), `revenue-engine` (the loop, routing, safe mode, CSV import), `make-it-ours` |
| Any CRM | `crm`, `crm-account-brief`, `crm-contact-lookup`, `crm-call-prep`, `crm-log-call`, `crm-lead-triage`, `crm-pipeline-pulse`, `crm-audit`, `crm-scoring-design`, `crm-duplicate-detector` |
| HubSpot | `hubspot-crm`, `hubspot-account-brief`, `hubspot-lead-triage`, and HubSpot's official sales skills: `hubspot`, `hubspot-contact-lookup`, `hubspot-call-prep`, `hubspot-pipeline-pulse`, `hubspot-log-call`, `hubspot-daily-brief`, `hubspot-follow-up`, `hubspot-import-contacts`, `hubspot-onboarding` |
| Clay | `clay-build-list` (ICP to a scored lead list), `clay-account-research` (research named accounts, why now), `clay-lookalikes` (companies like your best customers), `clay-signals` (companies with a fresh buying signal), `clay-enrich-list` (fill the gaps in a list you already have), plus the Clay plugin's own skills. All five are in the claude.ai ZIP too and ask before spending credits. |
| Lemlist and copy | `lemlist-campaign`, `icp-definer`, `persona-definer`, `pain-identifier`, `trigger-finder`, `campaign-angle-finder`, `outbound-campaign-architect`, `copywriting-first-touch`, `copywriting-follow-up`, `copywriting-vp-sequence`, `copywriting-manager-sequence`, `copywriting-ic-sequence`, `linkedin-sequence`, `copywriting-analyzer`, `copywriting-refiner`, `reply-handler` |
| Close the loop | `close-the-loop` |

## For hosts: see which startup is at which stage

Set `progress_checkin` in `event.md` to your check-in form's `https://tally.so/r/...` link (`none`, a missing line or any other address turns it off). At five gates of the first campaign (setup done, ICP and persona, lead list ready, campaign paused, and launched, in the room or later at home) and whenever someone is stuck ("Needs a hand"), the assistant adds one optional line with a link; the attendee taps it and presses Send. It shares only the startup name, website, the step and a lead count, never people's names, emails or prospect data, and the assistant never calls the link itself. Check-ins are self-reported. Your host dashboard reads the form's submissions. Rules: `.claude/skills/gtm-start/references/progress-checkin.md`.

## What's inside

- `SKILLS.md`: every skill you can use, grouped by tool.
- `USAGE.md`: when to call which skill, the flow for the session, and fixes when something breaks.
- `event.md`: this workshop's settings (links, trials, default stack). Each workshop's settings file is kept in `forks/` (today `tashkent.md`, `abu-dhabi-2026-12.md`, `yerevan-2026-12.md` and `cairo-2026-12.md`, the current one, a two-day workshop run like Yerevan); `FORKING.md` explains how to make one.
- `kit/` and `scripts/build-kit.py` (for hosts): the workshop front (attendee guide and access card, slides with the replayed demo, the note to the organiser, and `event.md`) built from one cohort file per city (`kit/cohorts/`, Madrid by default). Codes, the real demo run and the host photo stay in a private folder, never in this repo; see `kit/README.md`.
- `samples/`: the made-up data safe mode runs on, with the expected results in `samples/README.md`.
- `scripts/build-claudeai.py` builds the drop-in ZIP (`dist/gtm-start.zip`, for claude.ai, ChatGPT, Claude Code or Codex); `scripts/build-codex.py` rebuilds the Codex copy (`AGENTS.md`, `.agents/skills/`). `.github/workflows/` checks the Codex copy on every push; the ZIP release workflow runs only when started by hand from the Actions tab, with a tag.
- `RULES.md`, `CLAUDE.md`, `AGENTS.md`: rules the assistant follows all day (nothing is sent without your go, everything is logged to `out/`).
- `team-profile.md` and `team-context.md`: your preferences and your company context, written by setup and `make it ours`.
- `out/`: everything Claude produces. `out/run-log.md` is your record of the run, one line per step.

## Credits

- Lemlist skills: https://github.com/l3mpire/claude-skills (MIT), already bundled here; the same set is at lemlist.com/claude-skills
- HubSpot official skills (`hubspot`, `hubspot-call-prep`, `hubspot-pipeline-pulse` and the others marked official in `SKILLS.md`): HubSpot's `hubspot-sales` plugin, https://github.com/HubSpot/hubspot-mcp-plugins (Apache-2.0, HubSpot), bundled with this workspace's safety rules added at the top of each
- Clay plugin: https://github.com/clay-run/agent-plugins (installed from Clay, not bundled)

Licences in `licenses/`.
