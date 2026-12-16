"""Run from the repository with the decrypted classroom, member and verified source directories as arguments."""
from pathlib import Path
import json,re,subprocess,sys,csv,io,shutil
S,P,R=map(Path,sys.argv[1:])
def load(path,expr):
 return json.loads(subprocess.check_output(['node','-e','global.window=global;require('+json.dumps(str(path.resolve()))+');process.stdout.write(JSON.stringify('+expr+'))']))
def emit(x):return json.dumps(x,ensure_ascii=False)
def flat(s):return ' '.join(s.split())
def export(rows):
 f=io.StringIO();w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows);return '\ufeff'+f.getvalue()
d,files=load(S/'station.js','[stationData,reviewFiles]')
cards=load(S/'objectives.js','studyCards')
notes=load(S/'skillnotes.js','skillNotes')
units=load(S/'catalog.js','units')
questions=[line.split('|') for file in sorted(R.glob('questions*.txt')) for line in file.read_text().splitlines()]
assert len(questions)==851 and len(set(x[0] for x in questions))==851
links={}
for card in cards:
 group=links.setdefault(card['tag'],dict(title='',ids=[]))
 group['title']=' | '.join(filter(None,[group['title'],card['title']]))
 group['ids']=list(dict.fromkeys(group['ids']+card['ids']))
reg=[]
for id,k,tag,status in questions:
 c=links.get(tag,{})
 if '-TC356-' in tag:
  lesson=next(l for l in d['lessons']if l['code']==tag.split('-')[-1])
  c=dict(title=lesson['code']+' • '+lesson['title'],ids=[])
 reg.append(dict(Item=id,Module=k,Tag=tag,Lesson=c.get('title','Department procedure' if tag.startswith('TC356') else 'Module only'),Objectives=' '.join(c.get('ids',[])),Structure=status,Review='Validate correctness, distractors, difficulty and lesson support before relying on score'))
files['Item trace review']=export(reg)
inventory=list(csv.DictReader(io.StringIO(files['Assessment Inventory'].lstrip('\ufeff'))))
for row in inventory:
 n=sum(1 for q in reg if q['Module']==row['Module'])
 row.update(Bank=n,Distinct=int(row['Distinct'])+n-int(row['Bank']),Status='Local supervised full bank • item validation open')
files['Assessment Inventory']=export(inventory)
files['Section quiz inventory']=export([dict(Section=str(i).zfill(2),Lessons=f'{i:02}A + {i:02}B',ItemIDs=', '.join(r['Item'] for r in reg if r['Tag'].startswith(f'{i:02}-')),Additional='Section tags only • randomized order',PassPercent=80,Approval='Knowledge only. Controlled training documented separately.')for i in range(1,22)])
pages={i:(R/(str(i)+'.txt')).read_text().split('\f')for i in [1,3,4]}
sections=d['lessons']
# Preserve original Binder metadata. The online placement is task-specific.
# Route each objective to the lesson that actually teaches its task.
first_lesson={
 '14':{'14-I.01','14-I.02','14-I.03'},
 '17':{'17-I.01','17-I.02','17-I.04','17-I.05'},
 '18':{f'18-I.{i:02}' for i in [1,2,3,4,5,6,9]},
 '03':{f'03-I.{i:02}' for i in [1,3,5,6,10,11,12]},
 '05':{f'05-I.{i:02}' for i in [1,2,3,4,10,11,12]},
 '07':{f'07-I.{i:02}' for i in [1,2,6,8,9,10,14]},
 '08':{f'08-I.{i:02}' for i in [1,2,3,4]}|{'08-II.01','08-II.02'},
 '09':{f'09-I.{i:02}' for i in range(1,5)}|{f'09-II.{i:02}' for i in [1,2,12,26,27,28,29,31,32]},
 '11':{f'11-II.{i:02}' for i in [1,2,3,4,5,6,7,8,9,10,11,13]},
 '13':{'13-I.01','13-I.02','13-I.03','13-I.05','13-I.06','13-II.02'},
 '19':{f'19-I.{i:02}' for i in [1,2,3,4,5,8]},
 '04':{f'04-I.{i:02}' for i in [1,2,4,6,7,8,9,15,17,18,19,20,21]},
 '06':{f'06-I.{i:02}' for i in range(1,18)},
 '10':{f'10-I.{i:02}' for i in [1,2,3,8,9,10,11,12,13,14]}
}
for prefix,ids in first_lesson.items():
 pair=sorted((l for l in sections if l['code'].startswith(prefix)),key=lambda l:l['code'])
 original=sorted(i for l in pair for i in l['ids'])
 assert len(original)==len(set(original)) and ids<=set(original)
 pair[0]['ids']=sorted(ids)
 pair[1]['ids']=sorted(set(original)-ids)
