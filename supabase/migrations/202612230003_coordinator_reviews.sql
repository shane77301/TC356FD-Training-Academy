-- Keep the deployed workflow checks and grant only the designated owner a local self-review exception.
do $migration$
declare r record; old_sql text; new_sql text;
begin
 for r in select * from (values
 ('public','record_tc356','caller=p_member','(caller=p_member and not public.academy_owner_access())',2),
 ('public','station_exam','auth.uid()=p_student','(auth.uid()=p_student and not public.academy_owner_access())',1),
 ('public','review_section','packet.learner=auth.uid()','(packet.learner=auth.uid() and not public.academy_owner_access())',1),
 ('public','letter_check','who<>student','(who<>student or public.academy_owner_access())',1),
 ('academy_private','record_certificate_review','new.user_id=auth.uid()','(new.user_id=auth.uid() and not public.academy_owner_access())',1)
 ) as edits(ns,fn,needle,substitution,expected) loop
  select pg_get_functiondef(p.oid) into strict old_sql from pg_proc p
   where p.pronamespace=r.ns::regnamespace and p.proname=r.fn and p.prosecdef;
  if (length(old_sql)-length(replace(old_sql,r.needle,'')))/length(r.needle)<>r.expected
   then raise exception 'Unexpected review guard in %',r.fn;end if;
  new_sql:=replace(old_sql,r.needle,r.substitution);
  execute new_sql;
 end loop;
end $migration$;
alter policy external_review on public.external_training_records
 using (academy_private.is_staff() and (user_id<>auth.uid() or public.academy_owner_access()))
 with check (academy_private.is_staff() and (user_id<>auth.uid() or public.academy_owner_access())
 and reviewed_by=auth.uid() and reviewed_at is not null and status in ('verified','rejected'));
