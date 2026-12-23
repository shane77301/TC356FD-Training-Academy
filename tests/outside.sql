-- Run on a disposable local database only. Synthetic admin and members.
do $$
declare
 a uuid:=gen_random_uuid(); b uuid:=gen_random_uuid(); c uuid:=gen_random_uuid(); row_id uuid;
begin
 insert into public.members(id,active,role) values(a,true,'admin'),(b,true,'firefighter'),(c,true,'firefighter');
 perform set_config('request.jwt.claim.sub',a::text,true);
 set local role authenticated;
 if public.approve_outside(array[b,c],'module:entry',date '2025-01-01','Instructor',null)<>2 then raise exception 'roster';end if;
 if exists(select from public.tc356_group_progress) then raise exception 'module leaked';end if;
 perform public.approve_outside(array[b],'section:02',date '2025-01-01','School','Receipt');
 if not exists(select from public.tc356_group_progress where learner=b and section='02' and outside) then raise exception 'progress';end if;
 begin perform public.approve_outside(array[c,b],'section:02',date '2025-01-01','School','Receipt');raise exception using errcode='Z0001';exception when raise_exception then null;end;
 if exists(select from public.tc356_group_progress where learner=c) then raise exception 'partial write';end if;
 begin perform public.approve_outside(array[a],'section:01',date '2025-01-01','School','Receipt');raise exception using errcode='Z0001';exception when raise_exception then null;end;
 perform set_config('test.owner',a::text,true);
 perform public.approve_outside(array[a],'module:hose',date '2025-01-01','Instructor',null);
 select id into strict row_id from public.tc356_outside where learner=a and approved_by=a;
 perform public.reverse_outside(row_id,'Correction');
 if not exists(select from public.tc356_outside where id=row_id and revoked_by=a) then raise exception 'owner correction';end if;
 begin perform public.approve_outside(array[b],'section:01',current_date+2,'School','Receipt');raise exception using errcode='Z0001';exception when raise_exception then null;end;
 select id into row_id from public.tc356_outside where target='section:02';
 perform set_config('request.jwt.claim.sub',c::text,true);
 if (select count(*) from public.tc356_outside)<>1 then raise exception 'privacy';end if;
 begin perform public.approve_outside(array[b],'section:01',date '2025-01-01','School','Receipt');raise exception using errcode='Z0001';exception when raise_exception then null;end;
 begin perform public.reverse_outside(row_id,'Correction');raise exception using errcode='Z0001';exception when raise_exception then null;end;
 perform set_config('request.jwt.claim.sub',a::text,true);
 perform public.reverse_outside(row_id,'Correction');
 if exists(select from public.tc356_group_progress) or not exists(select from public.tc356_outside where revoked_by=a) then raise exception 'correction';end if;
end $$;
