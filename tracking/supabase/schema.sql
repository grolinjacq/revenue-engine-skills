-- Outreach tracking: lemlist webhook events per workshop team, for the host's live dashboard
-- and day+7 review. Apply once to a dedicated Supabase project (EU region).
-- Privacy: no email, phone, name, LinkedIn URL or message text is ever stored. A lead is a
-- per-team hash of lemlist's leadId plus its company name (business data, for the host's review).

create table if not exists cohorts (
  fork        text primary key,                 -- event.md `fork`, e.g. yerevan-2026-12
  code_hash   text not null,                    -- sha256 hex of the tracking code on the access card
  opens_at    timestamptz not null,             -- events before this are ignored
  closes_at   timestamptz not null,             -- after this the hook answers 410 so lemlist disables it
  purge_at    timestamptz not null,             -- purge_due_cohorts() deletes the cohort's data after this
  review_days int not null default 7,           -- day+N review window, counted from each team's first send
  purged      boolean not null default false,   -- data deleted; the row stays so old hooks still get 410
  created_at  timestamptz not null default now()
);

create table if not exists teams (
  id              bigint generated always as identity primary key,
  fork            text not null references cohorts(fork) on delete cascade,
  site            text not null,                -- website domain, lowercase, no www: the stable team key
  name            text not null,                -- startup name for display
  lemlist_team_id text not null,                -- lemlist teamId: with site, the team key. Another lemlist
                                                -- team using the same site gets its own row, flagged on the dashboard
  hidden          boolean not null default false, -- host can hide a test or duplicate team
  first_event_at  timestamptz,
  last_event_at   timestamptz,
  unique (fork, site, lemlist_team_id)
);

create table if not exists events (
  id            text primary key,               -- lemlist `_id`: same on every delivery, so a retry is a no-op
  team_id       bigint not null references teams(id) on delete cascade,
  type          text not null,                  -- lemlist event type, only the mapped ones below
  stage         text,                           -- funnel stage the event proves, or null for a flag
  flag          text,                           -- not_interested | opted_out | bounced | failed | third_party_reply
  campaign_id   text,
  lead_key      text,                           -- md5(team id + leadId); null for third-party replies
  at            timestamptz not null,           -- lemlist createdAt
  received_at   timestamptz not null default now()
);
create index if not exists events_team_at on events(team_id, at);

-- Refused events, counted per cohort + site, so the host sees a team whose hook is wrong
-- (bad code, typo in the site) instead of silence.
create table if not exists rejects (
  fork    text not null,
  site    text not null,
  reason  text not null,
  n       int not null default 1,
  last_at timestamptz not null default now(),
  primary key (fork, site, reason)
);

create table if not exists campaigns (
  team_id     bigint not null references teams(id) on delete cascade,
  campaign_id text not null,
  name        text,
  first_send_at timestamptz,
  primary key (team_id, campaign_id)
);

create table if not exists leads (
  team_id        bigint not null references teams(id) on delete cascade,
  lead_key       text not null,
  campaign_id    text,
  company        text,
  stage_rank     int not null default 0,
  not_interested boolean not null default false,
  opted_out      boolean not null default false,
  bounced        boolean not null default false,
  first_seen_at  timestamptz not null,
  last_event_at  timestamptz not null,
  primary key (team_id, lead_key)
);

-- Funnel stages, in order. A lead keeps the deepest stage it reached.
create or replace function stage_rank(s text) returns int language sql immutable as $$
  select case s when 'added' then 1 when 'launched' then 2 when 'contacted' then 3 when 'opened' then 4
                when 'engaged' then 5 when 'replied' then 6 when 'interested' then 7 else 0 end $$;

create or replace function stage_name(r int) returns text language sql immutable as $$
  select (array['added','launched','contacted','opened','engaged','replied','interested'])[r] $$;

