-- Separate TC356 ledger. No mutation of prior records or account / exam permissions.
create table public.tc356_evidence(
 seq bigint generated always as identity primary key,
 subject uuid not null references public.members(id),
 actor uuid not null default auth.uid() references public.members(id),
 recorded_at timestamptz not null default clock_timestamp(),
 kind text not null check(kind in ('online','classroom','practical','external','objective','fleet','checklist','ack','approve','return','void')),
 parent bigint references public.tc356_evidence(seq),
 topic text not null check(length(trim(topic)) between 1 and 250),
 started timestamptz,
 minutes integer not null default 0 check(minutes between 0 and 1440),
 detail jsonb not null check(jsonb_typeof(detail)='object' and octet_length(detail::text)<60000)
);
create index tc356_subject on public.tc356_evidence(subject,seq);
create index tc356_related on public.tc356_evidence(parent,kind);
create unique index tc356_one_decision on public.tc356_evidence(parent) where kind in ('approve','return');
create unique index tc356_unique_action on public.tc356_evidence(parent,kind) where parent is not null;
alter table public.tc356_evidence enable row level security;
revoke all on public.tc356_evidence from public,anon,authenticated;
grant select on public.tc356_evidence to authenticated;
create policy evidence_read on public.tc356_evidence for select to authenticated using (
 (select academy_private.is_member()) and
 (subject=(select auth.uid()) or kind='fleet' or (select academy_private.is_staff()))
);
create function public.record_tc356(p_member uuid,p_kind text,p_topic text,p_detail jsonb,p_start timestamptz default null,p_minutes int default 0,p_parent bigint default null)
returns bigint language plpgsql security definer set search_path='' as $$
declare
 caller uuid:=auth.uid(); access_role text; original public.tc356_evidence; result bigint;
