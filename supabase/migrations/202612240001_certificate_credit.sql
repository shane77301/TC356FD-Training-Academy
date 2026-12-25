alter table public.tc356_outside add column certificate_id uuid references public.external_training_records(id);
create unique index certificate_target_active on public.tc356_outside(certificate_id,target)
 where certificate_id is not null and revoked is null;

-- Use the existing reviewer audit trigger and outside approval checks in one transaction.
create function public.credit_certificate(p_certificate uuid,p_target text,p_status text,p_notes text)
returns uuid language plpgsql security definer set search_path='' as $$
declare c public.external_training_records; result uuid;
begin
 if not exists(select from public.members where id=auth.uid() and active and role='admin')
 then raise exception 'Administrator required';end if;
 select * into c from public.external_training_records where id=p_certificate for update;
 if not found or c.status is distinct from p_status or p_status is null
 then raise exception 'Certificate changed. Refresh and try again.';end if;
 if c.status<>'verified' then
  if c.status not in ('pending','rejected') or nullif(trim(p_notes),'') is null then raise exception 'Review the certificate and enter notes first';end if;
  update public.external_training_records set status='verified',reviewed_by=auth.uid(),reviewed_at=clock_timestamp(),review_notes=trim(p_notes)
  where id=c.id;
 end if;
 perform public.approve_outside(array[c.user_id],p_target,c.completed_on,c.provider,null);
 update public.tc356_outside set certificate_id=c.id
 where learner=c.user_id and target=p_target and completed=c.completed_on and approved_by=auth.uid()
 and revoked is null and certificate_id is null returning id into strict result;
 return result;
end $$;
revoke all on function public.credit_certificate(uuid,text,text,text) from public,anon;
grant execute on function public.credit_certificate(uuid,text,text,text) to authenticated;

create function academy_private.invalidate_certificate_credit() returns trigger
language plpgsql security definer set search_path='' as $$
begin
 if old.status='verified' and (new.status is distinct from 'verified' or
 (old.user_id,old.completed_on,old.provider,old.title,old.object_path) is distinct from
 (new.user_id,new.completed_on,new.provider,new.title,new.object_path)) then
  update public.tc356_outside set revoked=clock_timestamp(),revoked_by=auth.uid(),reason='Certificate returned or changed'
   where certificate_id=old.id and revoked is null;
 end if;
 return new;
end $$;
revoke all on function academy_private.invalidate_certificate_credit() from public,anon,authenticated;
create trigger invalidate_certificate_credit after update on public.external_training_records
 for each row execute function academy_private.invalidate_certificate_credit();