placements={
 '02A':['3-31','3-42','4-18'], '02B':['3-21','3-25','3-28'],
 '03A':['3-74','3-76'],
 '03B':['3-'+str(i) for i in [78,80,82,84,86,88,90,92,94,96,98,101,103]],
 '07A':[], '07B':['3-232','3-234','3-236'],
 '08B':['4-24','4-26','4-28','4-30'],
 '11B':[], '13B':['4-22'], '17A':[],
 '19A':['3-148'], '19B':['3-150','3-153','3-155','3-158'],
 '20A':[],
 '04A':['3-44','3-50','3-60','3-63','3-66'],
 '04B':['3-46','3-48','3-53','3-55','3-58','4-7'],
 '10A':['3-238','3-241'],
 '10B':['3-244'],
 '16A':['3-180','3-184','3-186'],
 '16B':['3-171','3-173','3-175','3-177','3-182'],
 '15A':['3-105','3-107','3-109','3-111','3-113','3-115'],
 '15B':['4-12','4-14','4-16']
}
for l in sections:
 if l['code'] in placements:l['skills']=placements[l['code']]
assert {s['Key']for s in d['sheets']}-{k for l in sections for k in l['skills']}=={'3-117'}
limits={
 '02-I.02':'Manual cites Ropes I-1. Require observed hand tool care and coordinator confirmation of documentation.',
 '17-I.03':'Observe hand and wet lines, direct and indirect techniques and measured perimeter change under supervision.',
 '03-I.12':'Distinguish service testing by qualified personnel from routine cleaning and inspection.',
 '05-I.07':'Record hidden fire exposure separately from salvage or surveillance.',
 '07-I.03':'Window demonstration must be observed. A vertical ventilation title alone is insufficient.',
 '07-I.07':'Verify water fog demonstration separately from fan use.',
 '08-I.04':'Observe packaging and transfer within local medical scope.',
 '08-II.07':'Specialist supervision and approved rescue system required.',
 '09-II.28':'Manual cites occupied survey sheet for station tour. Confirm evidence with coordinator. Do not award tour credit from a home survey.',
 '11-II.06':'Locating a valve does not establish authorized operation.',
 '13-II.04':'Teach historical NFIRS and TEXFIRS terminology alongside current reporting procedure.',
 '19-I.11':'Utility hoist evidence cannot establish a supervised webbing seat demonstration.',
 '20-I.04':'Separate agent selection from actual observed extinguisher use.',
 '04-I.14':'Loading the bed alone does not demonstrate all hand lays. Compare Water Source I-2 and observe the lays.',
 '04-I.16':'Water Source I-1 is evaluated in section 10. Cross-reference the actual observed connections.',
 '06-I.12':'Identify four special stream nozzles and demonstrate two applications each under supervision.',
 '06-I.14':'Observe solid, fog and broken streams. Foam setup does not substitute.',
 '06-I.15':'Require a labeled water-path diagram for each fog nozzle type.',
 '10-I.12':'Observe pitot instrument use and retain multiple pressure readings. A worksheet alone is insufficient.',
 '10-I.13':'Confirm recommended pipe sizes by occupancy against the adopted reference. Do not assume local main sizes.',
 '15-I.01':'Confirm governing edition, prerequisites and minimum flow per line with coordinator before exercise.',
 '15-I.02':'Document each required scenario and role. Elevation alone cannot prove room count. Resolve I-7 numbering.',
 '15-II.09':'Interior command and coordination. Confirm sheet by task and JPR before release.',
 '15-II.10':'Pressurized gas container. Confirm sheet by task and JPR before release.',
 '16-I.10':'Verify electrical clearance and application distances against authorized voltage-specific guidance.',
 '18-I.02':'Manual cites PPE I-3. PPE I-1 inspection alone cannot establish post-use care.',
 '18-I.12':'PPE inspection alone cannot establish SCBA readiness. Check SCBA I-2 and model instructions.',
 '18-I.13':'Cylinder replacement is not recharging. Require separate observed performance.',
 '18-I.17':'Mayday manual activation alone cannot demonstrate every PASS mode. Review operational checks.'
}
for i in range(3,7):limits[f'15-I.{i:02}']='Require separate evidence within the planned live-fire program. Do not infer performance from another station.'

study=[];matrix=[]
for obj in d['objectives']:
 if obj['id']=='10-I.12':obj['practical']=True
primary={o['id']:o for o in d['objectives'] if not o['id'].startswith('HM')}
assert len(primary)==318 and len(notes)==109
for l in sections:
 lesson={k:l[k]for k in ['code','title','target','teach','stop','recruit','modules','sops','ids','skills','scenario']}
 lesson['concepts']=[c for c in cards if set(l['ids'])&set(c['ids'])]
 lesson['terms']=[item for u in units if u['key'] in l['modules'] for item in u['items']]
 study.append(lesson)
