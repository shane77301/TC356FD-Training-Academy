"""Run against authorized unpacked editions. Check completeness and alignment, not certification."""
from pathlib import Path
import json,re,subprocess
def value(p):
 return json.JSONDecoder().raw_decode(p.read_text().split('=',1)[1].lstrip())[0]
student,teacher=Path('../paused'),Path('../source')
lessons=value(student/'learning.js')
classes=value(teacher/'station.js')['lessons']
assert len(classes)==len(lessons)==42
assert len(set(x['responses'] for x in classes))==42
for l,x in zip(lessons,classes):
 for field in ('code','target','scenario','teach','stop'):
  assert l[field].strip()==x[field].strip(),(l['code'],field)
 assert x['teach'].endswith(('.','?','!'))
 assert len(re.findall(r'(?:^|\s)[1-4] (?=[A-Z])',x['demo']))==4
 assert x['responses'].endswith('.') and 'expected responses' not in x['responses']
def millis(s):
 h,m,c=s.split(':')
 return round((int(h)*3600+int(m)*60+float(c))*1000)
for root in [student,teacher]:
 samples=value(root/'samples.js')
 assert {str(i) for l in lessons for i in samples['lessons'][l['code']][0]}==set(samples['library'])
 transcripts=value(root/'transcripts.js')
 briefs=json.JSONDecoder().raw_decode((root/'lessonfilms.js').read_text().split('const words=',1)[1])[0]
 assert len(transcripts)==41 and briefs.keys()==transcripts.keys()
 for key,script in transcripts.items():
  movie=root/'media'/(key+'.mp4')
  vtt=root/'captions'/(key+'.vtt')
  assert (student/'captions'/vtt.name).read_bytes()==vtt.read_bytes()
  end=0;words=[]
  for cue in vtt.read_text().strip().split('\n\n')[1:]:
   stamp,*lines=cue.splitlines()
   a,b=map(millis,stamp.split(' --> '))
   assert end<=a<b and 1<=len(lines)<=2,(key,a,b)
   end=b;words.extend(lines)
  assert ' '.join(words).split()==' '.join(script).split(),key
  assert abs(end-1000*float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(movie)])))<1000
 print(root,'41 scripts, caption tracks and introductions, 42 lessons and 54 assigned sample links')
