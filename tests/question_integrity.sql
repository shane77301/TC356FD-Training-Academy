-- Aggregate checks for local assessments. No prompts or answers leave the database.
with items as (
 select course_id,lower(trim(prompt)) as normalized,
        choices,correct, case when prompt ~ '^\[[0-9]{2}-' then substr(prompt,2,2) end as section
 from academy_private.exam_questions
), repeated as (
 select normalized,count(*) as copies,count(distinct course_id) as modules,
        count(distinct correct) as keys
 from items group by normalized having count(*)>1
)
select count(*) as items,count(distinct normalized) as unique_prompts,
 count(*) filter(where (select count(*) from jsonb_array_elements_text(choices) x
   where lower(trim(x))=lower(trim(correct)))<>1) as ambiguous_keys,
 count(*) filter(where (select count(distinct lower(trim(x))) from jsonb_array_elements_text(choices) x)
   <>jsonb_array_length(choices)) as duplicate_options,
 count(*) filter(where section is not null and (section=any(m.sections)) is not true) as wrong_section,
 (select count(*) from repeated where copies>modules) as repeated_within_module,
 (select count(*) from repeated where keys<>1) as conflicting_keys
from items i left join academy_private.section_map m on m.module=i.course_id;
