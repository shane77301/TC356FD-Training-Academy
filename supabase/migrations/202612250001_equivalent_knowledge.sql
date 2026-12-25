create or replace function academy_private.station_preparation() returns trigger language plpgsql security definer set search_path='' as $$
declare needed text; fire boolean; passed_test uuid; equivalent uuid;
begin
 if tg_table_name='module_packet' then
  if not exists(select from academy_private.section_map where module=new.course) or exists(
   select from academy_private.section_map m,unnest(m.sections) s where m.module=new.course and
   (select count(*) from public.tc356_study where learner=new.student and left(lesson,2)=s and version='B1')<2
   and not exists(select from public.tc356_outside where learner=new.student and revoked is null and target in ('section:'||s,'module:'||new.course))
  ) then raise exception 'Member must finish the related section lessons before testing';end if;
  return new;
 end if;
 if new.kind<>'practical' then return new;end if;
 select section,live into needed,fire from academy_private.skill_map where skill=new.topic;
 if not found then raise exception 'Confirm current skill mapping';end if;
 select id into passed_test from public.tc356_quizzes where learner=new.subject and section=needed and version='B1' and submitted is not null order by attempt desc limit 1;
 -- Only a complete section can serve as a practical knowledge prerequisite.
 select o.id into equivalent from public.tc356_outside o
 where o.learner=new.subject and o.target='section:'||needed and o.revoked is null
 and not exists(select from public.tc356_quizzes q where q.id=passed_test and
  (q.submitted >= (o.completed+time '12:00') at time zone 'America/Chicago'
   or exists(select from public.tc356_quiz_reviews r where r.quiz=q.id and r.decision in ('withdraw','remediate') and r.reviewed>=o.recorded)))
 and exists(select from public.tc356_group_progress g where g.learner=new.subject and g.section=needed and g.outside)
 order by o.completed desc limit 1;
 if equivalent is null and (not exists(select from public.tc356_quizzes where id=passed_test and passed) or
 (select decision from public.tc356_quiz_reviews where quiz=passed_test and decision<>'reviewed' order by seq desc limit 1) is distinct from 'knowledge')
 then raise exception 'Pass section % and obtain instructor knowledge sign-off first',needed;end if;
 if not exists(select from public.tc356_evidence d where d.subject=new.subject and d.kind='checklist' and d.topic='Demo '||new.topic and d.detail->>'demonstration'='true' and not exists(select from public.tc356_evidence v where v.parent=d.seq and v.kind in ('void','return'))) then raise exception 'Record the instructor demonstration first';end if;
 if new.detail->>'eligible' is distinct from 'yes' or nullif(trim(new.detail->>'ppe'),'') is null then raise exception 'Verify PPE, safety and eligibility';end if;
 if fire and (new.detail->>'fireControls' is distinct from 'yes' or nullif(trim(new.detail->>'facility'),'') is null) then raise exception 'Document approved facility and live-fire controls';end if;
 new.detail:=(new.detail-'knowledgeAttempt'-'knowledgeEquivalent')||jsonb_build_object('liveFire',fire)
  ||case when equivalent is null then jsonb_build_object('knowledgeAttempt',passed_test)
   else jsonb_build_object('knowledgeEquivalent',equivalent) end;
 return new;
end $$;