-- lemlist event type -> stage or flag. Types not listed are ignored (not stored).
create or replace function map_event(t text, out stage text, out flag text) language sql immutable as $$
  select case
    when t = 'leadAdded' then 'added'
    when t = 'leadLaunched' then 'launched'
    when t in ('contacted','emailsSent','linkedinSent','linkedinInviteDone','linkedinVoiceNoteDone',
               'whatsappMessageSent','smsSent','aircallDone') then 'contacted'
    when t in ('hooked','emailsOpened','linkedinOpened','whatsappMessageOpened') then 'opened'
    when t in ('attracted','emailsClicked','linkedinInviteAccepted') then 'engaged'
    when t in ('warmed','emailsReplied','linkedinReplied','whatsappReplied','smsReplied') then 'replied'
    when t in ('interested','emailsInterested','linkedinInterested','manualInterested','aircallInterested',
               'apiInterested') then 'interested'
  end,
  case
    when t in ('notInterested','emailsNotInterested','linkedinNotInterested','manualNotInterested',
               'aircallNotInterested','apiNotInterested') then 'not_interested'
    when t in ('entityUnsubscribed','variableUnsubscribed','emailsUnsubscribed') then 'opted_out'
    when t = 'emailsBounced' then 'bounced'
    when t in ('emailsFailed','linkedinSendFailed','linkedinInviteFailed') then 'failed'
  end $$;

create or replace function norm_site(s text) returns text language sql immutable as $$
  select left(regexp_replace(regexp_replace(regexp_replace(lower(trim(coalesce(s,''))),
    '^[a-z]+://', ''), '^www\.', ''), '[/?#].*$|[^a-z0-9.-]', '', 'g'), 80) $$;

-- Capped at 50 rows per cohort; further new (site, reason) pairs only bump the '(other)' row.
create or replace function note_reject(p_fork text, p_site text, p_reason text) returns void
language plpgsql security definer set search_path = public as $$
declare v_site text := case when p_site = '(any)' then p_site else left(coalesce(norm_site(p_site),''), 80) end;
begin
  if not exists (select 1 from rejects where fork = p_fork and site = v_site and reason = p_reason)
     and (select count(*) from rejects where fork = p_fork) >= 50 then
    v_site := '(other)';
  end if;
  insert into rejects (fork, site, reason) values (p_fork, v_site, p_reason)
  on conflict (fork, site, reason) do update set n = rejects.n + 1, last_at = now();
end $$;

-- Called only by the lemlist-hook edge function (service role). `e` is already reduced to the
-- allowlisted fields. Returns ok | duplicate | ignored | closed | bad_code | bad_team | full.
-- The cohort code is shared, so the team key is (site, lemlist teamId): an event sent with someone
-- else's site but another lemlist team lands in a separate row that the dashboard flags, so it can
-- neither block nor add to the real team. Unknown or purged cohorts answer closed (410), which
-- only switches off the caller's own hook.
create or replace function ingest_lemlist_event(p_fork text, p_code text, p_site text, p_name text, e jsonb)
returns text language plpgsql security definer set search_path = public as $$
declare
  c cohorts; t teams; m record; v_at timestamptz; v_lead text; v_site text; v_rank int; v_rows int;
