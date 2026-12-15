-- One supervised local module test per packet. Only the instructor receives the prompts.
create table academy_private.module_packet(
 id uuid primary key default gen_random_uuid(), examiner uuid not null, student uuid not null,
 course text not null, items bigint[] not null, created timestamptz not null default now(), result bigint unique references public.tc356_evidence(seq)
);
revoke all on academy_private.module_packet from public,authenticated,anon;
create function public.station_exam(p_student uuid,p_course text) returns jsonb language plpgsql security definer set search_path='' as $$
declare ids bigint[]; packet uuid;
begin
 if auth.uid()=p_student or not exists(select from public.members where id=auth.uid() and active and role in ('instructor','admin')) or not exists(select from public.members where id=p_student and active) then raise exception 'Authorized examiner and separate active member required';end if;
 select array_agg(id) into ids from (select id from academy_private.exam_questions where course_id=p_course order by random() limit 10) t;
 if cardinality(ids) is distinct from 10 then raise exception 'Insufficient bank';end if;
 insert into academy_private.module_packet(examiner,student,course,items) values(auth.uid(),p_student,p_course,ids) returning id into packet;
 return jsonb_build_object('packet',packet,'items',(select jsonb_agg(jsonb_build_object('id',q.id::text,'prompt',q.prompt,'choices',(select jsonb_agg(value order by random()) from jsonb_array_elements(q.choices))) order by array_position(ids,q.id)) from academy_private.exam_questions q where q.id=any(ids)));
end $$;
create function public.grade_station_exam(p_packet uuid,p_responses jsonb,p_signature text,p_qualification text,p_title text,p_revision text)
returns jsonb language plpgsql security definer set search_path='' as $$
declare packet academy_private.module_packet; score int; attempt int; label text; saved bigint; missed jsonb;
begin
 select * into packet from academy_private.module_packet where id=p_packet and examiner=auth.uid() and result is null and created>now()-interval '8 hours' for update;
 if not found then raise exception 'Packet closed or expired';end if;
 if (select count(*) from academy_private.exam_questions q where id=any(packet.items) and course_id=packet.course and choices ? (p_responses->>id::text))<>10 then raise exception 'Answer all ten questions';end if;
 select 10*count(*) filter(where correct=p_responses->>id::text),coalesce(jsonb_agg(array_position(packet.items,id)) filter(where correct<>p_responses->>id::text),'[]'::jsonb) into score,missed from academy_private.exam_questions where id=any(packet.items);
 perform pg_advisory_xact_lock(hashtextextended(packet.student::text,42));
 if p_title is distinct from ('{"accountability":"Accountability","behavior":"Fire behavior and heat transfer","chain":"Chain of Command","collapse":"Structural instability and collapse awareness","combustion":"Combustion chemistry and flammable ranges","construction":"Building construction and fire spread","control":"Fire control and live training readiness","coordination":"Incident coordination and transfer","education":"Fire and life safety education","entry":"Access assessment and door control","evidence":"Fire scene observations and evidence","extinguishers":"Portable extinguisher selection","extrication":"Vehicle rescue and technical rescue support","foam":"Foam principles and environmental safeguards","hazmat":"Hazardous materials recognition and isolation","health":"Health, accountability and rehabilitation","hose":"Hose and Nozzle Operations","ics":"Incident Command","inspection":"Fire safety surveys and public outreach","ladders":"Ground ladder anatomy and placement","lighting":"Scene lighting and electrical safety","orientation":"Department organization and readiness","origin":"Origin observations and scene preservation","outreach":"Public demonstrations and home safety","planning":"Preincident surveys and sketches","pump":"Pump Operations","radio":"Communications","reports":"Incident reporting and resource requests","respiratory":"Protective clothing and SCBA","rope":"Rope selection, inspection and knots","salvage":"Salvage and overhaul","search":"Search, orientation and victim care","streams":"Fire streams and water application theory","survival":"Firefighter survival and emergency communications","systems":"Building fire protection systems","technical":"Technical rescue awareness and support","testing":"Hose service testing and records","vehicle":"Vehicle fires and special hazards","ventilation":"Ventilation and coordinated openings","water":"Rural Water Supply","wildland":"Wildland fire awareness and LCES"}'::jsonb->>packet.course) or p_title is null then raise exception 'Module title mismatch';end if;
 label:='TC356 module • '||p_title;
 select coalesce(max((detail->>'attempt')::int),0)+1 into attempt from public.tc356_evidence where subject=packet.student and kind='checklist' and detail->>'exam'=label;
 saved:=public.record_tc356(packet.student,'checklist',label||' • '||attempt,jsonb_build_object('signature',p_signature,'qualification',p_qualification,'basis','Supervised local test '||p_packet,'exam',label,'module',packet.course,'revision',p_revision,'score',score,'attempt',attempt,'date',(now() at time zone 'America/Chicago')::date,'result',case when score>=80 then 'Pass' else 'Retest' end,'missed',missed,'remediation',case when score<80 then 'Review missed items with instructor and complete another supervised test.' else 'Discuss missed items with instructor.' end));
 update academy_private.module_packet set result=saved where id=p_packet;
 return jsonb_build_object('score',score,'attempt',attempt,'missed',missed,'record',saved);
end $$;
revoke all on function public.station_exam(uuid,text), public.grade_station_exam(uuid,jsonb,text,text,text,text) from public,anon;
grant execute on function public.station_exam(uuid,text), public.grade_station_exam(uuid,jsonb,text,text,text,text) to authenticated;
