-- Local knowledge equivalencies only. No changes to exam attempts, skills or hours.
create table public.tc356_outside(
 id uuid primary key default gen_random_uuid(),
 learner uuid not null references public.members(id),
 target text not null,
 completed date not null,
 provider text not null check(length(trim(provider)) between 2 and 160),
 evidence text not null check(length(trim(evidence)) between 3 and 600),
 approved_by uuid not null references public.members(id),
 recorded timestamptz not null default clock_timestamp(),
 revoked timestamptz, revoked_by uuid references public.members(id), reason text,
 check(learner<>approved_by)
);
create unique index outside_current on public.tc356_outside(learner,target,completed) where revoked is null;
alter table public.tc356_outside enable row level security;
revoke all on public.tc356_outside from anon,authenticated,public;
grant select on public.tc356_outside to authenticated;
create policy outside_read on public.tc356_outside for select to authenticated using
 (academy_private.is_member() and (learner=auth.uid() or academy_private.is_staff()));

create function public.approve_outside(p_members uuid[],p_target text,p_date date,p_provider text,p_evidence text)
returns integer language plpgsql security definer set search_path='' as $$
declare who uuid:=auth.uid(); n int;
begin
 if not exists(select from public.members where id=who and active and role='admin') then raise exception 'Admin required';end if;
 if p_date is null or not isfinite(p_date) or p_date>(now() at time zone 'America/Chicago')::date then raise exception 'Choose a completed date';end if;
 if p_target is null or (p_target !~ '^section:(0[1-9]|1[0-9]|2[01])$' and p_target not in ('module:accountability','module:behavior','module:chain','module:collapse','module:combustion','module:construction','module:control','module:coordination','module:education','module:entry','module:evidence','module:extinguishers','module:extrication','module:foam','module:hazmat','module:health','module:hose','module:ics','module:inspection','module:ladders','module:lighting','module:orientation','module:origin','module:outreach','module:planning','module:pump','module:radio','module:reports','module:respiratory','module:rope','module:salvage','module:search','module:streams','module:survival','module:systems','module:technical','module:testing','module:vehicle','module:ventilation','module:water','module:wildland')) then raise exception 'Select a section or module';end if;
 if coalesce(cardinality(p_members),0) not between 1 and 200 or
 (select count(*) from public.members where id=any(p_members) and active and id<>who)<>cardinality(p_members)
 then raise exception 'Select other active members once each';end if;
 insert into public.tc356_outside(learner,target,completed,provider,evidence,approved_by)
 select id,p_target,p_date,trim(p_provider),trim(p_evidence),who from unnest(p_members) id order by id;
 get diagnostics n=row_count;
 return n;
exception when unique_violation then raise exception 'Already approved for this date. No entries saved. Check the roster.';
end $$;
create function public.reverse_outside(p_id uuid,p_reason text)
returns boolean language plpgsql security definer set search_path='' as $$
begin
 if not exists(select from public.members where id=auth.uid() and active and role='admin') or
 coalesce(length(trim(p_reason)),0) not between 3 and 600 then raise exception 'Admin and correction reason required';end if;
 update public.tc356_outside set revoked=clock_timestamp(),revoked_by=auth.uid(),reason=trim(p_reason)
 where id=p_id and learner<>auth.uid() and revoked is null;
 if not found then raise exception 'No active approval found';end if;
 return true;
end $$;
revoke all on function public.approve_outside(uuid[],text,date,text,text),public.reverse_outside(uuid,text) from public,anon;
grant execute on function public.approve_outside(uuid[],text,date,text,text),public.reverse_outside(uuid,text) to authenticated;

-- Section equivalence satisfies lesson prerequisites. Module-only entries never unlock a whole section.
create or replace view public.tc356_group_progress with (security_invoker=true) as
 select distinct on (learner,section) * from (
 select e.subject as learner,c.section,e.started+make_interval(mins=>e.minutes) as completed,e.topic,e.detail->>'assessment' as assessment,e.detail->>'signature' as instructor,e.detail->>'review' as method,false as outside
 from public.tc356_class_sections c join public.tc356_evidence e on e.seq=c.evidence
 where not exists(select from public.tc356_evidence v where v.parent=e.seq and v.kind in ('void','return'))
 union all
 select learner,right(target,2),(completed+time '12:00') at time zone 'America/Chicago',provider,'satisfactory','TC356 admin','Outside training',true
 from public.tc356_outside where revoked is null and target like 'section:%'
 ) sources order by learner,section,completed desc,outside desc;
grant select on public.tc356_group_progress to authenticated;
