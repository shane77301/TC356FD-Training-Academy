-- Fixed registration link only. An invitation confers no access.
create table academy_private.invitation_log (
 id uuid primary key default gen_random_uuid(),
 actor uuid not null,
 recipient_hash bytea not null,
 created_at timestamptz not null default now(),
 request_id bigint not null
);
alter table academy_private.invitation_log enable row level security;
revoke all on academy_private.invitation_log from public,anon,authenticated;

create function public.send_academy_invitation(p_email text) returns uuid
language plpgsql security definer set search_path='' as $$
declare
 who uuid := auth.uid();
 address text := lower(btrim(p_email));
 api text;
 sender text;
 rid bigint;
 ticket uuid := gen_random_uuid();
begin
 if not exists(select from public.members where id=who and active and role='admin') then
  raise exception 'Admin access required' using errcode='42501';
 end if;
 if address is null or length(address)>254 or address !~ '^[a-z0-9_+.%''-]+@[a-z0-9-]+([.][a-z0-9-]+)+$' then
  raise exception 'Invalid email' using errcode='22023';
 end if;
 perform pg_advisory_xact_lock(356,3001);
 if exists(select from academy_private.invitation_log where recipient_hash=sha256(convert_to(address,'UTF8')) and created_at>now()-interval '2 minutes')
 or (select count(*) from academy_private.invitation_log where created_at>now()-interval '24 hours')>=60 then
  raise exception 'Invitation limit reached' using errcode='PT429';
 end if;
 select decrypted_secret into api from vault.decrypted_secrets where name='tc356_brevo_key';
 select decrypted_secret into sender from vault.decrypted_secrets where name='tc356_verified_from';
 if nullif(api,'') is null or nullif(sender,'') is null then raise exception 'Sender unavailable'; end if;
 rid:=net.http_post(url:='https://api.brevo.com/v3/smtp/email',
  headers:=jsonb_build_object('Content-Type','application/json','api-key',api),
  body:=jsonb_build_object('sender',jsonb_build_object('name','TC356 Training Academy','email',sender),
  'to',jsonb_build_array(jsonb_build_object('email',address)),
  'headers',jsonb_build_object('idempotencyKey',ticket::text),
  'subject','TC356 Training Academy • New member invitation',
  'textContent',E'Welcome to the TC356 Training Academy!\n\nRegister here\nhttps://tc356-training-academy.onrender.com/#register\n\nCreate your own password and confirm your email. Sign in to finish your member profile and request department approval. Training opens after approval.\n\nIf you have questions, contact your lieutenant. If you received this by mistake, you can ignore this invitation.\n\nTrinity County 356 Fire Department'),timeout_milliseconds:=10000);
 insert into academy_private.invitation_log values(ticket,who,sha256(convert_to(address,'UTF8')),now(),rid);
 return ticket;
end $$;

create function public.academy_invitation_status(p_ticket uuid) returns text
language sql security definer set search_path='' as $$
 select case when r.status_code between 200 and 299 then 'accepted'
             when r.status_code between 400 and 499 then 'rejected'
             when r.id is null and i.created_at>now()-interval '1 minute' then 'pending'
             else 'unknown' end
 from academy_private.invitation_log i
 join public.members m on m.id=i.actor and m.active and m.role='admin'
 left join net._http_response r on r.id=i.request_id
 where i.actor=auth.uid() and i.id=p_ticket
$$;
revoke all on function public.send_academy_invitation(text),public.academy_invitation_status(uuid) from public,anon;
grant execute on function public.send_academy_invitation(text),public.academy_invitation_status(uuid) to authenticated;
