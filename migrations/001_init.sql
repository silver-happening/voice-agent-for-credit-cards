create table if not exists conversations (
  id text primary key,
  session_id text not null,
  started_at timestamptz not null default now(),
  ended_at timestamptz,
  status text not null default 'active',
  outcome text,
  recommended_card text,
  llm_mode text not null default 'local',
  summary text
);

create index if not exists conversations_session_started_idx
  on conversations (session_id, started_at desc);

create table if not exists messages (
  id text primary key,
  conversation_id text not null references conversations (id),
  role text not null,
  content text not null,
  created_at timestamptz not null default now(),
  stt_ms integer,
  llm_ms integer,
  tts_ms integer,
  source text,
  meta text
);

create index if not exists messages_conversation_created_idx
  on messages (conversation_id, created_at);

create table if not exists customer_profiles (
  conversation_id text primary key references conversations (id),
  name text,
  email text,
  phone text,
  income_band text,
  credit_band text,
  monthly_spend text,
  top_categories text,
  travel_frequency text,
  employment text,
  housing text,
  goal text,
  fee_preference text,
  interest_level text,
  preferred_card text,
  callback_window text,
  application_status text not null default 'none',
  objections text,
  notes text,
  updated_at timestamptz not null default now()
);

create table if not exists call_evals (
  conversation_id text primary key references conversations (id),
  scored_at timestamptz not null default now(),
  turns integer not null default 0,
  duration_sec integer not null default 0,
  profile_completeness double precision not null default 0,
  needs_discovered boolean not null default false,
  card_pitched boolean not null default false,
  fees_explained boolean not null default false,
  rewards_explained boolean not null default false,
  eligibility_explained boolean not null default false,
  objection_detected boolean not null default false,
  objection_handled boolean not null default false,
  interest_captured boolean not null default false,
  application_started boolean not null default false,
  callback_scheduled boolean not null default false,
  faq_grounded boolean not null default false,
  compliance_ok boolean not null default true,
  latency_stt_ms integer,
  latency_llm_ms integer,
  latency_tts_ms integer,
  quality_score double precision not null default 0,
  judge_source text not null default 'heuristic',
  judge_notes text,
  rubric text,
  outcome text
);
