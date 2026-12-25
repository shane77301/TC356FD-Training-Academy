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
 insert into public.tc356_outside(learner,target,completed,provider,approved_by)
 values(v_student,'module:radio',current_date-1,'Synthetic',evaluator);
 perform set_config('request.jwt.claim.sub',evaluator::text,true);
 set local role authenticated;
 begin perform public.record_tc356(v_student,'practical','3-5',detail,now()-interval '1 hour',5);
 raise exception using errcode='Z0011';exception when raise_exception then if sqlerrm not like 'Pass section%' then raise;end if;end;
 reset role;
 insert into public.tc356_outside(learner,target,completed,provider,approved_by)
 values(v_student,'section:13',current_date-1,'Synthetic',evaluator) returning id into packet;
 set local role authenticated;
 begin perform public.record_tc356(v_student,'practical','3-5',detail,now()-interval '1 hour',5);
 raise exception using errcode='Z0012';exception when raise_exception then if sqlerrm not like 'Record the instructor demonstration%' then raise;end if;end;
 perform public.record_tc356(v_student,'checklist','Demo 3-5',detail||jsonb_build_object('demonstration',true,'date',current_date-1));
 entry:=public.record_tc356(v_student,'practical','3-5',detail,now()-interval '1 hour',5);
 if not exists(select from public.tc356_evidence e where e.seq=entry and e.detail->>'knowledgeEquivalent'=packet::text) then raise exception 'Approval not traced';end if;
 if exists(select from public.tc356_quizzes where learner=v_student) then raise exception 'Invented exam';end if;
 reset role;
 update public.tc356_outside set revoked=now(),reason='Synthetic correction',revoked_by=evaluator where id=packet;
 set local role authenticated;
 begin perform public.record_tc356(v_student,'practical','3-5',detail,now()-interval '2 hours',5);
 raise exception using errcode='Z0013';exception when raise_exception then if sqlerrm not like 'Pass section%' then raise;end if;end;
end $test$;
rollback;
