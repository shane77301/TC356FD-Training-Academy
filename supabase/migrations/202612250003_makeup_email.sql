create extension if not exists pg_net;
create extension if not exists pg_cron;
revoke all on net.http_request_queue,net._http_response from public,anon,authenticated;

-- Only future notices created with an enabled sender qualify. Never replay old absences.
create table academy_private.makeup_mail(
 notice uuid primary key references public.tc356_makeups(id),
 state text not null default 'queued', attempts integer not null default 0,
 request_id bigint, next_try timestamptz not null default now()
);
revoke all on academy_private.makeup_mail from public,anon,authenticated;
create function academy_private.queue_makeup_mail() returns trigger
language plpgsql security definer set search_path='' as $$
begin
 if (select count(*) from vault.secrets where name in ('tc356_brevo_key','tc356_verified_from'))=2 then
  insert into academy_private.makeup_mail(notice) values(new.id);
 end if;
 return new;
exception when others then
 raise warning 'Makeup email unavailable. Dashboard notice retained.';
 return new;
end $$;
revoke all on function academy_private.queue_makeup_mail() from public,anon,authenticated;
create trigger makeup_email after insert on public.tc356_makeups
for each row execute function academy_private.queue_makeup_mail();

create function academy_private.send_makeup_mail() returns void
language plpgsql set search_path='' as $$
declare job record; api text; sender text; rid bigint;
begin
 if not pg_try_advisory_xact_lock(35677301) then return;end if;
 update academy_private.makeup_mail q set state=case
  when r.status_code between 200 and 299 then 'accepted'
  when r.status_code=429 then 'queued'
  when r.status_code between 400 and 499 then 'failed' else 'unknown' end
 from net._http_response r where q.state='sending' and r.id=q.request_id;
 update academy_private.makeup_mail set state='unknown' where state='sending' and next_try<=now();
 update academy_private.makeup_mail q set state=case when m.closed is not null then 'cancelled' else 'failed' end
 from public.tc356_makeups m where m.id=q.notice and q.state='queued'
 and (m.closed is not null or q.attempts>=4 or m.created<now()-interval '12 hours');
 if not exists(select from academy_private.makeup_mail where state='queued' and next_try<=now()) then return;end if;
 select decrypted_secret into api from vault.decrypted_secrets where name='tc356_brevo_key';
 select decrypted_secret into sender from vault.decrypted_secrets where name='tc356_verified_from';
 if nullif(api,'') is null or nullif(sender,'') is null then return;end if;
 for job in
  select m.*,u.email from academy_private.makeup_mail q join public.tc356_makeups m on m.id=q.notice
  join public.members a on a.id=m.learner and a.active
  join auth.users u on u.id=a.id and u.email_confirmed_at is not null and u.email is not null
  where q.state='queued' and q.next_try<=now() and m.closed is null
  order by m.created limit 2 for update of q,m skip locked
 loop
  rid:=net.http_post(url:='https://api.brevo.com/v3/smtp/email',
    headers:=jsonb_build_object('Content-Type','application/json','api-key',api),
    body:=jsonb_build_object('sender',jsonb_build_object('name','TC356 Training Academy','email',sender),
      'to',jsonb_build_array(jsonb_build_object('email',job.email)),
      'headers',jsonb_build_object('idempotencyKey',job.id::text),
      'subject','TC356 Training Academy • Class makeup needed',
      'textContent',format(E'You were marked absent for %s%s on %s.\n\nPlease contact your lieutenant to schedule a makeup or correct attendance.\n\nTC356 Training Academy\nhttps://tc356-training-academy.onrender.com/',
      job.topic,coalesce(' • Section '||job.section,''),to_char(job.started at time zone 'America/Chicago','FMMonth FMDD, YYYY'))),
    timeout_milliseconds:=10000);
  update academy_private.makeup_mail set state='sending',attempts=attempts+1,request_id=rid,
   next_try=now()+interval '5 minutes' where notice=job.id;
 end loop;
end $$;
revoke all on function academy_private.send_makeup_mail() from public,anon,authenticated;
-- Schedule only after sender verification. See STATION.md.
