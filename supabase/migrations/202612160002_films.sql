create table academy_private.lesson_video_history(
 seq bigint generated always as identity primary key, actor uuid not null references public.members(id),
 lesson text not null check(lesson ~ '^(0[1-9]|1[0-9]|2[01])[AB]$'),
 video text not null check(video ~ '^[A-Za-z0-9_-]{11}$'),
 title text not null check(length(trim(title)) between 2 and 180),
 focus text not null check(length(trim(focus)) between 8 and 800),
 published boolean not null, recorded timestamptz not null default clock_timestamp()
);
revoke all on academy_private.lesson_video_history from public,anon,authenticated;
create function public.lesson_video_list() returns table(lesson text,video text,title text,focus text) language sql stable security definer set search_path='' as $$
 select v.lesson,v.video,v.title,v.focus from (
 select distinct on (h.lesson,h.video) h.* from academy_private.lesson_video_history h order by h.lesson,h.video,h.seq desc
 ) v where v.published and exists(select from public.members where id=auth.uid() and active)
$$;
create function public.lesson_video_edit(p_lesson text,p_video text,p_title text,p_focus text,p_publish boolean)
returns void language plpgsql security definer set search_path='' as $$
begin
 if not exists(select from public.members where id=auth.uid() and active and role in ('instructor','admin')) then raise exception 'Instructor required';end if;
 insert into academy_private.lesson_video_history(actor,lesson,video,title,focus,published) values(auth.uid(),p_lesson,p_video,p_title,p_focus,p_publish);
end $$;
revoke all on function public.lesson_video_list(),public.lesson_video_edit(text,text,text,text,boolean) from public,anon;
grant execute on function public.lesson_video_list(),public.lesson_video_edit(text,text,text,text,boolean) to authenticated;
