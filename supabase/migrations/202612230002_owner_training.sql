alter table public.tc356_outside drop constraint tc356_outside_check;
create or replace function public.approve_outside(p_members uuid[],p_target text,p_date date,p_provider text,p_evidence text)
returns integer language plpgsql security definer set search_path='' as $$
declare who uuid:=auth.uid(); n int;
begin
 if not exists(select from public.members where id=who and active and role='admin') then raise exception 'Admin required';end if;
 if p_date is null or not isfinite(p_date) or p_date>(now() at time zone 'America/Chicago')::date then raise exception 'Choose a completed date';end if;
 if p_target is null or (p_target !~ '^section:(0[1-9]|1[0-9]|2[01])$' and p_target not in ('module:accountability','module:behavior','module:chain','module:collapse','module:combustion','module:construction','module:control','module:coordination','module:education','module:entry','module:evidence','module:extinguishers','module:extrication','module:foam','module:hazmat','module:health','module:hose','module:ics','module:inspection','module:ladders','module:lighting','module:orientation','module:origin','module:outreach','module:planning','module:pump','module:radio','module:reports','module:respiratory','module:rope','module:salvage','module:search','module:streams','module:survival','module:systems','module:technical','module:testing','module:vehicle','module:ventilation','module:water','module:wildland')) then raise exception 'Select a section or module';end if;
 if coalesce(cardinality(p_members),0) not between 1 and 200 or
 (select count(*) from public.members where id=any(p_members) and active and (id<>who or public.academy_owner_access()))<>cardinality(p_members)
 then raise exception 'Select eligible active members once each';end if;
 insert into public.tc356_outside(learner,target,completed,provider,evidence,approved_by)
 select id,p_target,p_date,trim(p_provider),trim(p_evidence),who from unnest(p_members) id order by id;
 get diagnostics n=row_count;
 return n;
exception when unique_violation then raise exception 'Already approved for this date. No entries saved. Check the roster.';
end $$;
create or replace function public.reverse_outside(p_id uuid,p_reason text)
returns boolean language plpgsql security definer set search_path='' as $$
begin
 if not exists(select from public.members where id=auth.uid() and active and role='admin') or
 coalesce(length(trim(p_reason)),0) not between 3 and 600 then raise exception 'Admin and correction reason required';end if;
 update public.tc356_outside set revoked=clock_timestamp(),revoked_by=auth.uid(),reason=trim(p_reason)
 where id=p_id and (learner<>auth.uid() or (approved_by=auth.uid() and public.academy_owner_access())) and revoked is null;
 if not found then raise exception 'No active approval found';end if;
 return true;
end $$;
