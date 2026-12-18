-- Isolated rollback test. Run on a test database with the local department bank.
begin;
do $test$
declare
 v_student uuid:=gen_random_uuid(); evaluator uuid:=gen_random_uuid(); officer uuid:=gen_random_uuid(); chief uuid:=gen_random_uuid(); other uuid:=gen_random_uuid();
begin
 insert into auth.users(id) values(v_student),(evaluator),(officer),(chief),(other);
 insert into public.members(id,full_name,role) values(v_student,'Synthetic learner','firefighter'),(evaluator,'Synthetic evaluator','instructor'),(officer,'Synthetic command','command'),(chief,'Synthetic approver','instructor'),(other,'Synthetic peer','firefighter');
 perform set_config('request.jwt.claim.sub',v_student::text,true);
 set local role authenticated;
 perform public.letter_check(v_student,'02-I.01A','02-I.01B','practice',null,null);
 perform public.letter_check(v_student,'02-I.01A','02-I.01A','practice',null,null);
 begin perform public.letter_check(v_student,'02-I.01Z','02-I.01A','practice',null,null);raise exception using errcode='Z0001';exception when raise_exception then null;end;
 perform set_config('request.jwt.claim.sub',other::text,true);
 if exists(select from public.tc356_letters where learner=v_student) then raise exception 'privacy';end if;
 begin perform public.letter_check(v_student,'02-I.01A',null,'verified','Observed','QA');raise exception using errcode='Z0001';exception when raise_exception then null;end;
 perform set_config('request.jwt.claim.sub',evaluator::text,true);
 begin perform public.letter_check(evaluator,'02-I.01A',null,'verified','Observed','QA');raise exception using errcode='Z0001';exception when raise_exception then null;end;
 perform public.letter_check(v_student,'02-I.01A',null,'verified','Observed','QA');
 perform public.letter_check(v_student,'02-I.01A',null,'revisit','Review needed','QA');
 if (select count(*) from public.tc356_letters where learner=v_student)<>4 then raise exception 'history';end if;
end $test$;
rollback;
