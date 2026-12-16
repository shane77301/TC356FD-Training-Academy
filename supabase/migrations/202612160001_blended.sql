-- Independent knowledge records. No award of hours, official credit or skill passes.
create table public.tc356_study(
 learner uuid references public.members(id) not null,
 lesson text not null check(lesson ~ '^(0[1-9]|1[0-9]|2[01])[AB]$'),
 version text not null default 'B1',
 completed timestamptz not null default clock_timestamp(),
 reflection text not null check(length(trim(reflection)) between 10 and 2400),
 primary key(learner,lesson,version)
);
create table public.tc356_quizzes(
 id uuid primary key default gen_random_uuid(), learner uuid not null references public.members(id),
 section text not null check(section ~ '^(0[1-9]|1[0-9]|2[01])$'),
 version text not null default 'B1', attempt int not null,
 started timestamptz not null default clock_timestamp(), submitted timestamptz,
 questions jsonb not null, answers jsonb, score numeric, passed boolean,
 unique(learner,section,version,attempt)
);
create unique index tc356_quiz_open on public.tc356_quizzes(learner,section,version) where submitted is null;
create table public.tc356_quiz_reviews(
 seq bigint generated always as identity primary key, quiz uuid not null references public.tc356_quizzes(id),
 reviewer uuid not null references public.members(id), reviewed timestamptz not null default clock_timestamp(),
 decision text not null check(decision in ('reviewed','knowledge','remediate','withdraw')),
 signature text not null check(length(trim(signature)) between 2 and 120),
 notes text not null check(length(trim(notes)) between 3 and 2400)
);
alter table public.tc356_study enable row level security;
alter table public.tc356_quizzes enable row level security;
alter table public.tc356_quiz_reviews enable row level security;
revoke all on public.tc356_study,public.tc356_quizzes,public.tc356_quiz_reviews from public,anon,authenticated;
grant select on public.tc356_study,public.tc356_quizzes,public.tc356_quiz_reviews to authenticated;
create policy study_reader on public.tc356_study for select to authenticated using (academy_private.is_member() and (learner=auth.uid() or academy_private.is_staff()));
create policy quiz_reader on public.tc356_quizzes for select to authenticated using (academy_private.is_member() and (learner=auth.uid() or academy_private.is_staff()));
create policy review_reader on public.tc356_quiz_reviews for select to authenticated using (exists(select from public.tc356_quizzes where id=quiz));
create table academy_private.section_map(module text primary key,sections text[] not null);
create table academy_private.skill_map(skill text primary key,section text not null,live boolean not null);
revoke all on academy_private.section_map,academy_private.skill_map from public,anon,authenticated;
insert into academy_private.section_map values ('accountability','{01}'),('behavior','{12}'),('chain','{01}'),('collapse','{21}'),('combustion','{12}'),('construction','{21}'),('control','{15}'),('coordination','{01,15}'),('education','{09}'),('entry','{02}'),('evidence','{14}'),('extinguishers','{20}'),('extrication','{08}'),('foam','{06}'),('hazmat','{15}'),('health','{01,16,18}'),('hose','{04}'),('ics','{01}'),('inspection','{09}'),('ladders','{03}'),('lighting','{16}'),('orientation','{01}'),('origin','{14}'),('outreach','{09}'),('planning','{09}'),('pump','{10}'),('radio','{13}'),('reports','{13}'),('respiratory','{18}'),('rope','{19}'),('salvage','{05}'),('search','{08}'),('streams','{06}'),('survival','{16}'),('systems','{09,11}'),('technical','{08}'),('testing','{04}'),('vehicle','{15}'),('ventilation','{07}'),('water','{10}'),('wildland','{17}');
insert into academy_private.skill_map values ('3-5','13',false),('3-7','13',false),('3-9','13',false),('3-13','20',true),('3-15','20',true),('3-17','20',true),('3-19','01',false),('3-21','02',false),('3-25','02',false),('3-28','02',false),('3-31','02',false),('3-38','11',false),('3-40','11',false),('3-42','02',false),('3-44','04',false),('3-46','04',false),('3-48','04',false),('3-50','04',false),('3-53','04',false),('3-55','04',false),('3-58','04',false),('3-60','04',false),('3-63','04',false),('3-66','04',false),('3-74','03',false),('3-76','03',false),('3-78','03',false),('3-80','03',false),('3-82','03',false),('3-84','03',false),('3-86','03',false),('3-88','03',false),('3-90','03',false),('3-92','03',false),('3-94','03',false),('3-96','03',false),('3-98','03',false),('3-101','03',false),('3-103','03',false),('3-105','15',true),('3-107','15',true),('3-109','15',true),('3-111','15',true),('3-113','15',true),('3-115','17',true),('3-125','05',false),('3-127','14',false),('3-129','18',false),('3-133','18',false),('3-148','19',false),('3-150','19',false),('3-153','19',false),('3-155','19',false),('3-158','19',false),('3-161','08',false),('3-163','08',false),('3-165','08',false),('3-168','08',false),('3-171','16',false),('3-173','16',false),('3-175','16',false),('3-177','16',false),('3-180','16',false),('3-182','16',false),('3-184','16',false),('3-186','16',false),('3-191','05',false),('3-193','05',false),('3-195','05',false),('3-197','05',false),('3-199','05',false),('3-201','05',false),('3-203','05',false),('3-205','05',false),('3-207','05',false),('3-210','05',false),('3-212','18',false),('3-214','18',false),('3-216','18',false),('3-218','18',false),('3-220','18',false),('3-222','18',false),('3-224','18',false),('3-226','18',false),('3-228','18',false),('3-230','18',false),('3-232','07',false),('3-234','07',false),('3-236','07',false),('3-238','10',false),('3-241','10',false),('3-244','10',false),('4-1','09',false),('4-3','06',false),('4-5','06',false),('4-7','04',false),('4-10','01',false),('4-12','15',true),('4-14','15',true),('4-16','15',true),('4-18','02',false),('4-20','09',false),('4-22','13',false),('4-24','08',false),('4-26','08',false),('4-28','08',false),('4-30','08',false),('4-32','09',false);
create function public.study_complete(p_lesson text,p_reflection text) returns void language plpgsql security definer set search_path='' as $$
begin
 if not exists(select from public.members where id=auth.uid() and active) then raise exception 'Active membership required';end if;
 insert into public.tc356_study(learner,lesson,reflection) values(auth.uid(),p_lesson,p_reflection) on conflict do nothing;
