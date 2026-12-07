// Dashboard test: renders tracking/dashboard/index.html in Chromium with a fake claude.ai `mcp`
// capability that answers execute_sql with a real tracking_snapshot() taken by run.mjs.
//   SNAPSHOT_OUT=/tmp/snap.json PGLITE=... node --experimental-strip-types tracking/test/run.mjs
//   SNAPSHOT=/tmp/snap.json node tracking/test/dashboard.mjs [screenshot-dir]
import { readFileSync, writeFileSync, mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";
import assert from "node:assert/strict";

const here = dirname(fileURLToPath(import.meta.url));
const { chromium } = createRequire(import.meta.url)("playwright");
const snap = readFileSync(process.env.SNAPSHOT, "utf8");
const shots = process.argv[2];
const dir = mkdtempSync(join(tmpdir(), "tracker-"));
const html = readFileSync(join(here, "../dashboard/index.html"), "utf8")
  .replace('project_id: "",', 'project_id: "testref",').replace(/fork: "[^"]*",/, 'fork: "test-2026-12",');
writeFileSync(join(dir, "index.html"), html);

// Same shape the Supabase connector returns: rows wrapped in untrusted-data tags inside text.
const wrapped = `Below is the result of the SQL query. <untrusted-data-1234-ab>\n${JSON.stringify([{ cohorts: [{ fork: "test-2026-12" }, { fork: "older-2026-11" }], s: JSON.parse(snap) }])}\n</untrusted-data-1234-ab> Use this data to inform your next steps.`;
const fake = (payload, firstCode) => `(() => {
  let calls = 0; window.__calls = [];
  const mcp = { callTool: async (server, tool, input) => {
    window.__calls.push({server, tool, input}); calls++;
    if (${JSON.stringify(firstCode)} && calls === 1) { const e = new Error("x"); e.code = ${JSON.stringify(firstCode)}; throw e; }
    return { content: [{type: "text", text: ${JSON.stringify(JSON.stringify({ result: payload }))}}], payload: {result: ${JSON.stringify(payload)}} };
  }};
  window.claude = { use: async (n) => n === "mcp" ? mcp : null };
})()`;

const browser = await chromium.launch();
const errors = [];
async function open(firstCode, width = 1280) {
  const page = await browser.newPage({ viewport: { width, height: 900 } });
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("console", (m) => m.type() === "error" && !/fonts\.googleapis|ERR_/.test(m.text()) && errors.push(m.text()));
  await page.addInitScript(fake(wrapped, firstCode));
  await page.goto("file://" + join(dir, "index.html"));
  return page;
}

// 1. Live view with real snapshot.
let page = await open(null);
await page.waitForSelector("#ranking tbody tr td.rank");
const calls = await page.evaluate(() => window.__calls);
assert.equal(calls[0].server, "Supabase"); assert.equal(calls[0].tool, "execute_sql");
assert.equal(calls[0].input.project_id, "testref");
assert.match(calls[0].input.query, /fork = 'test-2026-12'/);
assert.match(calls[0].input.query, /tracking_snapshot\(/);
assert.deepEqual(await page.$$eval("#cohortSel option", (o) => o.map((x) => x.value)), ["test-2026-12", "older-2026-11"]);
await page.selectOption("#cohortSel", "older-2026-11");
await page.waitForFunction(() => window.__calls.length > 1);
assert.match((await page.evaluate(() => window.__calls.at(-1).input.query)), /fork = 'older-2026-11'/);
await page.evaluate(() => localStorage.removeItem("tracker.fork"));
const rows = await page.$$eval("#ranking tbody tr", (r) => r.map((x) => x.innerText));
assert.equal(rows.length, 3); assert.match(rows[0], /Acme/);
assert.match(await page.textContent("#kpis"), /Interested\s*1/);
assert.match(await page.textContent("#fresh"), /Live/);
if (shots) await page.screenshot({ path: join(shots, "live.png"), fullPage: true });

// 2. Startup tab: leads, campaign filter, markup in a company name stays text.
await page.click('nav.tabs button[data-tab="team"]');
await page.click("#mask");
await page.selectOption("#teamSel", { label: "Beta" });
const leadText = await page.textContent("#leads");
assert.ok(leadText.includes("<img src=x onerror=window.__pwned=1>"), "markup shown as text");
assert.equal(await page.evaluate(() => window.__pwned), undefined, "no script ran");
assert.equal(await page.$$eval("#leads img", (x) => x.length), 0);
const acmeOpt = await page.$$eval("#teamSel option", (o) => o.filter((x) => x.textContent.startsWith("Acme")).map((x) => x.value));
let found = false;
for (const v of acmeOpt) { await page.selectOption("#teamSel", v); if ((await page.$$eval("#leads tbody tr", (r) => r.length)) === 3) { found = true; break; } }
assert.ok(found, "real Acme row has 3 leads");
assert.equal(await page.$$eval("#leads tbody tr", (r) => r.length), 3);
await page.selectOption("#stageSel", "interested");
assert.equal(await page.$$eval("#leads tbody tr", (r) => r.length), 1);
if (shots) await page.screenshot({ path: join(shots, "team.png"), fullPage: true });

// 3. Day+7 review: Acme 3 contacted + 3 replied x5 + 1 interested x15 = 33 points.
await page.click('nav.tabs button[data-tab="review"]');
const board = await page.$$eval("#board tbody tr", (r) => r.map((x) => x.innerText));
assert.match(board[0], /Acme/); assert.match(board[0], /\b33\b/);
assert.match(await page.textContent("#winner"), /Acme/);
assert.match(await page.textContent("#summaryText"), /1\. Acme: 33 points/);
if (shots) await page.screenshot({ path: join(shots, "review.png"), fullPage: true });

// 4. Hook health shows rejects.
await page.click('nav.tabs button[data-tab="health"]');
assert.match(await page.textContent("#rejects"), /bad_code/);
assert.match(await page.textContent("#silence"), /2 lemlist teams, same website/);
await page.close();

// 5. Approval needed first: banner with a button, which then loads.
page = await open("approval_required");
await page.waitForSelector("#banner:not([hidden]) button");
assert.match(await page.textContent("#banner"), /Allow/);
await page.click("#banner button");
await page.waitForSelector("#ranking tbody tr td.rank");
assert.ok(await page.$eval("#banner", (b) => b.hidden));
await page.close();

// 6. Connector missing.
page = await open("server_not_connected");
await page.waitForSelector("#banner:not([hidden])");
assert.match(await page.textContent("#banner"), /Connect the Supabase connector/);
await page.close();

// 7. Phone width: no horizontal page scroll.
page = await open(null, 390);
await page.waitForSelector("#ranking tbody tr td.rank");
assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth + 1), "no horizontal scroll at 390px");
if (shots) await page.screenshot({ path: join(shots, "phone.png"), fullPage: true });
await page.close();

// 8. Demo mode (no project id, no claude): renders without errors.
const demoFile = join(dir, "demo.html");
writeFileSync(demoFile, readFileSync(join(here, "../dashboard/index.html"), "utf8"));
page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
page.on("pageerror", (e) => errors.push(e.message));
await page.goto("file://" + demoFile);
await page.waitForSelector("#ranking tbody tr td.rank");
assert.match(await page.textContent("#banner"), /Demo data/);
for (const t of ["team", "review", "health"]) await page.click(`nav.tabs button[data-tab="${t}"]`);
if (shots) { await page.click('nav.tabs button[data-tab="live"]'); await page.screenshot({ path: join(shots, "demo.png"), fullPage: true }); }

await browser.close();
assert.deepEqual(errors, [], "no page errors");
console.log("dashboard tests passed");
