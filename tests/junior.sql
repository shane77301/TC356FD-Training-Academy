do $$
declare j uuid:=gen_random_uuid(); testname text:='j'||replace(j::text,'-','');
begin
 insert into auth.users(id) values(j);
 insert into public.registration_profiles(user_id,first_name,last_name,dob,unit_number,username,email,program,junior_approved)
 values(j,'Test','Junior','2010-01-01','999',testname,testname||'@example.invalid','junior',true);
 begin
 insert into public.members(id,full_name,role) values(j,'Synthetic','firefighter');
 raise exception 'adult approval bypass';
 exception when others then if sqlerrm<>'Use junior approval' then raise;end if;end;
 set local role authenticated;
 perform set_config('request.jwt.claim.sub',j::text,true);
 if public.junior_material_key() is not null or public.junior_review(1,2) then raise exception 'pending bypass';end if;
 begin
 perform public.set_junior_access(j,true);
 raise exception 'self approval bypass';
 exception when others then if sqlerrm<>'Owner required' then raise;end if;end;
 reset role;
 update public.registration_profiles set junior_approved=true where user_id=j;
 set local role authenticated;
 if length(public.junior_material_key()) is distinct from 64 or public.junior_review(1,1) or not public.junior_review(1,2) then raise exception 'review failure'; end if;
 if not exists(select from public.registration_profiles where user_id=j and junior_reviews ? '1') then raise exception 'progress missing';end if;
 if public.academy_material_key() is not null or public.station_material_key() is not null then raise exception 'adult key bypass';end if;
 reset role;
end $$;