end $$;
create function public.begin_section(p_section text) returns uuid language plpgsql security definer set search_path='' as $$
declare me uuid:=auth.uid(); packet uuid; items jsonb; number int;
begin
 if not exists(select from public.members where id=me and active) then raise exception 'Active membership required';end if;
 perform pg_advisory_xact_lock(hashtextextended(me::text,42));
 if (select count(*) from public.tc356_study where learner=me and version='B1' and left(lesson,2)=p_section)<>2 then raise exception 'Complete both lessons before starting';end if;
 select id into packet from public.tc356_quizzes where learner=me and section=p_section and version='B1' and submitted is null;
 if found then return packet;end if;
 select coalesce(max(attempt),0)+1 into number from public.tc356_quizzes where learner=me and section=p_section and version='B1';
 -- Exhaust the objective-tagged pool, then sample related module application items.
 with candidates as (
 select q.*,left(prompt,4)='['||p_section||'-' as direct
 from academy_private.exam_questions q join academy_private.section_map m on m.module=q.course_id
 where left(prompt,4)='['||p_section||'-' or (p_section=any(m.sections) and prompt not like '[%')
 ), ranked as (
 select *,row_number() over(partition by direct order by random()) as ord from candidates where jsonb_typeof(choices)='array' and choices ? correct
 )
 select jsonb_agg(jsonb_build_object('id',id::text,'module',course_id,'prompt',prompt,'choices',(select jsonb_agg(value order by random()) from jsonb_array_elements(choices))) order by random()) into items
 from ranked where direct or ord<=6;
 if coalesce(jsonb_array_length(items),0)<2 then raise exception 'No section packet';end if;
 insert into public.tc356_quizzes(learner,section,questions,attempt) values(me,p_section,items,number) returning id into packet;
 return packet;
end $$;
create function public.submit_section(p_id uuid,p_answers jsonb) returns numeric language plpgsql security definer set search_path='' as $$
declare packet public.tc356_quizzes; results jsonb; n int; hits int; grade numeric;
begin
 if not exists(select from public.members where id=auth.uid() and active) then raise exception 'Active membership required';end if;
 select * into packet from public.tc356_quizzes where learner=auth.uid() and id=p_id and submitted is null for update;
 if not found then raise exception 'No open attempt';end if;
 n:=jsonb_array_length(packet.questions);
 select jsonb_agg(jsonb_build_object('id',x->>'id','answer',p_answers->>(x->>'id'),'ok',(p_answers->>(x->>'id'))=q.correct) order by ord),
 count(*) filter(where (p_answers->>(x->>'id'))=q.correct) into results,hits
 from jsonb_array_elements(packet.questions) with ordinality t(x,ord) join academy_private.exam_questions q on q.id=(x->>'id')::bigint
 where q.prompt=x->>'prompt' and (x->'choices') ? (p_answers->>(x->>'id')) and (x->'choices') ? q.correct;
 if jsonb_array_length(results) is distinct from n then raise exception 'Select one valid answer for every question';end if;
 grade:=round(100.0*hits/n,2);
 update public.tc356_quizzes set submitted=clock_timestamp(),answers=results,score=grade,passed=(hits*100>=80*n) where id=p_id;
 return grade;
