-- Instructor projector access is separate from general membership.
create table academy_private.classroom_secret(singleton boolean primary key default true check(singleton),material text not null);
revoke all on academy_private.classroom_secret from public,authenticated,anon;
insert into academy_private.classroom_secret(material) values(replace(gen_random_uuid()::text||gen_random_uuid()::text,'-',''));
create function public.station_material_key() returns text language sql stable security definer set search_path='' as $$
 select material from academy_private.classroom_secret where exists(select from public.members where id=auth.uid() and active and role in ('instructor','admin'))
$$;
revoke all on function public.station_material_key() from public,anon;
grant execute on function public.station_material_key() to authenticated;

create unique index tc356_batch_attendance on public.tc356_evidence(subject,(detail->>'session')) where kind='classroom' and detail ? 'session';
create function public.record_station_class(p_module text,p_start timestamptz,p_minutes integer,p_detail jsonb,p_attendance jsonb)
returns uuid language plpgsql security definer set search_path='' as $$
declare rowdata jsonb; session_id uuid:=gen_random_uuid(); student uuid; fieldname text;
begin
 if not exists(select from public.members where id=auth.uid() and active and role in ('admin','instructor')) then raise exception 'Instructor required';end if;
 if jsonb_typeof(p_attendance) is distinct from 'array' or jsonb_array_length(p_attendance)=0 then raise exception 'Select attendees';end if;
 if p_detail->>'controlled' is distinct from 'yes' or p_minutes is null or p_minutes<1 or p_start is null then raise exception 'Actual controlled session required';end if;
 foreach fieldname in array array['chief','coordinator','basis','qualification','signature','location','review'] loop
  if nullif(trim(p_detail->>fieldname),'') is null then raise exception 'Missing %',fieldname;end if;
 end loop;
 if p_detail->>'module' is null or p_detail->>'module' not in ('orientation','chain','radio','accountability','health','survival','lighting','respiratory','behavior','combustion','construction','entry','ladders','rope','hose','streams','water','extinguishers','search','ventilation','control','salvage','wildland','origin','education','hazmat','ics','coordination','reports','testing','foam','extrication','vehicle','technical','inspection','outreach','planning','systems','evidence','collapse','pump') then raise exception 'Select a module';end if;
 for rowdata in select value from jsonb_array_elements(p_attendance) order by value->>'member' loop
  student:=(rowdata->>'member')::uuid;
  if rowdata->>'assessment' is null or rowdata->>'assessment' not in ('satisfactory','retest','pending') then raise exception 'Select a result for each attendee';end if;
  if nullif(trim(rowdata->>'notes'),'') is null then raise exception 'Provide individual assessment evidence';end if;
  perform pg_advisory_xact_lock(hashtextextended(student::text,42));
  if exists(select from public.tc356_evidence e where subject=student and kind='classroom' and started=p_start and not exists(select from public.tc356_evidence v where v.parent=e.seq and v.kind in ('void','return'))) then raise exception 'Attendance already recorded for this time';end if;
  perform public.record_tc356(student,'classroom',p_module,p_detail||jsonb_build_object('session',session_id,'assessment',rowdata->>'assessment','notes',rowdata->>'notes'),p_start,p_minutes);
 end loop;
 return session_id;
end $$;
revoke all on function public.record_station_class(text,timestamptz,integer,jsonb,jsonb) from public,anon;
grant execute on function public.record_station_class(text,timestamptz,integer,jsonb,jsonb) to authenticated;
create function academy_private.validate_station_credit() returns trigger language plpgsql set search_path='' as $$
begin
 if new.kind='approve' and exists(select from public.tc356_evidence c where c.seq=new.parent and c.kind='classroom' and c.detail ? 'session' and c.detail->>'assessment' is distinct from 'satisfactory') then raise exception 'Assessment pending or retest required';end if;
 return new;
end $$;
revoke all on function academy_private.validate_station_credit() from public,anon,authenticated;
create trigger validate_station_credit before insert on public.tc356_evidence for each row execute function academy_private.validate_station_credit();
