create or replace function public.begin_section(p_section text) returns uuid language plpgsql security definer set search_path='' as $$
declare me uuid:=auth.uid(); packet uuid; items jsonb; number int;
begin
 if not exists(select from public.members where id=me and active) then raise exception 'Active membership required';end if;
 perform pg_advisory_xact_lock(hashtextextended(me::text,42));
 if (select count(*) from public.tc356_study where learner=me and version='B1' and left(lesson,2)=p_section)<>2 then raise exception 'Complete both lessons before starting';end if;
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
