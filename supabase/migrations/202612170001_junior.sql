alter table public.registration_profiles
 add column program text not null default 'adult' check(program in ('adult','junior')),
 add column junior_approved boolean not null default false,
 add column junior_reviews jsonb not null default '{}';
revoke update,delete on public.registration_profiles from public,anon,authenticated;
create table academy_private.junior_key(singleton boolean primary key default true check(singleton), material text not null);
alter table academy_private.junior_key enable row level security;
revoke all on academy_private.junior_key from public,anon,authenticated;

create function academy_private.program_boundary() returns trigger language plpgsql security definer set search_path='' as $$
begin
 if tg_table_name='registration_profiles' then
  perform pg_advisory_xact_lock(hashtext(new.user_id::text));
  new.junior_approved=false;
  new.junior_reviews='{}';
  if exists(select from auth.users where id=new.user_id and raw_user_meta_data->>'program'='junior') then new.program='junior'; end if;
  if new.program='junior' and exists(select from public.members where id=new.user_id) then raise exception 'Existing adult membership';end if;
 else
  perform pg_advisory_xact_lock(hashtext(new.id::text));
  if exists(select from public.registration_profiles where user_id=new.id and program='junior') then raise exception 'Use junior approval';end if;
 end if;
 return new;
end $$;
create trigger registration_boundary before insert on public.registration_profiles for each row execute function academy_private.program_boundary();
create trigger adult_boundary before insert or update of id on public.members for each row execute function academy_private.program_boundary();

create function public.set_junior_access(target_id uuid, enabled boolean) returns void language plpgsql security definer set search_path='' as $$
begin
 if not public.academy_owner_access() then raise exception 'Owner required';end if;
 update public.registration_profiles set junior_approved=enabled where user_id=target_id and program='junior';
 if not found then raise exception 'Junior request required';end if;
end $$;
create function public.junior_material_key() returns text language sql stable security definer set search_path='' as $$
 select material from academy_private.junior_key where exists(select from public.registration_profiles where user_id=auth.uid() and program='junior' and junior_approved)
$$;
create function public.junior_review(topic integer, choice integer) returns boolean language plpgsql security definer set search_path='' as $$
declare ok boolean;
begin
 if topic is null or topic not between 1 and 10 or choice is null or choice not between 1 and 3 then raise exception 'Invalid review';end if;
 ok=choice=(array[2,1,3,2,3,1,2,3,1,2])[topic];
 update public.registration_profiles set junior_reviews=junior_reviews||jsonb_build_object(topic::text,now())
 where user_id=auth.uid() and junior_approved and program='junior' and ok;
 return ok and found;
end $$;
revoke all on function public.junior_review(integer,integer),public.junior_material_key(),public.set_junior_access(uuid,boolean) from public,anon;
grant execute on function public.junior_review(integer,integer),public.junior_material_key(),public.set_junior_access(uuid,boolean) to authenticated;
