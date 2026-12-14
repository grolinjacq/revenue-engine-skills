# Accounts: sign up, sign in, connect, redeem (Connect step)

Read this at the Connect step whenever Clay or lemlist isn't connected yet, and again whenever the lemlist code goes in (Launch step 5 in a two-session event, or the homework at Wrap up). The founder added the skill before creating any account, so this is where they create their Clay and lemlist accounts, sign in and connect them, guided by you, one tool at a time, Clay first.

The links and codes are never in this skill or in `event.md`. They are on the workshop guide page the host shared, the "Starter Kit" (the access card), in its Set up tab: step 2 is Clay (button "Create my Clay account", and its code), step 3 is lemlist (button "lemlist offer", the connector address, and the code). Send the founder there by the button's name. Never ask for a code or link in the chat. If one is pasted anyway, use it in that reply only, never repeat it and never write it to a file. No guide page? Ask the host named in `help`.

## How you walk them through it

- Detect first. If the tool's tools are already in this chat (chat) or its verify passes (workspace), skip the sign-up and go straight to the account check in the Connect step.
- One tool, one message per action, and each message ends with what to type, as everywhere in this skill. "Account first, then connect" is fixed for Clay: connecting before signing up through the workshop link can create an account without the workshop credits.
- After each action, check it yourself where you can (the tool's read call). A step you can't check (a sign-up page): trust "done" and check at the next read call.
- Stuck for more than about 3 minutes on one action: "A: ask the host now (`help`); B: go on without this tool for now (its steps go by file)". Record the tool as `pending`.
- Never sign up, sign in, pay or click for them. Every click is the founder's.

## Clay

1. Ask: "Do you have a Clay account for your company? A: not yet, I'll create one with the workshop link; B: yes, my company's own; C: Clay is already connected here."
2. On A: "In your Starter Kit, Set up, open step 2 (Clay) and click **Create my Clay account** and sign up. The link includes the workshop code: paste the code only if Clay asks for it. Type `done` when you're in Clay." Say in one line why the link matters: it brings the workshop's free credits. That is the only credit line in the room ("Clay budget by design").
3. Connect, then type `done`:
   - Chat (claude.ai): Customize (called Plugins in newer versions, or Settings), then Connectors. Search "Clay", click Connect and sign in with the same account. In this chat, allow Clay when Claude asks permission.
   - Workspace (Claude Code): the Clay plugin approved at start; run its sign-in as `hackathon-setup` step 3 says. Codex: the `clay` CLI login, as `AGENTS.md` says.
4. Verify with a read call and go back to the Connect step's account check ("Clay, workspace X... A: yes, X is ours").

## lemlist

1. Ask: "Do you have a lemlist account for your company? A: not yet, I'll create one with the workshop offer; B: yes, my company's own (use it and skip the offer); C: lemlist is already connected here."
2. On A: "In your Starter Kit, Set up, open step 3 (lemlist) and click **lemlist offer** and sign up with your work email (no company email? a personal one; Gmail and similar don't get the trial's free credits). This starts lemlist's 14-day free trial, no card needed. Skip any step in lemlist's onboarding that asks you to connect a mailbox: that is for later. Note your lemlist team name. Type `done` when you're in lemlist."
3. Connect, then type `done`:
   - Chat: same Connectors page, Add custom connector. Name `lm` (never a name containing "lemlist": its sign-in refuses it). URL: the address under step 3 in the Starter Kit (Copy address), `https://app.lemlist.com/mcp`. Click Add, sign in, and pick the team you just noted. If the app refuses to add it, follow the Connect step (remove the other custom connector, or lemlist by file).
   - Workspace: the `lm` server approved at start; sign in through `/mcp` as `hackathon-setup` step 3 says. Codex: `codex mcp login lm`.
4. Verify with a read call and go back to the Connect step's account check ("Lemlist, team X...").

## The lemlist code (the free month)

Not at the Connect step: the 14-day trial covers the workshop. Say once at Connect, in one line: "The free month code is for later, when you're ready to launch; I'll walk you through it then." The code goes in at the moment the Connect, Launch or Wrap-up rules of `SKILL.md` name (Launch step 4's trial check, Launch step 5, or the homework), or earlier if the founder asks. Then give these steps, the founder's hands only, in one message:

1. In lemlist, open **Settings**, then **Billing & Users**. In the Products tab, under Subscription, click **Manage**.
2. Click the coupon button at the top right and paste the code from your Starter Kit (Set up, step 3, Copy code).
3. Pick **Multichannel, Monthly**. Check that the total shows the code applied, then confirm with your card.

Then one line each: it asks for a payment card and renews at lemlist's Multichannel price unless cancelled (check the amount shown before confirming; put a reminder a few days before the month ends); code refused or no card: stay on the 14-day trial and launch within it. Ask "A: done, the code is applied; B: I'll stay on the trial". Never read, check or change billing yourself; lemlist's plan is read only at campaign step 6, as `SKILL.md` says.
