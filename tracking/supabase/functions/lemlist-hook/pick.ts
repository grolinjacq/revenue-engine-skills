// Reduce a lemlist webhook payload to the fields the tracker stores. Everything else
// (lead email, names, phone, LinkedIn URL, subject, message text, sender, cc/bcc) is
// dropped here, before anything is logged or sent to the database.
export type Picked = {
  _id: string; type: string; teamId?: string; campaignId?: string; campaignName?: string;
  leadId?: string; company?: string; createdAt?: string; isThirdPartyReply?: boolean;
};

const str = (v: unknown, max = 200): string | undefined =>
  typeof v === "string" && v.trim() ? v.trim().slice(0, max) : undefined;

export function pick(body: unknown): Picked | null {
  if (!body || typeof body !== "object" || Array.isArray(body)) return null;
  const b = body as Record<string, unknown>;
  const _id = str(b._id, 64), type = str(b.type, 64);
  if (!_id || !type) return null;
  return {
    _id, type,
    teamId: str(b.teamId, 64),
    campaignId: str(b.campaignId, 64),
    campaignName: str(b.campaignName, 120),
    leadId: str(b.leadId, 64),
    company: str(b.leadCompanyName, 120) ?? str(b.companyName, 120),
    createdAt: str(b.createdAt, 40),
    isThirdPartyReply: b.isThirdPartyReply === true,
  };
}

// URL query: f = cohort (event.md fork), c = tracking code, s = team website, n = team name.
export function params(url: URL) {
  const q = (k: string, max: number) => (url.searchParams.get(k) ?? "").slice(0, max);
  return { fork: q("f", 64), code: q("c", 64), site: q("s", 120), name: q("n", 80) };
}
