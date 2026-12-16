begin;
create temporary table exercise_test(topic text,detail jsonb);
create trigger check_rows before insert on exercise_test for each row execute function academy_private.check_exercise_rows();
do $$
declare spec jsonb; pair record; marks jsonb; summary jsonb;
begin
 spec:=split_part((select prosrc from pg_proc where oid='academy_private.check_exercise_rows()'::regprocedure),chr(39),2)::jsonb;
 if (select count(*) from jsonb_each(spec))<>22 then raise exception 'Unexpected exercise count';end if;
 for pair in select * from jsonb_each(spec) loop
 select jsonb_object_agg(value,'S'),jsonb_object_agg(right(value,1),'S') into marks,summary from jsonb_array_elements_text(pair.value);
 insert into exercise_test values(pair.key,jsonb_build_object('ratings',marks,'steps',summary));
 begin
 insert into exercise_test values(pair.key,jsonb_build_object('ratings',marks-(pair.value->>0),'steps',summary));
 raise exception using errcode='Z0001';
 exception when raise_exception then if sqlerrm not like 'Rate every%' then raise;end if;end;
 begin
 insert into exercise_test values(pair.key,jsonb_build_object('ratings',marks||jsonb_build_object(pair.value->>0,'U'),'steps',summary));
 raise exception using errcode='Z0002';
 exception when raise_exception then if sqlerrm not like 'Exercise ratings%' then raise;end if;end;
 end loop;
end $$;
rollback;