end $$;
create function public.review_section(p_id uuid,p_decision text,p_signature text,p_notes text) returns void language plpgsql security definer set search_path='' as $$
declare packet public.tc356_quizzes; r text;
begin
 select role into r from public.members where id=auth.uid() and active;
 select * into packet from public.tc356_quizzes where id=p_id and submitted is not null for update;
 if not found or packet.learner=auth.uid() or r is null or r not in ('admin','instructor','command') then raise exception 'Separate staff reviewer required';end if;
 if p_decision in ('knowledge','withdraw') and r not in ('admin','instructor') then raise exception 'Evaluator required';end if;
 if p_decision='knowledge' and (not packet.passed or exists(select from public.tc356_quizzes where learner=packet.learner and section=packet.section and attempt>packet.attempt and submitted is not null)) then raise exception 'Latest completed attempt must pass';end if;
 insert into public.tc356_quiz_reviews(quiz,reviewer,decision,signature,notes) values(p_id,auth.uid(),p_decision,p_signature,p_notes);
end $$;
revoke all on function public.study_complete(text,text),public.begin_section(text),public.submit_section(uuid,jsonb),public.review_section(uuid,text,text,text) from public,anon;
grant execute on function public.study_complete(text,text),public.begin_section(text),public.submit_section(uuid,jsonb),public.review_section(uuid,text,text,text) to authenticated;
create function academy_private.station_preparation() returns trigger language plpgsql security definer set search_path='' as $$
declare needed text; fire boolean; passed_test uuid;
begin
 if tg_table_name='module_packet' then
  if not exists(select from academy_private.section_map where module=new.course) or exists(
   select from academy_private.section_map m,unnest(m.sections) s where m.module=new.course and
   (select count(*) from public.tc356_study where learner=new.student and left(lesson,2)=s and version='B1')<2
  ) then raise exception 'Member must finish the related section lessons before testing';end if;
  return new;
 end if;
 if new.kind<>'practical' then return new;end if;
 select section,live into needed,fire from academy_private.skill_map where skill=new.topic;
 if not found then raise exception 'Confirm current skill mapping';end if;
 select id into passed_test from public.tc356_quizzes where learner=new.subject and section=needed and version='B1' and submitted is not null order by attempt desc limit 1;
 if not exists(select from public.tc356_quizzes where id=passed_test and passed) or
 (select decision from public.tc356_quiz_reviews where quiz=passed_test and decision<>'reviewed' order by seq desc limit 1) is distinct from 'knowledge'
 then raise exception 'Pass section % and obtain instructor knowledge sign-off first',needed;end if;
 if not exists(select from public.tc356_evidence d where d.subject=new.subject and d.kind='checklist' and d.topic='Demo '||new.topic and d.detail->>'demonstration'='true' and not exists(select from public.tc356_evidence v where v.parent=d.seq and v.kind in ('void','return'))) then raise exception 'Record the instructor demonstration first';end if;
 if new.detail->>'eligible' is distinct from 'yes' or nullif(trim(new.detail->>'ppe'),'') is null then raise exception 'Verify PPE, safety and eligibility';end if;
 if fire and (new.detail->>'fireControls' is distinct from 'yes' or nullif(trim(new.detail->>'facility'),'') is null) then raise exception 'Document approved facility and live-fire controls';end if;
 new.detail:=new.detail||jsonb_build_object('liveFire',fire,'knowledgeAttempt',passed_test);
 return new;
end $$;
revoke all on function academy_private.station_preparation() from public,anon,authenticated;
create trigger enforce_packet_study before insert on academy_private.module_packet for each row execute function academy_private.station_preparation();
create trigger enforce_skill_study before insert on public.tc356_evidence for each row execute function academy_private.station_preparation();

create or replace function public.station_exam(p_student uuid,p_course text) returns jsonb language plpgsql security definer set search_path='' as $$
declare ids bigint[]; packet uuid;
begin
 if auth.uid()=p_student or not exists(select from public.members where id=auth.uid() and active and role in ('instructor','admin')) or not exists(select from public.members where id=p_student and active) then raise exception 'Authorized examiner and separate active member required';end if;
 select array_agg(id) into ids from (select id from academy_private.exam_questions where course_id=p_course order by random()) t;
 if coalesce(cardinality(ids),0)<10 then raise exception 'Insufficient bank';end if;
 insert into academy_private.module_packet(examiner,student,course,items) values(auth.uid(),p_student,p_course,ids) returning id into packet;
 return jsonb_build_object('packet',packet,'items',(select jsonb_agg(jsonb_build_object('id',q.id::text,'prompt',q.prompt,'choices',(select jsonb_agg(value order by random()) from jsonb_array_elements(q.choices))) order by array_position(ids,q.id)) from academy_private.exam_questions q where q.id=any(ids)));
