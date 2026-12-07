// Offline test of the tracker: loads schema.sql into an in-memory Postgres (PGlite), replays a
// synthetic lemlist event stream for two teams through pick() + ingest_lemlist_event, and checks
// funnel counts, dedupe, privacy and refusals. No network, no Supabase project, no lemlist.
//   npm i @electric-sql/pglite   (anywhere)  then
//   PGLITE=<path to that node_modules/@electric-sql/pglite/dist/index.js> node --experimental-strip-types tracking/test/run.mjs
import { readFileSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import assert from "node:assert/strict";

const here = dirname(fileURLToPath(import.meta.url));
const { PGlite } = await import(process.env.PGLITE ?? "@electric-sql/pglite");
const { pick, params } = await import(join(here, "../supabase/functions/lemlist-hook/pick.ts"));

const db = new PGlite();
await db.exec("create role anon; create role authenticated; create role service_role;");
await db.exec(readFileSync(join(here, "../supabase/schema.sql"), "utf8"));
await db.exec(`insert into cohorts (fork, code_hash, opens_at, closes_at, purge_at)
  values ('test-2026-12', encode(sha256(convert_to('ARMEN-42','UTF8')),'hex'),
          now() - interval '10 days', now() + interval '20 days', now() + interval '50 days');`);

let n = 0;
const ago = (d, h = 0) => new Date(Date.now() - (d * 24 + h) * 3600e3).toISOString();
// A realistic lemlist payload, full of personal data that must never reach the database.
const ev = (type, team, lead, at, extra = {}) => ({
  _id: `act_${++n}`, type, teamId: team, campaignId: "cam_A1", campaignName: "CFO outreach",
  leadId: lead, leadEmail: `${lead}@prospect.com`, leadFirstName: "Ani", leadLastName: "Petrosyan",
  leadPhone: "+374000000", linkedinUrl: "https://linkedin.com/in/ani", leadCompanyName: `Co ${String(lead).toUpperCase()}`,
  subject: "Quick idea", text: "Secret reply body", createdAt: at, ...extra,
});

async function send(url, body) {
  const p = params(new URL(url));
  const e = pick(body);
  if (!e) return "dropped";
  const r = await db.query("select ingest_lemlist_event($1,$2,$3,$4,$5::jsonb) as s",
    [p.fork, p.code, p.site, p.name, JSON.stringify(e)]);
  return r.rows[0].s;
}
const HOOK = "https://x.supabase.co/functions/v1/lemlist-hook?f=test-2026-12&c=ARMEN-42";
const A = `${HOOK}&s=https://www.Acme.am/&n=Acme`, B = `${HOOK}&s=beta.io&n=Beta`;

// Team Acme: 3 leads; l1 goes all the way, l2 says no, l3 is contacted only.
const acme = [];
for (const l of ["l1", "l2", "l3"]) acme.push(ev("leadAdded", "tea_A", l, ago(7, 1)), ev("leadLaunched", "tea_A", l, ago(7)));
acme.push(ev("emailsSent", "tea_A", "l1", ago(6)), ev("contacted", "tea_A", "l1", ago(6)),
  ev("linkedinInviteDone", "tea_A", "l2", ago(6)), ev("linkedinInviteAccepted", "tea_A", "l2", ago(5)),
  ev("emailsSent", "tea_A", "l3", ago(6)), ev("emailsOpened", "tea_A", "l1", ago(5)),
  ev("emailsReplied", "tea_A", "l1", ago(4)), ev("interested", "tea_A", "l1", ago(4)),
  ev("linkedinReplied", "tea_A", "l2", ago(3)), ev("notInterested", "tea_A", "l2", ago(3)),
  ev("emailsReplied", "tea_A", undefined, ago(2), { isThirdPartyReply: true, leadId: undefined, campaignId: undefined }),
  ev("emailsReplied", "tea_A", "l3", ago(0, 1)) /* day 6+: inside 7-day window */);
for (const e of acme) assert.equal(await send(A, e), "ok", e.type);

// Duplicate delivery of the same _id is a no-op.
assert.equal(await send(A, acme[8]), "duplicate");
// Unmapped event types are ignored, not stored.
assert.equal(await send(A, ev("linkedinVisitDone", "tea_A", "l3", ago(1))), "ignored");
// Wrong code, wrong lemlist team on Acme's URL, bad site, payload without _id.
assert.equal(await send(A.replace("ARMEN-42", "nope"), ev("emailsSent", "tea_A", "l3", ago(1))), "bad_code");
// Someone else's lemlist team posting with Acme's site lands in its own row (flagged), never in Acme's.
assert.equal(await send(A, ev("emailsSent", "tea_EVIL", "x9", ago(1))), "ok");
// No lemlist teamId: ignored. Unknown cohort: closed (410 switches off only the caller's hook).
assert.equal(await send(A, ev("emailsSent", "", "x8", ago(1), { teamId: undefined })), "ignored");
assert.equal(await send(A.replace("f=test-2026-12", "f=nope"), ev("emailsSent", "tea_A", "l3", ago(1))), "closed");
assert.equal(await send(`${HOOK}&s=localhost&n=X`, ev("emailsSent", "tea_C", "c1", ago(1))), "bad_team");
assert.equal(await send(A, { type: "emailsSent" }), "dropped");
// Events before the cohort opened are ignored.
assert.equal(await send(B, ev("emailsSent", "tea_B", "b0", ago(30))), "ignored");
// A company name carrying markup is stored as plain text; the dashboard test checks it renders as text.
const XSS = "<img src=x onerror=window.__pwned=1>";
// Team Beta: one lead contacted, then opts out; one bounce.
for (const e of [ev("emailsSent", "tea_B", "b1", ago(2)), ev("entityUnsubscribed", "tea_B", "b1", ago(1)),
  ev("emailsSent", "tea_B", "b2", ago(2), { leadCompanyName: XSS }), ev("emailsBounced", "tea_B", "b2", ago(2))])
  assert.equal(await send(B, e), "ok", e.type);

const snap = (await db.query("select tracking_snapshot('test-2026-12') as s")).rows[0].s;
const acmeT = snap.teams.find((t) => t.site === "acme.am" && t.funnel.leads === 3);
const evilT = snap.teams.find((t) => t.site === "acme.am" && t !== acmeT);
assert.ok(evilT && evilT.dup_site && acmeT.dup_site, "same site, other lemlist team: separate row, flagged");
assert.equal(evilT.funnel.contacted, 1);
const betaT = snap.teams.find((t) => t.site === "beta.io");
assert.ok(acmeT && betaT, "both teams present, site normalised");
// Cumulative funnel: a lead counts at every stage up to the deepest it reached.
assert.deepEqual(acmeT.funnel, { leads: 3, contacted: 3, opened: 3, engaged: 3, replied: 3, interested: 1,
  not_interested: 1, opted_out: 0, bounced: 0 });
assert.equal(acmeT.activity.emails_sent, 2);
assert.equal(acmeT.activity.li_invites, 1);
assert.equal(acmeT.activity.li_accepted, 1);
assert.equal(acmeT.activity.third_party_replies, 1);
assert.equal(acmeT.window.replied, 3);
assert.equal(acmeT.window.interested, 1);
assert.equal(acmeT.window.accepted, 1);
assert.equal(acmeT.campaigns.length, 1);
assert.equal(acmeT.campaigns[0].name, "CFO outreach");
assert.equal(acmeT.leads[0].stage, "interested");
assert.equal(acmeT.leads[0].company, "Co L1");
assert.deepEqual(betaT.funnel, { leads: 2, contacted: 2, opened: 0, engaged: 0, replied: 0, interested: 0,
  not_interested: 0, opted_out: 1, bounced: 1 });
assert.ok(snap.rejects.some((r) => r.reason === "bad_code" && r.site === "(any)"));
assert.ok(snap.feed.length > 0);

// The dashboard's own query (cohort list + snapshot of the picked or latest cohort) runs on this schema.
const html = readFileSync(join(here, "../dashboard/index.html"), "utf8");
const qsrc = html.match(/const QUERY = \(\) => ([\s\S]*?);\n/)[1];
const dashQuery = (fork) => new Function("fork", "clean", "return " + qsrc)(fork, (f) => String(f || "").replace(/[^a-z0-9-]/gi, ""));
for (const f of ["test-2026-12", "", "nope"]) {
  const r = (await db.query(dashQuery(f))).rows[0];
  assert.equal(r.cohorts[0].fork, "test-2026-12");
  assert.equal(r.s.fork, "test-2026-12", "picked or latest cohort");
}
// Hand the snapshot to the dashboard test (tracking/test/dashboard.mjs).
if (process.env.SNAPSHOT_OUT) writeFileSync(process.env.SNAPSHOT_OUT, JSON.stringify(snap));

// Privacy: no personal data or message text anywhere in the database.
const dump = JSON.stringify((await db.query(`select json_agg(x) j from (
  select row_to_json(e)::text t from events e union all select row_to_json(l)::text from leads l
  union all select row_to_json(t)::text from teams t union all select row_to_json(c)::text from campaigns c) x`)).rows);
for (const pii of ["prospect.com", "Petrosyan", "Ani", "+374", "linkedin.com/in", "Secret reply", "Quick idea", "l1", "l2"])
  assert.ok(!dump.includes(pii), `leaked: ${pii}`);

// Closing the cohort makes the hook answer "closed" (the function returns 410).
await db.exec("update cohorts set closes_at = now() - interval '1 minute'");
assert.equal(await send(A, ev("emailsSent", "tea_A", "l9", ago(0))), "closed");
// Purge deletes everything once purge_at has passed.
await db.exec("update cohorts set purge_at = now() - interval '1 minute'");
assert.equal((await db.query("select purge_due_cohorts() n")).rows[0].n, 1);
assert.equal((await db.query("select count(*)::int n from events")).rows[0].n, 0);
assert.equal((await db.query("select count(*)::int n from rejects")).rows[0].n, 0);
// The purged cohort keeps answering closed, so forgotten hooks get 410 and lemlist switches them off.
assert.equal(await send(A, ev("emailsSent", "tea_A", "l9", ago(0))), "closed");

console.log("tracking tests passed:", JSON.stringify(acmeT.funnel));
