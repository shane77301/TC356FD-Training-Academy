create function academy_private.validate_tc356_result() returns trigger language plpgsql set search_path='' as $$
begin
 if new.kind='checklist' and new.detail ? 'exam' then
  if nullif(trim(new.detail->>'exam'),'') is null or coalesce((new.detail->>'attempt')::int,0)<1 or nullif(new.detail->>'date','') is null or (new.detail->>'date')::date>(now() at time zone 'America/Chicago')::date then raise exception 'Check exam, date and attempt';end if;
  if new.detail->>'exam' like 'TC356 %' then
   if jsonb_typeof(new.detail->'score') is distinct from 'number' or (new.detail->>'score')::numeric not between 0 and 100 or new.detail->>'result' is distinct from (case when (new.detail->>'score')::numeric>=80 then 'Pass' else 'Retest' end) then raise exception 'Check department grade';end if;
  elsif new.detail->>'exam' not in ('SFFMA I written','SFFMA I practical','SFFMA II written','SFFMA II practical') or coalesce(new.detail->>'result','') not in ('Pass','Retest') then raise exception 'Verify official record';end if;
  if new.detail->>'result'='Retest' and nullif(trim(new.detail->>'remediation'),'') is null then raise exception 'Remediation required';end if;
  if exists(select from public.tc356_evidence r where r.subject=new.subject and r.kind='checklist' and r.detail->>'exam'=new.detail->>'exam' and r.detail->>'attempt'=((new.detail->>'attempt')::int)::text and not exists(select from public.tc356_evidence v where v.parent=r.seq and v.kind in ('void','return'))) then raise exception 'Attempt already recorded';end if;
 elsif new.kind='approve' and exists(select from public.tc356_evidence r where r.seq=new.parent and r.detail->>'result'='Retest') then raise exception 'A retest cannot be approved as a pass';end if;
 return new;
end $$;
revoke all on function academy_private.validate_tc356_result() from public,anon,authenticated;
create trigger validate_tc356_result before insert on public.tc356_evidence for each row execute function academy_private.validate_tc356_result();
