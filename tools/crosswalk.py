"""Generate TC356 review data from pinned SFFMA downloads, decrypted course sources and de-identified question tags. Run outside web root."""
from pathlib import Path
import hashlib,re,json,csv,html,collections,sys
R,S,O=map(Path,sys.argv[1:4]); O.mkdir(exist_ok=True)
load=lambda f:json.loads(f.read_text())
w=load(R/'curr'); exams,skills=load(R/'db.json'); exams={e['k']:e for e in exams}
sops=json.loads((S/'sops.js').read_text().split(' = ',1)[1].split('function renderProcedurePart')[0])
manual=(R/'1.txt').read_text().split('\f')
local=dict(re.findall("'([0-9]+-II?\\.[0-9]+)':'([^']+)'",(S/'guide.js').read_text()))
links=(R/'links').read_text().splitlines()
def export(name,items):
 with (O/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
  out=csv.DictWriter(f,fieldnames=list(items[0]));out.writeheader();out.writerows(items)
def clean(s):return ' '.join(s.replace('‐','-').split())
def norm(s):return re.sub(r'[^A-Z0-9]','',s.upper())
def join(xs):return ' | '.join(dict.fromkeys(str(x) for x in xs if x))
def title(i):
 s=(R/str(i)).read_bytes()
 if s.startswith(b'%PDF'):return links[i-1].split('/')[-1]
 if s.startswith(b'PK'):return (R/f'{i}.txt').read_text().splitlines()[0]
 x=re.search('<title[^>]*>(.*?)</title>',s.decode(errors='ignore'),re.I|re.S)
 return html.unescape(clean(x[1]))[:125] if x else 'Provider landing page'
sources=[]
for i,url in enumerate(links,1):
 status,final=(R/f'{i}.status').read_text().split(' ',1)
 note={1:'Effective March 2025. Structural pp 15–57. HazMat begins p 72. Printed pages differ from website index.',2:'Sheet index and exam procedures. Page notes 2025-08-18.',3:'Suppression compilation. See duplicate register.',4:'Dedicated FF II set.',5:'Current listing. Policies 001–007 linked separately.',6:'Portal reporting and approval tutorials.',7:'Login only. No Portal actions verified.',9:'NIMS issuance prerequisite from 2027-01-01. NFPA 1010 and exam change expected, confirm adoption.',10:'Same file as 1.',15:'Same file as 3.',16:'Use SFFMA Portal for examiner qualification and session forms.',23:'20 annual clock hours including CE define Active Firefighter. Not a course minimum.',25:'Controlled classroom and Chief/coordinator topic approval. No incident response credit.',26:'Portal second-party review and escalation.',27:'Board exams 70 percent. Two-year passing result validity if issuance incomplete.',36:'Provider coursework only. No automatic equivalency.',37:'Broken. Use 40 for approved cancer awareness or 41 for TEEX offerings.'}.get(i,'')
 if 17<=i<=20:note='Testing only. No local administration.'
 if i>=43:note='FSRI resource page only. Playback and suitability review pending.'
 sources.append(dict(ID=i,Document=title(i),URL=url,HTTP=status,Resolved=final,SHA256=hashlib.sha256((R/str(i)).read_bytes()).hexdigest(),Scope=note))
export('Official Source Register',sources)
raw=w['skillSources']; sheets=[]; aliases=[]
for doc in [3,4]:
 pages=(R/f'{doc}.txt').read_text().split('\f')
 starts=[i for i,x in enumerate(pages) if re.search('Subject:',x,re.I)]
 for j,start in enumerate(starts):
  pg=start+1;v=pages[start]
  old=next((r for r in raw if r[4]==pg and r[2]=='Instruction' and r[3].startswith('2021' if doc==3 else '1001')),None)
  if not old and pg!=117:
   aliases.append((pg,{11:1,34:3,36:5,69:7,72:10,119:14,121:16,123:18,136:20,138:22,140:24,142:26,144:28,146:30,189:32}[pg]));continue
  if not old:old=['control','I','Instruction','2021-Suppression-Instructional-Skills-SFFMA',117,'LIVE FIRE FF I - 7','Ignitable Liquid Fire']
  key,level,_,file,_,code,name=old
  if doc==4 and pg==14:key='control'
  if doc==3 and pg==113:key='vehicle'
  jpr=re.search(r'NFPA 1001[: ]+([45]\.[0-9.]+)',v)[1].rstrip('.')
  end=starts[j+1] if j+1<len(starts) else len(pages)-1
  block='\n'.join(pages[start:end])
  rows=re.findall(r'^\s*([a-z])\.\s+.{2,}',block,re.M)
  ids=[]
  for x in rows:
   if ord(x)==97+len(ids):ids.append(x)
  conflict=(doc==3 and pg==117) or (doc==4 and pg in (12,14,16))
  sheets.append(dict(ID=code,Level=level,Title=name,Module=key,JPR='1001 '+jpr,Source=doc,PDF=pg,Through=end,URL=sources[doc-1]["Resolved"]+'#page='+str(pg),Revision='SFFMA posted set • NFPA 1001:2019 • see source hash',StepLabels=' '.join(ids),Review='Resolve Live Fire numbering and level with coordinator' if conflict else 'Compare criteria against signed PDF before recording',Alternate='',Objectives=''))
for alt,pg in aliases:
 next(x for x in sheets if x['Source']==4 and x['PDF']==pg)['Alternate']='Suppression PDF '+str(alt)+' • alternate copy, compare before use'
assert len(sheets)==109
ref={norm(s['ID']):s for s in sheets}
byid=collections.defaultdict(list)
for c in w['studyCards']:
 for code in c['ids']:byid[code].append(c)
records=[];matrix=[];freq=collections.Counter()
rx=re.compile(r'^[ \t]*(\d\d-II?\.\d+|HM(?:A|O|OM)-\d+\.\d+)(\*?)\s+',re.M)
for page,v in enumerate(manual):
 if not (17<=page<=57 or 73<=page<=102):continue
 matches=list(rx.finditer(v))
 for j,m in enumerate(matches):
  code=m[1];hm=code.startswith('HM')
  if hm!=(page>57):continue
  block=v[m.end():matches[j+1].start() if j+1<len(matches) else len(v)].split('Effective March')[0]
  if 'Blank' in block[:18]:continue
  level=code.split('-')[0] if hm else code.split('-')[1].split('.')[0]
  section='NFPA 470 '+code.split('.')[0] if hm else w['manualSections'][int(code[:2])-1]
  desc=clean(re.split(r'\n\s*(?:NFPA |Department can|Completion of|A\.|\d+\.)',block)[0])
  refs=join(clean(j) for j in re.findall(r'^\s*(NFPA (?:1001|470|1072|1403|1407)[^\n]*)',block,re.M))
  if code=='18-I.14':refs=clean(manual[page+1].splitlines()[0])
  names=re.findall('can use (.*?) Skill Sheet',block,re.I)
  cards=byid[code];ks=list(dict.fromkeys(c['key'] for c in cards))
  tag=[c['tag'] for c in cards if c['tag'] in exams[c['key']]['tags']]
  tasks=[]
  for name in names:
   sheet=ref.get(norm(name))
   if code in ('15-II.09','15-II.10'):sheet=next(s for s in sheets if s['Source']==4 and s['PDF']==(16 if code.endswith('09') else 14))
   if sheet:tasks.append(sheet)
   else:print('review sheet',code,name)
  for sheet in tasks:sheet['Objectives']=join([sheet['Objectives'],code])
  practical=bool(names or re.search(r'\b(demonstrate|perform|establish|operate|conduct|complete|prepare|inspect|extinguish|deploy|don|raise|force|construct|connect|attack|advance|select and|remove|apply|transmit|tie|clean|hoist|set up|participate|secure|assist|shut down|control a|use of the ERG)\b',desc,re.I))
  if hm:ks=['hazmat']
  status='Partial' if cards else 'Missing'
  mode='Supervised practical + controlled classroom' if practical else 'Controlled classroom review'
  if hm:mode='External NFPA 470 pathway • '+mode
  issues=['Verify all subparts and assessment depth' if cards else 'No dedicated local objective lesson or graded item']
  if not refs:issues.append('Verify standard in source')
  if not tag:issues.append('No matching exam tag')
  if practical and not tasks:issues.append('Instructor must identify evaluation evidence')
  if any('Resolve' in x['Review'] for x in tasks):issues.append('Resolve live fire sheet conflict')
  if '1072' in refs:issues.append('Legacy 1072 citation in NFPA 470 curriculum. Confirm with Board')
  if code=='18-I.02':issues.append('PPE FF I - 3 cited but absent from posted collection')
  if code in local:issues.append('Supply '+local[code])
  if not hm:
   assert code in w['manualGuide'],code
   for k in ks:freq[k]+=1
  sop=[str(r['id']) for r in sops if set(ks)&set(r['courses'])]
  obj=dict(id=code,level=level,subject=section,description=desc,page=page,standard=refs,star=bool(m[2]),practical=practical,modules=ks,sheets=[x['ID'] for x in tasks],gap=join(issues),status=status)
  records.append(obj)
  matrix.append(dict(Level=level,Subject=section,Objective=code,Description=desc,Standard=refs,Source=links[0]+'#page='+str(page+1),Revision='March 2025',PrintedPage=page,PreLiveFireRecommendation=bool(m[2]),Delivery=mode,OfficialClassHours='No objective minimum identified',OfficialPracticalHours='No objective minimum identified',TC356Estimate='External documentation' if hm else 'See module budget • count once',Module=join(ks),Lesson=join(c['title'] for c in cards),ExamTag=join(tag),ManualSheet=join(names),InstructionalSheet=join(x['URL'] for x in tasks),PracticalEvidence=join(x['ID'] for x in tasks),ExistingModuleChecks=join(x['id'] for x in skills if x['k'] in ks),RelatedSOPs=join(sop),Equipment=local.get(code,'See linked sheet and AHJ inventory • verify'),Status=status,Deficiencies=join(issues)))
print('rows',collections.Counter(o['level'] for o in records),'no refs',[o['id'] for o in records if not o['standard']][:25], 'unmapped sheets',[s['ID'] for s in sheets if not s['Objectives']])
print('steps',collections.Counter(len(r['StepLabels'])>0 for r in sheets),'unique',len(set(o['id'] for o in records)))
export('Curriculum Compliance Matrix',matrix);export('Practical Skills Cross Reference',sheets)
export('Department SOP Cross Reference',[dict(Procedure=r['source'],Title=r['title'],Modules=join(r['courses']),Source='TC356 supplied Word manual • department confirmation',Notes='Use current adopted attendance rule' if r['id']==111 else 'Verify equipment identifiers against roster' if r['id']==128 else '') for r in sops])
export('Assessment Inventory',[dict(Module=k,Bank=e['n'],Distinct=e['d'],ObjectiveTags=join(t for t in e['tags'] if t and not t.startswith('TC356')),DepartmentTags=join(t for t in e['tags'] if t and t.startswith('TC356')),EvaluationIDs=join(x['id'] for x in skills if x['k']==k),Status='Local • limited objective sampling • item review pending') for k,e in exams.items()])
data=dict(objectives=records,sheets=sheets,sources=sources)
(O/'data.json').write_text(json.dumps(data,ensure_ascii=False))
# Use the published domains for alignment only. Never import examiner prompts or scoring keys.
import subprocess
briefs=json.loads(subprocess.check_output(['node','-e',"global.window={};require("+json.dumps(str((S/'briefs.js').resolve()))+");console.log(JSON.stringify(window.briefs))"]))
assert set(briefs)==set(exams)
hours=[dict(Module=k,SelfStudyMinutes=int(a),ControlledMinutes=int(b),SupervisedMinutes=int(c),External='Use verified certificate only',Authority='Proposed TC356 planning estimate. No automatic or official minimum credit.') for k,(a,b,c,*_) in briefs.items()]
export('Training Hours Matrix',hours)
domains=[]
for doc,keys in [(17,'radio extinguishers entry ladders control control vehicle wildland salvage survival control lighting health health salvage respiratory search ventilation water hazmat orientation health health rope hose testing'),(18,'reports foam control coordination evidence ics outreach testing inspection testing planning extrication technical')]:
 pages=(R/f'{doc}.txt').read_text().split('\f')
 starts=[i for i,x in enumerate(pages) if 'Subject:' in x]
 assert len(starts)==len(keys.split())
 for num,(pg,k) in enumerate(zip(starts,keys.split()),1):
  jprs=sorted(set(re.findall(r'[45]\.\d+\.\d+',pages[pg].split('INSTRUCTIONS')[0])))
  domains.append(dict(Level='I' if doc==17 else 'II',Domain=num,Source=doc,PDF=pg+1,Module=k,JPR=join(jprs),Review='Header 5.2.2 conflicts with objective 5.5.2. Verify with Board.' if doc==18 and num==7 else 'Department preparation only • examiner verifies current official version'))
export('Testing Alignment',domains)
for s in sheets:
 s['Coach']=briefs[s['Module']][-1]
 s['Discussion']=briefs[s['Module']][-2]
 s['Key']=str(s['Source'])+'-'+str(s['PDF'])
data.update(hours=hours,domains=domains)
(O/'data.json').write_text(json.dumps(data,ensure_ascii=False))
print('planning minutes', [sum(row[k] for row in hours) for k in list(hours[0])[1:4]])
