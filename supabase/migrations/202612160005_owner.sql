-- Bind the sole existing active administrator once. Never infer ownership from rank or email.
create table academy_private.academy_owner(
 singleton boolean primary key default true check(singleton),
 member uuid not null references public.members(id)
);
alter table academy_private.academy_owner enable row level security;
revoke all on academy_private.academy_owner from public,anon,authenticated;
do $$
begin
 if (select count(*) from public.members where role='admin')<>1 or
 not exists(select from public.members where role='admin' and active) then
 raise exception 'Verify sole active administrator before setup';end if;
 insert into academy_private.academy_owner(member) select id from public.members where role='admin' and active;
end $$;
create function public.academy_owner_access() returns boolean language sql stable security definer set search_path='' as $$
 select exists(select from academy_private.academy_owner o join public.members m on m.id=o.member
 where o.member=auth.uid() and m.active and m.role='admin')
$$;
revoke all on function public.academy_owner_access() from public,anon;
grant execute on function public.academy_owner_access() to authenticated;
create function academy_private.guard_admin_role() returns trigger language plpgsql security definer set search_path='' as $$
begin
 if tg_op='UPDATE' and exists(select from academy_private.academy_owner where member=old.id)
 and (new.role is distinct from 'admin' or new.active is not true or new.id<>old.id)
 then raise exception 'Protected administrator account';end if;
 if (new.role='admin' or (tg_op='UPDATE' and old.role='admin'))
 and (tg_op='INSERT' or new.role is distinct from old.role or new.active is distinct from old.active or new.id is distinct from old.id)
 and not public.academy_owner_access()
 then raise exception 'Only the academy owner can change administrator access';end if;
 return new;
end $$;
revoke all on function academy_private.guard_admin_role() from public,anon,authenticated;
create trigger guard_admin_role before insert or update of role,active,id on public.members
for each row execute function academy_private.guard_admin_role();
