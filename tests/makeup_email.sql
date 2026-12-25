-- Isolated rollback test. Run on a test database with the local department bank.
begin;
select vault.create_secret('fake','tc356_brevo_key');
select vault.create_secret('qa@example.invalid','tc356_verified_from');
do $test$
declare
 v_student uuid:=gen_random_uuid(); evaluator uuid:=gen_random_uuid(); officer uuid:=gen_random_uuid(); chief uuid:=gen_random_uuid(); other uuid:=gen_random_uuid();
 detail jsonb;responses jsonb;entry bigint;
begin
 insert into auth.users(id) values(v_student),(evaluator),(officer),(chief),(other);
 insert into public.members(id,full_name,role) values(v_student,'Synthetic learner','firefighter'),(evaluator,'Synthetic evaluator','instructor'),(officer,'Synthetic command','command'),(chief,'Synthetic approver','instructor'),(other,'Synthetic peer','firefighter');
 perform set_config('request.jwt.claim.sub',evaluator::text,true);
 update auth.users set email='qa-'||officer||'@example.invalid',email_confirmed_at=now() where id=officer;
 set local role authenticated;
 detail:=jsonb_build_object('controlled','yes','both_lessons','yes','pass_verified','yes','chief','QA','coordinator','QA','basis','QA','qualification','QA','signature','QA','location','QA','review','Group quiz','module','orientation');
 responses:=jsonb_build_array(jsonb_build_object('member',v_student,'assessment','satisfactory','notes','Observed'),jsonb_build_object('member',other,'assessment','retest','notes','Review'));
 begin perform public.save_class_roster('Orientation',now()-interval '2 hours',30,detail,responses,'01',array[other]);raise exception using errcode='Z0001';exception when raise_exception then null;end;
 perform public.save_class_roster('Orientation',now()-interval '2 hours',30,detail,responses,'01',array[officer]);
 select id into strict chief from public.tc356_makeups where learner=officer;
 perform set_config('request.jwt.claim.sub',other::text,true);
 if exists(select from public.tc356_makeups where id=chief) then raise exception 'privacy';end if;
 begin perform public.close_makeup(chief,'excused');raise exception using errcode='Z0001';exception when raise_exception then null;end;
 perform set_config('request.jwt.claim.sub',officer::text,true);
 if not exists(select from public.tc356_makeups where id=chief) then raise exception 'missing';end if;
 perform set_config('request.jwt.claim.sub',evaluator::text,true);
 reset role;
 perform academy_private.send_makeup_mail();
 perform academy_private.send_makeup_mail();
 if (select count(*) from net.http_request_queue where headers->>'api-key'='fake' and convert_from(body,'UTF8')::jsonb#>>'{to,0,email}'='qa-'||officer||'@example.invalid')<>1 then raise exception 'queue';end if;
 set local role authenticated;
 perform public.close_makeup(chief,'made_up');
 if not exists(select from public.tc356_makeups where id=chief and closed is not null) then raise exception 'open';end if;
end $test$;
rollback;

