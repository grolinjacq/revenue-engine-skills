// lemlist-hook: receives one team's lemlist webhook events and stores them for the host's
// dashboard. Deploy with verify_jwt = false (lemlist sends no Supabase token); the tracking code
// in the URL is checked by the database function instead.
// Status codes: 200 for everything while the cohort is open, so lemlist never disables a hook
// over a bad event (it disables on 404, 410 or an unresolvable host); 410 once the cohort is
// closed, so every team's hook switches itself off and lemlist stops sending.
import { createClient } from "jsr:@supabase/supabase-js@2";
import { params, pick } from "./pick.ts";

// Newer projects expose SUPABASE_SECRET_KEYS (JSON, key "default"); older ones SUPABASE_SERVICE_ROLE_KEY.
function secretKey(): string {
  try { const k = JSON.parse(Deno.env.get("SUPABASE_SECRET_KEYS") ?? "{}").default; if (k) return k; } catch { /* fall back */ }
  return Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
}
const db = createClient(Deno.env.get("SUPABASE_URL")!, secretKey(), {
  auth: { persistSession: false },
});

Deno.serve(async (req) => {
  if (req.method !== "POST") return new Response("ok");
  // lemlist events are a few KB; refuse anything large before reading it (cost, abuse).
  if (Number(req.headers.get("content-length") ?? 0) > 64_000) return new Response("ok");
  const p = params(new URL(req.url));
  let body: unknown;
  try { body = await req.json(); } catch { return new Response("ok"); }
  const e = pick(body);
  body = null; // never log or keep the raw payload
  if (!e) return new Response("ok");
  const { data, error } = await db.rpc("ingest_lemlist_event", {
    p_fork: p.fork, p_code: p.code, p_site: p.site, p_name: p.name, e,
  });
  if (error) { console.error("ingest failed", error.code); return new Response("ok"); }
  if (data === "closed") return new Response("cohort closed", { status: 410 });
  return new Response("ok");
});
