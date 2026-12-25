-- Private inbox. Absentees never appear in the attendance evidence payload.
create table public.tc356_makeups(
 id uuid primary key default gen_random_uuid(),
 session uuid not null, learner uuid not null references public.members(id),
 instructor uuid not null references public.members(id),
 module text not null, topic text not null, section text,
 started timestamptz not null, created timestamptz not null default clock_timestamp(),
 closed timestamptz, closed_by uuid references public.members(id),
 resolution text check(resolution in ('made_up','excused','correction')),
 unique(session,learner)
);
create index makeup_inbox on public.tc356_makeups(learner,started desc) where closed is null;
alter table public.tc356_makeups enable row level security;
revoke all on public.tc356_makeups from public,anon,authenticated;
grant select on public.tc356_makeups to authenticated;
create policy makeup_reader on public.tc356_makeups for select to authenticated using
 (academy_private.is_member() and (learner=auth.uid() or academy_private.is_staff()));

create function public.save_class_roster(p_module text,p_start timestamptz,p_minutes integer,p_detail jsonb,
 p_attendance jsonb,p_section text,p_absent uuid[])
returns uuid language plpgsql security definer set search_path='' as $$
declare batch uuid;
begin
 if not exists(select from public.members where id=auth.uid() and active and role in ('admin','instructor'))
 then raise exception 'Instructor required';end if;
 if p_absent is null or cardinality(p_absent)<>(select count(*) from public.members m
 where m.id=any(p_absent) and m.active and m.id<>auth.uid()
 and not exists(select from jsonb_array_elements(p_attendance) r where (r->>'member')::uuid=m.id))
 then raise exception 'Check makeup list. Use only absent active members, once each.';end if;
 if p_section is null then
  batch:=public.record_station_class(p_module,p_start,p_minutes,p_detail,p_attendance);
 else
  batch:=public.complete_station_section(p_module,p_start,p_minutes,p_detail,p_attendance,p_section);
 end if;
 insert into public.tc356_makeups(session,learner,instructor,module,topic,section,started)
 select batch,x,auth.uid(),p_detail->>'module',p_module,p_section,p_start from unnest(p_absent) x;
 return batch;
end $$;
create function public.close_makeup(p_id uuid,p_resolution text) returns boolean
language plpgsql security definer set search_path='' as $$
begin
 if not exists(select from public.members where id=auth.uid() and active and role in ('admin','instructor'))
 or p_resolution is null or p_resolution not in ('made_up','excused','correction') then raise exception 'Instructor and resolution required';end if;
 update public.tc356_makeups set closed=clock_timestamp(),closed_by=auth.uid(),resolution=p_resolution
 where id=p_id and closed is null and (learner<>auth.uid() or public.academy_owner_access());
 if not found then raise exception 'Notice unavailable or already closed';end if;
 return true;
end $$;
revoke all on function public.save_class_roster(text,timestamptz,integer,jsonb,jsonb,text,uuid[]),public.close_makeup(uuid,text) from public,anon;
grant execute on function public.save_class_roster(text,timestamptz,integer,jsonb,jsonb,text,uuid[]),public.close_makeup(uuid,text) to authenticated;
