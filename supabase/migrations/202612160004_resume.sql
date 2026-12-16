create table academy_private.section_drafts(
 quiz uuid primary key references public.tc356_quizzes(id) on delete cascade,
 answers jsonb not null, revision integer not null
);
alter table academy_private.section_drafts enable row level security;
revoke all on academy_private.section_drafts from public, anon, authenticated;

create function public.section_progress(p_id uuid,p_revision integer default null,p_answers jsonb default null)
returns jsonb language plpgsql security definer set search_path='' as $$
declare packet jsonb; saved jsonb; rev integer;
begin
 select questions into packet from public.tc356_quizzes
 where id=p_id and learner=auth.uid() and submitted is null
 and exists(select from public.members where id=auth.uid() and active) for update;
 if not found then raise exception 'No open attempt';end if;
 select answers,revision into saved,rev from academy_private.section_drafts where quiz=p_id;
 rev:=coalesce(rev,0);
 if p_answers is not null then
  if p_revision is distinct from rev then raise exception 'Quiz changed elsewhere. Reopen to see saved answers.';end if;
  if jsonb_typeof(p_answers)<>'object' or exists(
   select from jsonb_each(p_answers) a where jsonb_typeof(a.value)<>'string'
   or not exists(select from jsonb_array_elements(packet) q where q->>'id'=a.key and (q->'choices') @> jsonb_build_array(a.value))
  ) then raise exception 'Invalid selection';end if;
  saved:=p_answers;
  rev:=rev+1;
  insert into academy_private.section_drafts values(p_id,saved,rev)
  on conflict(quiz) do update set answers=excluded.answers,revision=excluded.revision;
 end if;
 return jsonb_build_object('revision',rev,'answers',coalesce(saved,'{}'::jsonb));
end $$;

create function public.finish_section(p_id uuid,p_revision integer)
returns numeric language plpgsql security definer set search_path='' as $$
declare state jsonb;
begin
 state:=public.section_progress(p_id);
 if (state->>'revision')::integer is distinct from p_revision then raise exception 'Quiz changed elsewhere. Reopen to see saved answers.';end if;
 return public.submit_section(p_id,state->'answers');
end $$;

create function academy_private.clear_section_draft() returns trigger language plpgsql security definer set search_path='' as $$
begin
 delete from academy_private.section_drafts where quiz=new.id;
 return new;
end $$;
create trigger clear_section_draft after update of submitted on public.tc356_quizzes
for each row when (new.submitted is not null) execute function academy_private.clear_section_draft();
revoke all on function academy_private.clear_section_draft(),public.section_progress(uuid,integer,jsonb),public.finish_section(uuid,integer) from public,anon;
grant execute on function public.section_progress(uuid,integer,jsonb),public.finish_section(uuid,integer) to authenticated;
