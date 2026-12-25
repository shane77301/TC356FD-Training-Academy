-- Synthetic fixture for a disposable local database only.
do $$
declare a uuid:=gen_random_uuid(); b uuid:=gen_random_uuid(); c uuid:=gen_random_uuid();
begin
 insert into public.members(id,active,role) values(a,true,'admin'),(b,true,'firefighter');
 insert into public.external_training_records(id,user_id,title,completed_on,provider,status) values(c,b,'Training','2025-01-01','School','pending');
 perform set_config('request.jwt.claim.sub',b::text,true);
 set local role authenticated;
 begin perform public.credit_certificate(c,'section:02','pending','Checked');raise exception using errcode='Z0001';exception when raise_exception then null;end;
 perform set_config('request.jwt.claim.sub',a::text,true);
 begin perform public.credit_certificate(c,'section:99','pending','Checked');raise exception using errcode='Z0001';exception when raise_exception then null;end;
 perform public.credit_certificate(c,'module:entry','pending','Checked');
 if exists(select from public.tc356_group_progress where learner=b) then raise exception 'module granted section';end if;
 perform public.credit_certificate(c,'section:02','verified',null);
 begin perform public.credit_certificate(c,'section:02','verified',null);raise exception using errcode='Z0001';exception when raise_exception then null;end;
 if (select count(*) from public.tc356_group_progress where learner=b)<>1 then raise exception 'section';end if;
 perform public.approve_outside(array[b],'section:03','2025-02-03','Different school',null);
 reset role;
 update public.external_training_records set status='rejected' where id=c;
 if exists(select from public.tc356_outside where certificate_id=c and revoked is null)
 or not exists(select from public.tc356_group_progress where learner=b and section='03')
 then raise exception 'reversal';end if;
end $$;
