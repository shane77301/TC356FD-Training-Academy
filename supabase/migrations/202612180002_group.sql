-- Link only explicitly attested full-section attendance to B1, preserving separate study and approvals.
create table public.tc356_class_sections(
 evidence bigint primary key references public.tc356_evidence(seq),
 section text not null check(section ~ '^(0[1-9]|1[0-9]|2[01])$')
);
alter table public.tc356_class_sections enable row level security;
revoke all on public.tc356_class_sections from public,anon,authenticated;
grant select on public.tc356_class_sections to authenticated;
create policy visible_attendance on public.tc356_class_sections for select to authenticated
 using(exists(select from public.tc356_evidence e where e.seq=evidence));

create function public.complete_station_section(p_module text,p_start timestamptz,p_minutes int,p_detail jsonb,p_attendance jsonb,p_section text)
returns uuid language plpgsql security definer set search_path='' as $$
declare
 batch uuid;
 mapping constant jsonb:='{"accountability": ["01"], "behavior": ["12"], "chain": ["01"], "collapse": ["21"], "combustion": ["12"], "construction": ["21"], "control": ["15"], "coordination": ["01", "15"], "education": ["09"], "entry": ["02"], "evidence": ["14"], "extinguishers": ["20"], "extrication": ["08"], "foam": ["06"], "hazmat": ["15"], "health": ["01", "16", "18"], "hose": ["04"], "ics": ["01"], "inspection": ["09"], "ladders": ["03"], "lighting": ["16"], "orientation": ["01"], "origin": ["14"], "outreach": ["09"], "planning": ["09"], "pump": ["10"], "radio": ["13"], "reports": ["13"], "respiratory": ["18"], "rope": ["19"], "salvage": ["05"], "search": ["08"], "streams": ["06"], "survival": ["16"], "systems": ["09", "11"], "technical": ["08"], "testing": ["04"], "vehicle": ["15"], "ventilation": ["07"], "water": ["10"], "wildland": ["17"]}';
begin
 if p_detail->>'both_lessons' is distinct from 'yes' or not coalesce((mapping->(p_detail->>'module')) ? p_section,false)
 then raise exception 'Confirm both lessons of a matching section';end if;
 if exists(select from jsonb_array_elements(p_attendance) a where a->>'assessment'='satisfactory') and p_detail->>'pass_verified' is distinct from 'yes' then raise exception 'Confirm each passing result';end if;
 batch:=public.record_station_class(p_module,p_start,p_minutes,p_detail||jsonb_build_object('completed_section',p_section),p_attendance);
 insert into public.tc356_class_sections(evidence,section)
 select seq,p_section from public.tc356_evidence where kind='classroom' and actor=auth.uid() and detail->>'session'=batch::text;
 if (select count(*) from public.tc356_evidence where kind='classroom' and actor=auth.uid() and detail->>'session'=batch::text)<>jsonb_array_length(p_attendance)
 then raise exception 'Roster incomplete';end if;
 return batch;
end $$;
revoke all on function public.complete_station_section(text,timestamptz,int,jsonb,jsonb,text) from public,anon;
grant execute on function public.complete_station_section(text,timestamptz,int,jsonb,jsonb,text) to authenticated;

create view public.tc356_group_progress with (security_invoker=true) as
 select distinct on (e.subject,c.section) e.subject as learner,c.section,e.started+make_interval(mins=>e.minutes) as completed,e.topic,e.detail->>'assessment' as assessment,e.detail->>'signature' as instructor,e.detail->>'review' as method
 from public.tc356_class_sections c join public.tc356_evidence e on e.seq=c.evidence
 where not exists(select from public.tc356_evidence v where v.parent=e.seq and v.kind in ('void','return'))
 order by e.subject,c.section,e.started desc,e.seq desc;
revoke all on public.tc356_group_progress from public,anon;
grant select on public.tc356_group_progress to authenticated;
create or replace function public.begin_section(p_section text) returns uuid language plpgsql security definer set search_path='' as $$
declare me uuid:=auth.uid(); packet uuid; items jsonb; number int;
begin
 if not exists(select from public.members where id=me and active) then raise exception 'Active membership required';end if;
 perform pg_advisory_xact_lock(hashtextextended(me::text,42));
 if (select count(*) from public.tc356_study where learner=me and version='B1' and left(lesson,2)=p_section)<>2 and not exists(select from public.tc356_group_progress where learner=me and section=p_section) then raise exception 'Complete both lessons before starting';end if;
 select id into packet from public.tc356_quizzes where learner=me and section=p_section and version='B1' and submitted is null;
 if found then return packet;end if;
 select coalesce(max(attempt),0)+1 into number from public.tc356_quizzes where learner=me and section=p_section and version='B1';
 -- Only include the completed section's tagged concepts and cases.
 with ranked as (
 select q.* from academy_private.exam_questions q
 join academy_private.section_map m on m.module=q.course_id
 where left(prompt,4)='['||p_section||'-'
 and jsonb_typeof(choices)='array' and choices ? correct
 )
 select jsonb_agg(jsonb_build_object('id',id::text,'module',course_id,'prompt',prompt,'choices',(select jsonb_agg(value order by random()) from jsonb_array_elements(choices))) order by random()) into items
 from ranked;
 if coalesce(jsonb_array_length(items),0)<2 then raise exception 'No section packet';end if;
 insert into public.tc356_quizzes(learner,section,questions,attempt) values(me,p_section,items,number) returning id into packet;
 return packet;
end $$;
