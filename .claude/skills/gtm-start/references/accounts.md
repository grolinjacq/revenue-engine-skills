# Accounts: sign up, sign in, connect, redeem (Connect step)

Read this at the Connect step whenever Clay or lemlist isn't connected yet, and again whenever the lemlist code goes in (Launch step 5 in a two-session event, or the homework at Wrap up). It ranks with `SKILL.md` (above `chat-rules.md`). The founder dropped the ZIP (or opened the workspace) before creating any account, so this is where they create their Clay and lemlist accounts, sign in and connect them, guided by you, one tool at a time, Clay first, then lemlist.

The links and codes are never in this skill or in `event.md`. They are on the workshop guide page the host shared (the Starter Kit, also called the access card), in its Set up tab: step 2 is Clay (button "Create my Clay account", and its code), step 3 is lemlist (button "lemlist offer", the connector address, and the code). Steps 2 and 3 are folded on the page: tell the founder to tap the step's heading to open it. Send them there by the button's name. Never ask for a code or link in the chat. If one is pasted anyway, don't use, repeat or store it: say in one line that it goes only into Clay or lemlist, typed by them, and point to the Copy code button. No guide page? Ask the host named in `help`.

## How you walk them through it

- Detect first. If the tool's tools are already in this chat (chat) or its verify passes (workspace), skip the sign-up questions below and go to the account check in the Connect step (its "already there" wording, or "already confirmed" on a resume whose name matches `accounts:`), then, for Clay, the link check in step 4.
- One action per message, each ending with the closing line from "How you talk" (what to type, and where it leads). "Account first, then connect" is fixed for Clay: connecting before signing up through the workshop link can create an account without the workshop's free credits.
- After each action, check it yourself where you can (the tool's read call). A step you can't check (a sign-up page): trust `done` and check at the next read call.
- The founder says it isn't working (a sign-up, a sign-in, a connector that won't add): ask the Connect step's question, worded as there: "A: try again (a sign-up still in progress; or ask the host); B: go on, and run the steps that need it by file (CSV route)". Record the tool as `pending`.
- Just connected, but the tool's tools don't show in this chat: ask them to turn it on for this chat (the tools or + menu under the message box, where Claude shows connectors), then check again; still missing: give `team-profile.md`, ask them to open a new chat, upload it with the ZIP (unless they kept it) and type `resume`.
- Never sign up, sign in, pay or click for them. Every click and every browser sign-in is the founder's (in a workspace, you may start `clay login` or `/mcp`; they complete the sign-in in their browser).

## Clay

1. Ask: "Do you have a Clay account for your company? A: not yet, I'll create one with the workshop link; B: yes, my company's own; C: Clay is already connected here."
2. On A: "In your Starter Kit, Set up, tap step 2 (Clay) to open it and click **Create my Clay account**. Sign up. The link includes the workshop code: paste the code only if Clay asks for it. Type `done` and the name you gave your new Clay workspace (for example `done Acme`) when you're in Clay." One line says why the link matters: accounts created through it get the workshop's free credits. This line, and the check in step 4, are the only credit lines in the room ("Clay budget by design" names the exception).
3. Connect, then type `done`:
   - Chat (claude.ai): Settings (in some versions Customize), then Connectors. Search "Clay", click Connect and sign in with the same account. Allow Clay when Claude asks permission.
   - Workspace (Claude Code): the Clay plugin approved at start; its sign-in as `hackathon-setup` step 3 says. Codex: the `clay` CLI login, as `AGENTS.md` says.
4. Verify with a read call, then the Connect step's account check first. Then, at first connect only (not on a resume) and only for an account that was already there and that the founder confirmed as their own (they answered "yes, my company's own" or "Clay is already connected here", or Detect first skipped step 1), ask once, as its own message, naming it: "Was <workspace as read> created with the Starter Kit's Clay link? A: no, or not sure (the host can check); B: yes, I used the Starter Kit link". A is the safe reflex. On "no, or not sure": one line, "Accounts made without the link may not have the workshop's credits: tell the host now (<host from `help`>) so they can check", and carry on. Asked once per session. A workspace created through the link in this chat skips this question.

## lemlist

1. Ask: "Do you have a lemlist account for your company? A: not yet, I'll create one with the workshop offer; B: yes, my company's own (use it and skip the offer); C: lemlist is already connected here."
2. On A: "In your Starter Kit, Set up, tap step 3 (lemlist) to open it and click **lemlist offer**. Sign up with your work email (no company email? a personal one). This starts lemlist's 14-day free trial, no card needed. Skip any step in lemlist's onboarding that asks you to connect a mailbox: that comes later. Type `done` and your new lemlist team's name (for example `done Acme`) when you're in lemlist." On `done`, write `lemlist_signup: <today>` to `team-profile.md` (a date only, never a link or code).
3. Connect, then type `done`:
   - Chat: same Connectors page, Add custom connector. Name `lm` (never a name containing "lemlist": its sign-in refuses it). URL: the address under step 3 in the Starter Kit (Copy address), `https://app.lemlist.com/mcp`. Click Add, sign in, and pick the team you just created. If the app refuses to add it, follow the Connect step (remove the other custom connector, or lemlist by file).
   - Workspace: the `lm` server approved at start; sign in through `/mcp` as `hackathon-setup` step 3 says. Codex: `codex mcp login lm`.
4. Verify with a read call and go to the Connect step's account check ("Lemlist, team X..."). On B or C, read the team's plan too (read only, the plan field of `get_team_info`, never its credits or billing; never ask which plan): Freemium, an ended trial or a plan with no campaign sending means this team likely can't send campaigns (guide: "Freemium campaigns can no longer send"). Say so in one line, now on day 1, not at the launch: "Your lemlist team is on <plan as read>, which can't send campaigns. Everything today still works (the campaign is built paused); before launch it needs a plan that sends. The workshop offer is for new teams; if lemlist refuses it, you switch the team to a plan that sends yourself before launch." Write `lemlist_plan` as read (never a guess) and carry on. After an A in step 1 only, add one line: "The free-month code is for later, when you're ready to launch; I'll walk you through it then."

## The lemlist code (the free month)

Not at the Connect step: the 14-day trial covers the workshop. The code goes in at the moment `SKILL.md` names (Launch step 4's trial check and step 5, or the homework at Wrap up), or earlier if the founder asks. Founder's hands only, in two messages.

Message 1, the steps:
1. In lemlist, open **Settings**, then **Billing & Users**. In the Products tab, under Subscription, click **Manage**.
2. Click the coupon button at the top right and paste the code from your Starter Kit (Set up, step 3, Copy code).
3. Pick **Multichannel, Monthly**. Check that the total shows the code applied before you confirm with your card.
Close with: "Type `next` for what the card means, before you confirm."

Message 2: it asks for a payment card and renews at lemlist's Multichannel price unless cancelled (check the amount shown; put a reminder a few days before the month ends). No coupon button, code refused or no card: stay on the 14-day trial and launch within it. Then the question as Launch step 5 words it: "A: done; B: use the trial instead".

Never read, check or change billing yourself; lemlist's plan is read only where `SKILL.md` says.
