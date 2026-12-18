-- Additional local checks only. No changes to existing scores or skill approvals.
create table public.tc356_letters (
 seq bigint generated always as identity primary key,
 learner uuid not null references public.members(id),
 actor uuid not null references public.members(id),
 item text not null, choice text, outcome text not null,
 note text, signature text, recorded timestamptz not null default clock_timestamp()
);
create index on public.tc356_letters(learner,item,seq);
alter table public.tc356_letters enable row level security;
revoke all on public.tc356_letters from public,anon,authenticated;
grant select on public.tc356_letters to authenticated;
create policy letters_reader on public.tc356_letters for select to authenticated
 using (academy_private.is_member() and (learner=auth.uid() or academy_private.is_staff()));
create function public.letter_check(student uuid,target text,answer text,decision text,remarks text,signed text)
returns text language plpgsql security definer set search_path='' as $$
declare
 sizes constant jsonb:='{"01-II.01": 8, "01-II.02": 2, "01-II.03": 8, "01-II.04": 6, "01-II.05": 3, "01-II.06": 2, "02-I.01": 4, "02-I.02": 6, "02-I.03": 3, "02-I.04": 3, "03-I.01": 6, "03-I.02": 6, "03-I.03": 2, "03-I.04": 5, "03-I.05": 2, "03-I.06": 18, "03-I.07": 5, "03-I.08": 2, "03-I.09": 2, "03-I.10": 3, "03-I.11": 2, "03-I.13": 3, "04-I.02": 5, "04-I.03": 7, "04-I.07": 4, "04-I.08": 7, "04-I.09": 3, "04-I.18": 2, "04-I.19": 2, "04-II.01": 3, "05-I.02": 7, "05-I.03": 3, "05-I.04": 2, "05-I.09": 8, "05-I.10": 4, "05-I.11": 5, "05-I.12": 4, "05-I.14": 3, "05-I.15": 4, "05-I.16": 4, "06-I.05": 3, "06-I.14": 3, "06-I.17": 5, "06-II.06": 8, "07-I.02": 2, "07-I.09": 3, "07-I.10": 9, "07-I.11": 4, "07-I.13": 3, "08-I.01": 7, "08-I.02": 2, "08-I.04": 2, "08-I.05": 5, "08-II.04": 8, "08-II.05": 9, "08-II.06": 7, "09-II.01": 4, "09-II.04": 3, "09-II.10": 4, "09-II.13": 6, "09-II.15": 3, "09-II.22": 4, "10-I.02": 2, "10-I.03": 3, "10-I.08": 3, "10-I.09": 4, "10-I.10": 4, "10-I.11": 4, "10-I.13": 3, "10-I.14": 2, "11-II.03": 3, "11-II.11": 4, "12-I.04": 7, "12-I.05": 4, "12-I.06": 3, "12-I.08": 4, "12-I.12": 5, "13-I.06": 3, "15-I.01": 8, "15-I.02": 6, "16-I.03": 3, "16-I.05": 5, "16-I.07": 2, "16-I.10": 7, "17-I.01": 19, "18-I.01": 5, "18-I.07": 4, "18-I.14": 3, "18-I.16": 3, "19-I.01": 8, "19-I.03": 6, "19-I.04": 3, "19-I.05": 3, "19-I.06": 8, "19-I.07": 13, "19-I.09": 3, "20-I.01": 2, "20-I.02": 5, "20-I.03": 7, "20-I.04": 3, "20-I.05": 5, "20-I.06": 1, "21-I.01": 4, "21-I.02": 5, "21-I.03": 3, "21-I.04": 3, "21-I.05": 5, "21-I.06": 3, "21-I.07": 6, "21-II.01": 3, "21-II.03": 8}';
 who uuid:=auth.uid();
 result text;
 k text;
begin
 if who is null or not exists(select from public.members where id=who and active)
 or not exists(select from public.members where id=student and active)
 then raise exception 'Active membership required';end if;
 foreach k in array array[target,coalesce(answer,target)] loop
  if k is null or k !~ '^[0-9]{2}-II?[.][0-9]{2}[A-Z]$' or ascii(right(k,1))-64>coalesce((sizes->>left(k,-1))::int,0)
  then raise exception 'Unknown item';end if;
 end loop;
 if decision='practice' and student=who and answer is not null and left(answer,2)=left(target,2) then
  result:=case when answer=target then 'correct' else 'retry' end;
  remarks:=null; signed:=null;
 elsif decision in ('verified','revisit') and answer is null and who<>student
 and exists(select from public.members where id=who and active and role in ('admin','instructor'))
 and length(trim(remarks)) between 5 and 1200 and length(trim(signed)) between 2 and 100
 and remarks ~ '[^[:space:]]' and signed ~ '[^[:space:]]' then
  result:=decision;
 else raise exception 'Check role, member, notes and signature';end if;
 insert into public.tc356_letters(learner,actor,item,choice,outcome,note,signature)
 values(student,who,target,answer,result,remarks,signed);
 return result;
end $$;
revoke all on function public.letter_check(uuid,text,text,text,text,text) from public,anon;
grant execute on function public.letter_check(uuid,text,text,text,text,text) to authenticated;