for s in d['sheets']:
 start=s['PDF']-1;pg=pages[s['Source']][start]
 s['live']=bool(re.search('LIVE FIRE|EXTINGUISHERS',s['ID']))
 s['explain']=notes[s['Key']]
 raw=re.split(r'PREPARATION.*EQUIPMENT',pg)
 s['gear']=flat(re.split('Reprinted with|State Firefighters|INSTRUCTIONAL SKILLS',raw[-1])[0]) if len(raw)>1 else 'Monitor and manufacturer-approved verification equipment. Confirm setup with instructor.'
 labels=s['StepLabels'].split()
 rows=[]
 for pgno in range(start+2,s['Through']+1):
  page=pages[s['Source']][pgno-1]
  current=None;group=0
  for line in page.splitlines():
   if not re.match(r'^\s*[a-z]\.',line) and re.search(r'TOTAL\s+POINT|Points needed|Reprinted|Evaluator|(?-i:\bPOSSIBLE)\s*$|RETEST|_{4}|Signature|^\s*NOTE',line,re.I):
    current=None
    continue
   line=re.sub(r'\s{3,}\d+\s*$','',line).strip()
   hit=re.match(r'^([a-z])\.\s+(.+)',line)
   if hit:
    if hit[1]=='a':group+=1
    current=dict(page=pgno,group=group,label=hit[1],text=hit[2])
    rows.append(current)
   elif current and line and not line.isdigit():current['text']+=' '+line
 assert set(labels)==set(x['label']for x in rows),s['Key']
 for x in rows:x['ref']=str(x['page'])+'.'+str(x['group'])+'.'+x['label']
 assert len(set(x['ref']for x in rows))==len(rows)
 assert all(len(x['text'])>3 for x in rows)
 if s['Key']=='3-125':assert any('as much as possible' in x['text']for x in rows)
 s['rubric']=rows
 s['criteria']={k:' / '.join(x['text']for x in rows if x['label']==k)for k in labels}
def add(o=None,s=None):
 key=o['id']if o else s['Key']
 lessons=[l for l in study if key in l['ids'] or key in l['skills']]
 external=bool(o and key.startswith('HM'))
 related=[s]if s else [v for v in d['sheets']if key in v['Objectives'].split(' | ')]
 modules=o['modules'] if o else [s['Module']]
 practical=bool(s or key=='10-I.12' or o['practical'] or related or key in ['15-I.03','15-I.04','15-I.05','15-I.06'])
 live=bool(any(t['live'] for t in related) or (o and key in ['15-II.09','15-II.10','15-I.02','15-I.03','15-I.04','15-I.05','15-I.06']))
 concepts=[c for c in cards if key in c['ids']]
 items=[q['Item'] for q in reg if key in q['Objectives'].split()]
 source=(o['page'] if o else s['PDF'])
 delivery=['A','B']+(['C','D']if practical else [])+(['E']if live else [])+(['F']if external else [])
 status=['Missing instructional coverage' if external else 'Partial instructional coverage','Requires instructor or coordinator review']
 if practical:status.append('Requires supervised practical training')
 if live:status.append('Requires live-fire training')
 if external:status.append('Requires external coursework')
 gap=o['gap'] if o else s['Review']+' • Verify all substeps, critical criteria, equipment and scoring against original'
 if key in limits:gap+=' • '+limits[key]
 if not items:gap+=' • Direct item evidence outstanding'
 matrix.append(dict(Level=o['level'] if o else s['Level'],Objective=key if o else s['Objectives'],Skill=' | '.join(t['ID']for t in related),SkillKeys=' '.join(t['Key']for t in related),Source='Manual March 2025 printed' if o else s['URL'],Page=source,Standard=o['standard'] if o else s['JPR'],Modules=' '.join(modules),Lessons=' '.join(l['code'] for l in lessons),Focus=o['description'] if o else s['Title'],Concepts=' | '.join(c['title']for c in concepts),ExplanationWords=sum(len(c['lesson'].split())for c in concepts) if o else len(s['explain'].split()),Equipment=s['gear'] if s else 'Verify local equipment and terminology',Media='Module video and captions • technical decode passed • accuracy and licenses require review' if not external else 'External verification',QuestionIDs=' '.join(items),Delivery=' '.join(delivery),Practical=practical,LiveFire=live,SOP=' | '.join(sorted(set(a for l in lessons for a in l['sops']))),External='Approved provider and equivalency review required' if external else 'See certification checklist',Credit='No independent credit. Policy 005 and coordinator review.',Validation=' | '.join(status),Outstanding=gap))