end $$;
create or replace function public.grade_station_exam(p_packet uuid,p_responses jsonb,p_signature text,p_qualification text,p_title text,p_revision text)
returns jsonb language plpgsql security definer set search_path='' as $$
declare packet academy_private.module_packet; score int; attempt int; label text; saved bigint; missed jsonb;
begin
 select * into packet from academy_private.module_packet where id=p_packet and examiner=auth.uid() and result is null and created>now()-interval '8 hours' for update;
 if not found then raise exception 'Packet closed or expired';end if;
 if (select count(*) from academy_private.exam_questions q where id=any(packet.items) and course_id=packet.course and choices ? (p_responses->>id::text))<>cardinality(packet.items) then raise exception 'Answer every question';end if;
 select floor(100.0*count(*) filter(where correct=p_responses->>id::text)/cardinality(packet.items)),coalesce(jsonb_agg(array_position(packet.items,id)) filter(where correct<>p_responses->>id::text),'[]'::jsonb) into score,missed from academy_private.exam_questions where id=any(packet.items);
 perform pg_advisory_xact_lock(hashtextextended(packet.student::text,42));
 if p_title is distinct from ('{"accountability":"Accountability","behavior":"Fire behavior and heat transfer","chain":"Chain of Command","collapse":"Structural instability and collapse awareness","combustion":"Combustion chemistry and flammable ranges","construction":"Building construction and fire spread","control":"Fire control and live training readiness","coordination":"Incident coordination and transfer","education":"Fire and life safety education","entry":"Access assessment and door control","evidence":"Fire scene observations and evidence","extinguishers":"Portable extinguisher selection","extrication":"Vehicle rescue and technical rescue support","foam":"Foam principles and environmental safeguards","hazmat":"Hazardous materials recognition and isolation","health":"Health, accountability and rehabilitation","hose":"Hose and Nozzle Operations","ics":"Incident Command","inspection":"Fire safety surveys and public outreach","ladders":"Ground ladder anatomy and placement","lighting":"Scene lighting and electrical safety","orientation":"Department organization and readiness","origin":"Origin observations and scene preservation","outreach":"Public demonstrations and home safety","planning":"Preincident surveys and sketches","pump":"Pump Operations","radio":"Communications","reports":"Incident reporting and resource requests","respiratory":"Protective clothing and SCBA","rope":"Rope selection, inspection and knots","salvage":"Salvage and overhaul","search":"Search, orientation and victim care","streams":"Fire streams and water application theory","survival":"Firefighter survival and emergency communications","systems":"Building fire protection systems","technical":"Technical rescue awareness and support","testing":"Hose service testing and records","vehicle":"Vehicle fires and special hazards","ventilation":"Ventilation and coordinated openings","water":"Rural Water Supply","wildland":"Wildland fire awareness and LCES"}'::jsonb->>packet.course) or p_title is null then raise exception 'Module title mismatch';end if;
 label:='TC356 module • '||p_title;
 select coalesce(max((detail->>'attempt')::int),0)+1 into attempt from public.tc356_evidence where subject=packet.student and kind='checklist' and detail->>'exam'=label;
 saved:=public.record_tc356(packet.student,'checklist',label||' • '||attempt,jsonb_build_object('signature',p_signature,'qualification',p_qualification,'basis','Supervised local test '||p_packet,'exam',label,'module',packet.course,'revision',p_revision,'score',score,'attempt',attempt,'date',(now() at time zone 'America/Chicago')::date,'result',case when score>=80 then 'Pass' else 'Retest' end,'missed',missed,'responses',p_responses,'questionOrder',packet.items,'remediation',case when score<80 then 'Review missed items with instructor and complete another supervised test.' else 'Discuss missed items with instructor.' end));
 update academy_private.module_packet set result=saved where id=p_packet;
 return jsonb_build_object('score',score,'attempt',attempt,'missed',missed,'record',saved);
end $$;
revoke all on function public.station_exam(uuid,text), public.grade_station_exam(uuid,jsonb,text,text,text,text) from public,anon;
grant execute on function public.station_exam(uuid,text), public.grade_station_exam(uuid,jsonb,text,text,text,text) to authenticated;
