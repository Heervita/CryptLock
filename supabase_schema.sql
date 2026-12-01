-- CRYPTLOCK database schema.
-- Paste this into Supabase -> SQL Editor -> New query -> Run.
-- Only metadata is stored. No passwords, keys, salts or file contents.

create table if not exists public.file_operations (
    id          bigint generated always as identity primary key,
    file_name   text        not null,
    operation   text        not null check (operation in ('LOCK', 'UNLOCK', 'COMPARE')),
    algorithm   text        not null,
    file_size   bigint      not null default 0,
    status      text        not null check (status in ('SUCCESS', 'FAILED')),
    details     text,
    created_at  timestamptz not null default now()
);

create table if not exists public.security_logs (
    id          bigint generated always as identity primary key,
    event_type  text        not null,
    severity    text        not null check (severity in ('INFO', 'WARNING', 'CRITICAL')),
    message     text        not null,
    created_at  timestamptz not null default now()
);

-- Row Level Security: the desktop app uses the public "anon" key, so we allow
-- only INSERT and SELECT. Nobody can edit or delete history with that key.
alter table public.file_operations enable row level security;
alter table public.security_logs  enable row level security;

create policy "anon insert operations" on public.file_operations for insert to anon with check (true);
create policy "anon read operations"   on public.file_operations for select to anon using (true);
create policy "anon insert logs"       on public.security_logs  for insert to anon with check (true);
create policy "anon read logs"         on public.security_logs  for select to anon using (true);
