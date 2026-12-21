-- Isolated rollback test. Run on a test database with the local department bank.
begin;
do $test$
declare
 v_student uuid:=gen_random_uuid(); evaluator uuid:=gen_random_uuid(); officer uuid:=gen_random_uuid(); chief uuid:=gen_random_uuid(); other uuid:=gen_random_uuid();
 detail jsonb;responses jsonb;entry bigint;
begin
 insert into auth.users(id) values(v_student),(evaluator),(officer),(chief),(other);
 insert into public.members(id,full_name,role) values(v_student,'Synthetic learner','firefighter'),(evaluator,'Synthetic evaluator','instructor'),(officer,'Synthetic command','command'),(chief,'Synthetic approver','instructor'),(other,'Synthetic peer','firefighter');
 perform set_config('request.jwt.claim.sub',evaluator::text,true);
 set local role authenticated;
 detail:=jsonb_build_object('controlled','yes','both_lessons','yes','pass_verified','yes','chief','QA','coordinator','QA','basis','QA','qualification','QA','signature','QA','location','QA','review','Group quiz','module','orientation');
 responses:=jsonb_build_array(jsonb_build_object('member',v_student,'assessment','satisfactory','notes','Observed'),jsonb_build_object('member',other,'assessment','retest','notes','Review'));
 begin perform public.complete_station_section('Orientation',now()-interval '2 hours',30,detail-'pass_verified',responses,'01');raise exception using errcode='Z0001';exception when raise_exception then null;end;
 perform public.complete_station_section('Orientation',now()-interval '2 hours',30,detail,responses,'01');
 if (select count(*) from public.tc356_group_progress where learner in (other,v_student))<>2 then raise exception 'roster';end if;
 begin perform public.complete_station_section('Orientation',now()-interval '2 hours',30,detail,responses,'01');raise exception using errcode='Z0001';exception when raise_exception then null;end;
 perform set_config('request.jwt.claim.sub',v_student::text,true);
 if (select count(*) from public.tc356_group_progress where learner=other)>0 or not exists(select from public.tc356_group_progress where learner=v_student and assessment='satisfactory') then raise exception 'visibility';end if;
 begin perform public.complete_station_section('Orientation',now()-interval '4 hours',30,detail,responses,'01');raise exception using errcode='Z0001';exception when raise_exception then null;end;
 if exists(select from public.tc356_quizzes where learner=v_student) then raise exception 'Fake exam';end if;
 perform public.begin_section('01');
 perform set_config('request.jwt.claim.sub',evaluator::text,true);
 select evidence into entry from public.tc356_class_sections s join public.tc356_evidence e on e.seq=s.evidence where e.subject=other;
 perform public.record_tc356(other,'return','Orientation','{"reason":"correction","signature":"QA"}',null,0,entry);
 if exists(select from public.tc356_group_progress where learner=other) then raise exception 'correction';end if;
end $test$;
rollback;