begin
 select role into access_role from public.members where id=caller and active;
 if access_role is null or not exists(select 1 from public.members where id=p_member and active) then raise exception 'Active membership required';end if;
 if nullif(trim(p_detail->>'signature'),'') is null then raise exception 'Signature required';end if;
 perform pg_advisory_xact_lock(hashtextextended(p_member::text,42));
 if p_kind in ('approve','return','ack','void') then
  select * into original from public.tc356_evidence where seq=p_parent and subject=p_member and kind in ('objective','online','classroom','external','practical','checklist');
  if not found or exists(select 1 from public.tc356_evidence where parent=p_parent and kind='void') then raise exception 'Select an active record';end if;
  p_topic:=original.topic;
  if p_kind='ack' then
   if caller<>p_member or original.kind<>'practical' then raise exception 'Member acknowledgment only';end if;
  else
   if caller=p_member or access_role not in ('admin','instructor') then raise exception 'Independent reviewer required';end if;
   if p_kind='void' and access_role<>'admin' then raise exception 'Admin correction required';end if;
   if nullif(trim(p_detail->>'reason'),'') is null then raise exception 'Enter review notes';end if;
  end if;
  if p_kind='approve' then
   if original.kind='online' then raise exception 'Independent study cannot earn training credit';end if;
   if p_detail->>'verified' is distinct from 'yes' then raise exception 'Verify evidence and authorization';end if;
   if original.kind='practical' and (original.detail->>'result' is distinct from 'satisfactory' or not exists(select 1 from public.tc356_evidence where parent=p_parent and kind='ack')) then raise exception 'Satisfactory evaluation and member acknowledgment required';end if;
   if exists(select 1 from public.tc356_evidence r join public.tc356_evidence a on a.parent=r.seq and a.kind='approve'
     where r.subject=p_member and not exists(select 1 from public.tc356_evidence v where v.parent=r.seq and v.kind='void')
     and ((original.minutes>0 and r.minutes>0 and tstzrange(r.started,r.started+make_interval(mins=>r.minutes),'[)') && tstzrange(original.started,original.started+make_interval(mins=>original.minutes),'[)'))
       or (r.kind=original.kind and lower(trim(r.topic))=lower(trim(original.topic)) and (original.kind in ('objective','checklist') or (original.started at time zone 'UTC')::date=(r.started at time zone 'UTC')::date))
       or (original.kind='external' and r.kind='external' and r.detail->>'certificate'=original.detail->>'certificate'))) then raise exception 'Duplicate or overlapping credit. Correct prior evidence first.';end if;
  end if;
 elsif p_parent is not null then raise exception 'Invalid parent';
 elsif p_kind='fleet' then
  if access_role<>'admin' or caller<>p_member or p_topic not in ('Engine 1','Rescue 1','Tanker 1','Brush 1','Brush 2','Brush 3') or nullif(trim(p_detail->>'source'),'') is null then raise exception 'Admin and verified apparatus source required';end if;
 elsif p_kind in ('practical','objective','classroom','checklist') then
  if access_role not in ('admin','instructor') or caller=p_member then raise exception 'Instructor for another member required';end if;
  if nullif(trim(p_detail->>'basis'),'') is null or nullif(trim(p_detail->>'qualification'),'') is null then raise exception 'Documentation and qualifications required';end if;
  if p_kind='classroom' and p_detail->>'controlled' is distinct from 'yes' then raise exception 'Controlled instruction required';end if;
  if p_kind='practical' then
   if nullif(trim(p_detail->>'equipment'),'') is null or nullif(trim(p_detail->>'unit'),'') is null or nullif(trim(p_detail->>'critical'),'') is null or
    nullif(trim(p_detail->>'instructor'),'') is null or nullif(trim(p_detail->>'member'),'') is null or
    p_detail->>'result' is null or p_detail->>'result' not in ('satisfactory','unsatisfactory') or
    jsonb_typeof(p_detail->'steps') is distinct from 'object' or p_detail->'steps'='{}'::jsonb then raise exception 'Incomplete practical record';end if;
   if p_detail->>'result'='satisfactory' and (p_detail->>'critical' <> 'clear' or exists(select from jsonb_each_text(p_detail->'steps') where value<>'S')) then raise exception 'All steps must pass';end if;
   if p_detail->>'result'='unsatisfactory' and nullif(trim(p_detail->>'remediation'),'') is null then raise exception 'Document remediation';end if;
   if nullif(p_detail->>'file','') is not null and not exists(select from storage.objects where bucket_id='tc356-signed' and name=p_detail->>'file' and split_part(name,'/',1)=p_member::text and owner_id=caller::text) then raise exception 'Signed sheet missing';end if;
   p_detail:=p_detail||jsonb_build_object('attempt',1+(select count(*) from public.tc356_evidence where subject=p_member and topic=p_topic and kind='practical'));
  end if;
 elsif p_kind in ('external','online') then
  if p_member<>caller then raise exception 'Submit your own record';end if;
  if p_kind='external' and not exists(select from public.external_training_records e where e.user_id=caller and e.id::text=p_detail->>'certificate' and e.status='verified' and e.hours*60>=p_minutes) then raise exception 'Approved certificate and valid duration required';end if;
 else raise exception 'Unknown event';end if;
 if p_kind in ('online','external','practical','classroom') then
  if p_start is null or p_minutes<1 or p_start+make_interval(mins=>p_minutes)>clock_timestamp() then raise exception 'Record actual completed time only';end if;
 else p_start:=null;p_minutes:=0;end if;
 insert into public.tc356_evidence(subject,actor,kind,parent,topic,started,minutes,detail)
 values(p_member,caller,p_kind,p_parent,trim(p_topic),p_start,p_minutes,p_detail) returning seq into result;
 return result;
end $$;
revoke all on function public.record_tc356(uuid,text,text,jsonb,timestamptz,int,bigint) from public,anon;
grant execute on function public.record_tc356(uuid,text,text,jsonb,timestamptz,int,bigint) to authenticated;
insert into storage.buckets(id,name,public,file_size_limit,allowed_mime_types) values
('tc356-signed','tc356-signed',false,10485760,array['application/pdf','image/png','image/jpeg']),
('tc356-apparatus','tc356-apparatus',false,8388608,array['image/jpeg','image/png','image/webp','application/pdf']);
create policy tc_files_read on storage.objects for select to authenticated using (
 (bucket_id='tc356-apparatus' and academy_private.is_member()) or
 (bucket_id='tc356-signed' and academy_private.is_member() and (split_part(name,'/',1)=auth.uid()::text or academy_private.is_staff())));
create policy tc_files_write on storage.objects for insert to authenticated with check (
 (bucket_id='tc356-apparatus' and academy_private.is_admin()) or
 (bucket_id='tc356-signed' and exists(select from public.members where id=auth.uid() and active and role in ('instructor','admin')) and split_part(name,'/',1)<>auth.uid()::text));
