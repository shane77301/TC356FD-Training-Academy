-- Use the issued PDF's labels in newly served internal assessment prompts.
-- Preserve IDs, answers, choices and prior attempts.
update academy_private.exam_questions
set prompt = regexp_replace(prompt,'SOG (117|119|127|128)\M','SOP \1','g')
where prompt ~ 'SOG (117|119|127|128)\M';