for o in d['objectives']:add(o=o)
for s in d['sheets']:add(s=s)
files['Instructional step index']=export([dict(Skill=s['ID'],Reference=s['Key'],PDFPage=x['page'],Group=x['group'],Step=x['label'],Row=x['ref'],Source=s['URL'],Review='Check criteria, subparts and scoring in original') for s in d['sheets'] for x in s['rubric']])
files['Blended completion matrix']=export(matrix)
files['Safety evidence limits']=export([dict(Objective=k,ManualPage=primary[k]['page'],Task=primary[k]['description'],Evidence=v)for k,v in limits.items()])
files['Practical and live fire register']=export(matrix[-109:])
files['Blended lesson inventory']=export([dict(Code=l['code'],Title=l['title'],Objectives=' '.join(l['ids']),Teaching=l['target'],Modules=' '.join(l['modules']),SkillPreparations=' '.join(l['skills']),Media='Recruit PDF '+str(l['recruit'])+' and captioned module videos')for l in study])
# Retain the printed index while making the digital teaching order explicit.
def load_rows(key):
 return list(csv.DictReader(io.StringIO(files[key].lstrip('\ufeff'))))
digital={l['code']:l for l in sections}
def assigned(field,value):
 return ' '.join(l['code'] for l in sections if value in l[field])
manuals=load_rows('Printed manual revisions')
for row in manuals:
 lesson=digital[row['Lesson']]
 row['DigitalObjectives']=' '.join(lesson['ids'])
 row['DigitalPracticalKeys']=' '.join(lesson['skills'])
 row['PageReview']='Compare printed objectives and skills with these digital placements. Include the decision exercise and instructor debrief.'
files['Printed manual revisions']=export(manuals)
for title,key,field in [('Curriculum Compliance Matrix','Objective','ids'),('Practical Skills Cross Reference','Key','skills')]:
 rows=load_rows(title)
 for row in rows:
  placement=assigned(field,row[key])
  row['DigitalLessons']=placement or ('Coordinator hold' if field=='skills' else 'See external pathway')
  if field=='ids' and placement:
   row.setdefault('PriorLesson',row['Lesson'])
   row['Lesson']=placement
 files[title]=export(rows)
light=load(P/'station.js','stationData')
for x,s in zip(light['sheets'],d['sheets']):
 assert x['Key']==s['Key']
 for key in ['live','explain','gear','criteria','rubric']:x[key]=s[key]
(P/'station.js').write_text('window.stationData='+emit(light)+';')
(P/'learning.js').write_text('window.recruitLessons='+emit(study)+';')
for f in ['briefs.js','transcripts.js','cases.js']:shutil.copyfile(S/f,P/f)
for f in ['media','captions','binder']:shutil.copytree(S/f,P/f,dirs_exist_ok=True)
print(len(study),len(matrix),len(reg),sum(bool(x['QuestionIDs']) for x in matrix),sum(x['live']for x in d['sheets']),sum(len(x['criteria'])for x in d['sheets']))
explain={}
for line in (R/'applied').read_text().splitlines():
 code,k,q,_,_,_,why=line.split('|')
 prompt='['+code[:2]+'-TC356-'+code+'] '+q
 explain[prompt]=why
with (P/'learning.js').open('a') as f:f.write('\nwindow.lessonExplanations='+emit(explain)+';')
# Keep exact official page links beside member tasks without publishing the staff register.
prompts={}
for key,o in primary.items():
 text=pages[1][o['page']]
 # The March manual splits the SCBA emergency objective across printed pp. 50–51.
 if key=='18-I.14':
  text=text.split('Effective March')[0]+'\n'+pages[1][51]
 part=text.split(key,1)[-1]
 part=re.split(r'\n\s*(?:\d\d-II?\.\d+|Effective March|Firefighter II\s*\n)',part)[0]
 topics=[]
 for line in part.splitlines():
  line=line.strip()
  if re.match(r'^(?:NFPA 1001|Department can|Effective March|Firefighter I|Page \d|\d\d-II?\.)',line):continue
  if re.match(r'^(?:[A-Za-z]|\d+)\.\s+',line):
   topics.append(flat(line))
  elif topics and line:
   topics[-1]+=' '+flat(line)
 if key=='18-I.14':
  assert len(topics)==3
 prompts[key]=dict(page=o['page'],standard=o['standard']+(' • continued on printed page 51' if key=='18-I.14' else ''),focus=o['description'],topics=topics)
files['Objective detail review']=export([dict(Objective=k,Page=v['page'],Standard=v['standard'],Focus=v['focus'],Details=' | '.join(v['topics']),Lessons=' '.join(l['code']for l in study if k in l['ids']),Review='Compare source wording and instructor demonstration before approval') for k,v in prompts.items()])
(S/'station.js').write_text('window.stationData='+emit(d)+';\nwindow.reviewFiles='+emit(files)+';')
with (P/'learning.js').open('a') as f:f.write('\nwindow.targetGuide='+emit(prompts)+';')
