begin;
do $test$
declare a uuid:=gen_random_uuid();b uuid:=gen_random_uuid();
begin
 insert into auth.users(id) values(a),(b);
 insert into public.members(id,full_name,role) values(a,'QA instructor','instructor'),(b,'QA learner','firefighter');
 perform set_config('request.jwt.claim.sub',b::text,true);
 set local role authenticated;
 begin perform public.lesson_video_edit('04A','abcdefghijk','QA','Synthetic test',true);raise exception using errcode='Z0001';exception when raise_exception then if sqlerrm not like 'Instructor%' then raise;end if;end;
 perform set_config('request.jwt.claim.sub',a::text,true);
 perform public.lesson_video_edit('04A','abcdefghijk','QA','Synthetic test',true);
 perform set_config('request.jwt.claim.sub',b::text,true);
 if not exists(select from public.lesson_video_list() where lesson='04A' and video='abcdefghijk') then raise exception 'Missing';end if;
 perform set_config('request.jwt.claim.sub',a::text,true);
 perform public.lesson_video_edit('04A','abcdefghijk','QA','Synthetic test',false);
 if exists(select from public.lesson_video_list() where video='abcdefghijk') then raise exception 'Unpublish failed';end if;
 reset role;
end $test$;
rollback;