begin
  select * into c from cohorts where fork = p_fork;
  if not found or c.purged then return 'closed'; end if;
  if c.code_hash <> encode(sha256(convert_to(coalesce(p_code,''), 'UTF8')), 'hex') then
    -- one row per cohort, whatever site was sent, so wrong-code traffic cannot grow the table
    perform note_reject(p_fork, '(any)', 'bad_code');
    return 'bad_code';
  end if;
  if now() > c.closes_at then return 'closed'; end if;
  if coalesce(e->>'teamId','') = '' then return 'ignored'; end if;

  v_at := least(coalesce((e->>'createdAt')::timestamptz, now()), now() + interval '5 minutes');
  if v_at < c.opens_at then return 'ignored'; end if;

  select * into m from map_event(e->>'type');
  if e->>'isThirdPartyReply' = 'true' then m.stage := null; m.flag := 'third_party_reply'; end if;
  if m.stage is null and m.flag is null then return 'ignored'; end if;

  v_site := norm_site(p_site);
  if v_site = '' or v_site !~ '\.' then perform note_reject(p_fork, p_site, 'bad_team'); return 'bad_team'; end if;
  select * into t from teams where fork = p_fork and site = v_site and lemlist_team_id = left(e->>'teamId', 64);
  if not found then
    if (select count(*) from teams where fork = p_fork) >= 150 then
      perform note_reject(p_fork, '(any)', 'full'); return 'full';
    end if;
    insert into teams (fork, site, name, lemlist_team_id)
    values (p_fork, v_site, left(coalesce(nullif(trim(p_name),''), v_site), 80), left(e->>'teamId', 64))
    on conflict (fork, site, lemlist_team_id) do nothing;
    select * into t from teams where fork = p_fork and site = v_site and lemlist_team_id = left(e->>'teamId', 64);
  end if;

  v_lead := case when e->>'leadId' is null or m.flag = 'third_party_reply' then null
                 else md5(t.id::text || ':' || (e->>'leadId')) end;

  insert into events (id, team_id, type, stage, flag, campaign_id, lead_key, at)
  values (left(e->>'_id', 64), t.id, e->>'type', m.stage, m.flag, e->>'campaignId', v_lead, v_at)
  on conflict (id) do nothing;
  get diagnostics v_rows = row_count;
  if v_rows = 0 then return 'duplicate'; end if;

  update teams set first_event_at = least(coalesce(first_event_at, v_at), v_at),
                   last_event_at = greatest(coalesce(last_event_at, v_at), v_at) where id = t.id;

  if e->>'campaignId' is not null then
    insert into campaigns (team_id, campaign_id, name, first_send_at)
    values (t.id, e->>'campaignId', left(e->>'campaignName', 120), case when m.stage = 'contacted' then v_at end)
    on conflict (team_id, campaign_id) do update set
      name = coalesce(excluded.name, campaigns.name),
      first_send_at = case when excluded.first_send_at is null then campaigns.first_send_at
                           else least(coalesce(campaigns.first_send_at, excluded.first_send_at), excluded.first_send_at) end;
  end if;

  if v_lead is not null then
    v_rank := stage_rank(m.stage);
    insert into leads (team_id, lead_key, campaign_id, company, stage_rank, not_interested, opted_out, bounced,
                       first_seen_at, last_event_at)
    values (t.id, v_lead, e->>'campaignId', left(e->>'company', 120), v_rank,
            m.flag is not distinct from 'not_interested', m.flag is not distinct from 'opted_out',
            m.flag is not distinct from 'bounced', v_at, v_at)
    on conflict (team_id, lead_key) do update set
      stage_rank = greatest(leads.stage_rank, excluded.stage_rank),
      company = coalesce(leads.company, excluded.company),
      not_interested = leads.not_interested or excluded.not_interested,
      opted_out = leads.opted_out or excluded.opted_out,
      bounced = leads.bounced or excluded.bounced,
      last_event_at = greatest(leads.last_event_at, excluded.last_event_at);
  end if;
  return 'ok';
end $$;

