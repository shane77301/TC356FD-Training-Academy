-- Isolated rollback test. Run on a test database with the local department bank.
begin;
do $test$
declare
 v_student uuid:=gen_random_uuid(); evaluator uuid:=gen_random_uuid(); officer uuid:=gen_random_uuid(); chief uuid:=gen_random_uuid(); other uuid:=gen_random_uuid();
 packet uuid; code text; g numeric; responses jsonb; pkt jsonb; n integer; entry bigint;
 detail jsonb:='{"basis":"QA","signature":"QA","qualification":"QA","ppe":"QA","eligible":"yes","member":"QA","unit":"QA","instructor":"QA","equipment":"QA","critical":"clear","result":"satisfactory","steps":{"a":"S","b":"S","c":"S","d":"S","e":"S","f":"S"}}';
begin
 insert into auth.users(id) values(v_student),(evaluator),(officer),(chief),(other);
 insert into public.members(id,full_name,role) values(v_student,'Synthetic learner','firefighter'),(evaluator,'Synthetic evaluator','instructor'),(officer,'Synthetic command','command'),(chief,'Synthetic approver','instructor'),(other,'Synthetic peer','firefighter');
 begin update public.members set role='admin' where id=other;raise exception using errcode='Z0020';exception when raise_exception then if sqlerrm not like 'Only the academy owner%' then raise;end if;end;
 perform set_config('request.jwt.claim.sub',v_student::text,true);
 set local role authenticated;
 begin perform public.begin_section('01');raise exception using errcode='Z0001';exception when raise_exception then if sqlerrm not like 'Complete both%' then raise;end if;end;
 for i in 1..21 loop
  code:=lpad(i::text,2,'0');
  perform public.study_complete(code||'A','Simulated safety discussion');
  perform public.study_complete(code||'B','Simulated practice reflection');
  packet:=public.begin_section(code);
  if packet<>public.begin_section(code) then raise exception 'Duplicate packet';end if;
  select questions into pkt from public.tc356_quizzes where id=packet;
  if jsonb_array_length(pkt)<2 or (pkt->0)?'correct' then raise exception 'Invalid quiz';end if;
  if exists(select from jsonb_array_elements(pkt) x where left(x->>'prompt',4) is distinct from '['||code||'-') then raise exception 'Off-topic quiz';end if;
  begin perform public.submit_section(packet,'{}');raise exception using errcode='Z0002';exception when raise_exception then if sqlerrm not like 'Select one%' then raise;end if;end;
  -- Use the local answer key only inside this transaction to check grading.
  reset role;
  select jsonb_object_agg(x->>'id',q.correct) into responses
    from jsonb_array_elements(pkt) x join academy_private.exam_questions q on q.id=(x->>'id')::bigint;
  set local role authenticated;
  perform public.section_progress(packet,0,responses);
  if public.section_progress(packet)->'answers' is distinct from responses then raise exception 'Resume mismatch';end if;
  perform set_config('request.jwt.claim.sub',other::text,true);
  begin perform public.section_progress(packet);raise exception using errcode='Z0010';exception when raise_exception then if sqlerrm not like 'No open%' then raise;end if;end;
  perform set_config('request.jwt.claim.sub',v_student::text,true);
  begin perform public.section_progress(packet,0,responses);raise exception using errcode='Z0011';exception when raise_exception then if sqlerrm not like 'Quiz changed%' then raise;end if;end;
  begin perform public.section_progress(packet,1,'{"bad":"invalid"}');raise exception using errcode='Z0012';exception when raise_exception then if sqlerrm not like 'Invalid selection%' then raise;end if;end;
  begin perform public.finish_section(packet,0);raise exception using errcode='Z0013';exception when raise_exception then if sqlerrm not like 'Quiz changed%' then raise;end if;end;
  g:=public.finish_section(packet,1);
  reset role;
  if exists(select from academy_private.section_drafts where quiz=packet) then raise exception 'Stale draft';end if;
  set local role authenticated;
  if g is null or g not between 0 and 100 then raise exception 'Invalid grade';end if;
  begin perform public.submit_section(packet,responses);raise exception using errcode='Z0003';exception when raise_exception then if sqlerrm not like 'No open%' then raise;end if;end;
  if g<>100 or not exists(select from public.tc356_quizzes where id=packet and passed and submitted is not null) then raise exception 'Grade failed %',code;end if;
 end loop;
end $test$;
rollback;