-- One JSON snapshot of a cohort for the dashboard: teams with funnel counts, day+N window counts,
-- activity counts, campaigns, leads (company + stage only) and the last 60 events.
create or replace function tracking_snapshot(p_fork text) returns jsonb language sql stable as $$
  with c as (select * from cohorts where fork = p_fork),
  t as (select teams.*, count(*) over (partition by site) > 1 as dup_site
         from teams join c using (fork) where not hidden order by teams.id limit 150),
  launch as (select team_id, min(at) as first_send from events
             where team_id in (select id from t) and stage = 'contacted' group by team_id),
  lf as (select l.team_id,
           count(*) filter (where stage_rank >= 1) as leads,
           count(*) filter (where stage_rank >= 3) as contacted,
           count(*) filter (where stage_rank >= 4) as opened,
           count(*) filter (where stage_rank >= 5) as engaged,
           count(*) filter (where stage_rank >= 6) as replied,
           count(*) filter (where stage_rank >= 7) as interested,
           count(*) filter (where not_interested) as not_interested,
           count(*) filter (where opted_out) as opted_out,
           count(*) filter (where bounced) as bounced
         from leads l where team_id in (select id from t) group by l.team_id),
  -- day+N window: distinct leads reaching each stage within N days of the team's first send
  win as (select e.team_id,
           count(distinct lead_key) filter (where stage = 'contacted') as contacted,
           count(distinct lead_key) filter (where stage = 'engaged' and type in ('linkedinInviteAccepted','attracted')) as accepted,
           count(distinct lead_key) filter (where stage = 'replied') as replied,
           count(distinct lead_key) filter (where stage = 'interested') as interested,
           count(distinct lead_key) filter (where flag = 'not_interested') as not_interested,
           count(distinct lead_key) filter (where flag = 'opted_out') as opted_out
         from events e join launch using (team_id), c
         where e.at < launch.first_send + make_interval(days => c.review_days) and e.lead_key is not null
         group by e.team_id),
  act as (select team_id,
           count(*) filter (where type = 'emailsSent') as emails_sent,
           count(*) filter (where type = 'linkedinInviteDone') as li_invites,
           count(*) filter (where type = 'linkedinInviteAccepted') as li_accepted,
           count(*) filter (where type = 'linkedinSent') as li_messages,
           count(*) filter (where flag = 'third_party_reply') as third_party_replies,
           count(*) filter (where flag = 'failed') as failed
         from events where team_id in (select id from t) group by team_id)
  select jsonb_build_object(
    'fork', (select fork from c), 'review_days', (select review_days from c),
    'opens_at', (select opens_at from c), 'closes_at', (select closes_at from c),
    'generated_at', now(),
    'teams', coalesce((select jsonb_agg(jsonb_build_object(
        'site', t.site, 'name', t.name, 'key', t.site || '/' || t.id, 'dup_site', t.dup_site,
        'first_send', launch.first_send, 'last_event', t.last_event_at,
        'funnel', to_jsonb(lf) - 'team_id', 'window', to_jsonb(win) - 'team_id', 'activity', to_jsonb(act) - 'team_id',
        'campaigns', (select coalesce(jsonb_agg(jsonb_build_object('id', campaign_id, 'name', name, 'first_send', first_send_at)
                        order by first_send_at nulls last), '[]') from campaigns where team_id = t.id),
        'leads', (select coalesce(jsonb_agg(jsonb_build_object('company', company, 'campaign', campaign_id,
                        'stage', stage_name(stage_rank), 'not_interested', not_interested, 'opted_out', opted_out,
                        'bounced', bounced, 'last', last_event_at) order by stage_rank desc, last_event_at desc), '[]')
                  from (select * from leads where team_id = t.id order by stage_rank desc, last_event_at desc limit 300) x)
      ) order by t.name) from t left join lf on lf.team_id = t.id left join win on win.team_id = t.id
        left join act on act.team_id = t.id left join launch on launch.team_id = t.id), '[]'),
    'rejects', coalesce((select jsonb_agg(jsonb_build_object('site', site, 'reason', reason, 'n', n, 'last', last_at))
              from rejects where fork = p_fork), '[]'),
    'feed', coalesce((select jsonb_agg(jsonb_build_object('team', t.name, 'type', e.type, 'stage', e.stage,
              'flag', e.flag, 'at', e.at) order by e.at desc)
            from (select * from events where team_id in (select id from t) order by at desc limit 60) e
            join t on t.id = e.team_id), '[]'))
$$;

-- Deletes every team, event, lead, campaign and reject of cohorts past purge_at. The cohort row
-- stays (code hash and dates only, marked purged) so hooks teams forgot to remove keep getting 410.
create or replace function purge_due_cohorts() returns int language plpgsql security definer set search_path = public as $$
declare n int; begin
  delete from teams where fork in (select fork from cohorts where purge_at < now() and not purged);
  delete from rejects where fork in (select fork from cohorts where purge_at < now() and not purged);
  update cohorts set purged = true where purge_at < now() and not purged;
  get diagnostics n = row_count; return n;
end $$;

-- Lock everything down: no access through the public API keys. The edge function uses the
-- service role; the host reads through the Supabase connector (execute_sql) as the project owner.
alter table cohorts enable row level security;
alter table teams enable row level security;
alter table events enable row level security;
alter table campaigns enable row level security;
alter table leads enable row level security;
alter table rejects enable row level security;
revoke all on cohorts, teams, events, campaigns, leads, rejects from anon, authenticated;
revoke execute on function note_reject(text,text,text) from public, anon, authenticated;
revoke execute on function ingest_lemlist_event(text,text,text,text,jsonb) from public, anon, authenticated;
revoke execute on function tracking_snapshot(text) from public, anon, authenticated;
revoke execute on function purge_due_cohorts() from public, anon, authenticated;
grant execute on function ingest_lemlist_event(text,text,text,text,jsonb) to service_role;
