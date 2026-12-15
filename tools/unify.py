"""Build encrypted-tree inputs from the issued department binders. Run outside the web root."""
from pathlib import Path
import re,sys,json,glob,hashlib,subprocess,docx,fitz,csv,io
from docx.table import Table
from docx.text.paragraph import Paragraph
D,P,S=map(Path,sys.argv[1:4])
def file(n):return next(D.glob(str(n)+'-*'))
def clean(t):return ' '.join(t.split())
def sha(t):return hashlib.sha256(t).hexdigest()
def js(path,key):
 return json.loads(subprocess.check_output(['node','-e',"global.window=global;require("+json.dumps(str(path.resolve()))+");process.stdout.write(JSON.stringify("+key+"))"]))
def dump(x):return json.dumps(x,ensure_ascii=False)
def export(rows):
 b=io.StringIO();w=csv.DictWriter(b,fieldnames=rows[0]);w.writeheader();w.writerows(rows);return '\ufeff'+b.getvalue()
data,files=js(S/'station.js','[stationData,reviewFiles]')
cards=js(S/'objectives.js','studyCards')
old=json.loads((S/'sops.js').read_text().split(' = ',1)[1].split('function renderProcedurePart')[0])
sops={s['id']:s for s in old}
doc=docx.Document(file(3))
new={
129:('orientation chain ics accountability planning','Who does the Assistant Chief report to?','The Fire Chief.'),
130:('orientation chain ics planning technical','Who directs a specialty division?','The assigned Division Chief reports to the Chief or designated superior officer.'),
131:('orientation chain ics accountability coordination reports health','Who supervises assigned lieutenants?','The Captain, under the Chief or designated superior.'),
132:('orientation chain accountability health hose pump testing reports','Who supervises assigned crew and apparatus readiness?','The assigned Lieutenant reports to the Captain.'),
133:('entry search ventilation control coordination reports construction health respiratory','A crew requests access while the ventilation plan changes. What must be coordinated?','Confirm authorization with command, report hazards, maintain door control where possible and coordinate with suppression, search and ventilation. Reassess unacceptable risk. SOP 114 applies to recruits.')}
cur=None; bodies={}
for el in doc.iter_inner_content():
 if isinstance(el,Table):
  if cur:bodies[cur].append([[c.text.strip() for c in row.cells] for row in el.rows])
  continue
 t=el.text.strip()
 m=re.fullmatch(r'SO[PG] (\d+)',t)
 if m:cur=int(m[1]);bodies[cur]=[];continue
 if not cur or not t:continue
 v=t.replace('Draft — ','').replace('[Draft] ','').replace('Effective Date: __________    |    Approval: Fire Chief (pending)    |    All personnel','All personnel').replace('the Crosby Volunteer Fire Department’s SOP on accountability','TC356 incident command and personnel accountability responsibilities under this guideline').replace('[percentage pending confirmation]','the percentage specified by the current department bylaws or formally adopted attendance policy').replace(' pending confirmation of the percentage','')
 if t!=v:el.text=v
 bodies[cur].append(v)
assert len(bodies)==29
for n,parts in bodies.items():
 title=parts.pop(0)
 if n in new:
  keys,q,a=new[n]
  sops[n]=dict(id=n,title=title,source='SOP '+str(n),courses=keys.split(),prompt=q,answer=a,points=list(range(len(parts))))
 s=sops[n];s['title']=title
 if n not in new:
  assert len(parts)==len(s['body']),(n,len(parts),len(s['body']))
 s['body']=parts
 if n==117:s['points']=sorted(set(s['points']+[next(i for i,v in enumerate(parts)if 'TC356 incident command' in str(v))]))
assert 'crosby' not in dump(sops).lower()
for folder in [P,S]:
 path=folder/'sops.js';text=path.read_text();path.write_text('const departmentSops = '+dump([sops[i]for i in sorted(sops)])+'\n\nfunction renderProcedurePart'+text.split('function renderProcedurePart',1)[1])
 path=folder/'manual.html';path.write_text(path.read_text().replace('105 to 128','105 to 133'))
doc.save(S/'TC356-procedures.docx')
def pages(n):return subprocess.check_output(['pdftotext','-layout',str(file(n)),'-']).decode().split('\f')
a,b=pages(1),pages(2)
ids=lambda x:re.findall(r'\d\d-II?\.\d+',x)
obj={o['id']:o for o in data['objectives'] if o['level'] in ['I','II']}
assert len(obj)==318
classes=data['classes'];sheets=data['sheets']
for k,c in classes.items():
 c['sops']=[s['source']for s in sops.values()if k in s['courses']]
 c['lessons']=[]
rows=[(n,l) for n in range(5,10)for l in a[n-1].splitlines() if re.search(r'\d\d[AB]',l)]
assert len(rows)==108
order=sorted([x for x in sheets if x['Key']!='3-117'],key=lambda x:x['PDF'] if x['Source']==3 else 117 if x['PDF']==12 else int(x['Alternate'].split()[2]))
for s,(n,l) in zip(order,rows):
 assert re.search(r'-\s*'+s['ID'].split('-')[-1].strip()+r'\s',l)
 code=re.search(r'(\d\d)([AB])(/B)?',l)
 s['Binder']=[code[1]+code[2]]+([code[1]+'B'] if code[3] else [])
 s['RegisterPage']=n
safety='TC356 SOP 114 • Recruits attending recruit training must not mask up. Respiratory protection training must be completed before mask use. No unmasked entry into hazardous atmospheres. Defer restricted demonstrations and evaluations.'
conflicts={'02-I.02':'Manual cites rope maintenance for entry tools. Use hand-tool inspection as related practice only. Confirm evaluation evidence.','09-II.28':'Station tour and occupied-structure survey differ. Confirm correct education evidence before sign-off.','18-I.02':'PPE I-3 is cited but missing from the posted collection.','15-I.02':'Suppression p. 117 and FF II p. 12 disagree on level for ignitable liquids.','15-II.09':'Coordinate interior attack by title. Live-fire numbering differs.','15-II.10':'Gas cylinder exercise numbering differs. Confirm by title.'}
for s in sheets:
 for id,key in [('02-I.02','3-148'),('09-II.28','4-32')]:
  if s['Key']==key:
   s['Objectives']=' | '.join(x for x in s['Objectives'].split(' | ') if x!=id)
   obj[id]['sheets']=[x for x in obj[id]['sheets'] if x!=s['ID']]
for id,msg in conflicts.items():
 if msg not in obj[id]['gap']:obj[id]['gap']+=' | '+msg
lessons=[];seen=[]
focus='orientation ics entry entry ladders ladders hose hose salvage salvage streams foam ventilation ventilation search technical outreach inspection water water systems systems combustion behavior radio reports origin evidence coordination control health survival wildland wildland health respiratory rope rope extinguishers extinguishers construction collapse'.split()
for i in range(42):
 r=11+2*i;ip=11+i
 first,second,teacher=map(clean,[a[r-1],a[r],b[ip-1]])
 code=re.search('LESSON (\\d\\d[AB])',first)[1]
 title=first.split('LESSON '+code+' ')[1].split(' LEARNING TARGET')[0]
 assert 'LESSON '+code in teacher and ids(second)==ids(teacher)
 targets=ids(teacher);seen+=targets
 keys=sorted(set([focus[i]]+[k for id in targets for k in obj[id]['modules']]))
 for k in keys:classes[k]['lessons'].append(code)
 sop=[s['source'] for s in sops.values() if set(keys)&set(s['courses'])]
 practical=[s['Key'] for s in order if code in s['Binder']]
 gaps=[conflicts[v]for v in targets if v in conflicts]
 if code in ('18A','18B','08A','08B','15A','15B','02A','02B'):gaps.append(safety)
 if code.startswith('02'):gaps.append('Include SOP 133, authorization, door control, direct supervision and damage reporting.')
 if code.startswith('01'):gaps.append('Include SOG 117 and SOPs 129–132. Verify the local chain and document 01-I.14 independently.')
 if code.startswith('09'):gaps.append('Education testing heading and objective differ. Verify 5.2.2 versus 5.5.2.')
 lesson=dict(code=code,title=title,recruit=r,instructor=ip,ids=targets,modules=keys,sops=sop,skills=practical,issues=gaps,target=first.split('LEARNING TARGET ')[1].split('What you need')[0],teach=first.split('What you need to understand ')[1].split('VISUAL GUIDE')[0],stop=second.split('SAFETY BOUNDARY ')[1].split('Related SFFMA')[0],demo=teacher.split('Demonstration and practice sequence ')[1].split('Instructor check')[0],scenario=teacher.split('SCENARIO TO PRESENT ')[1].split('STOP / REMEDIATION')[0],responses=teacher.split('Instructor check')[1].split('SCENARIO TO PRESENT')[0])
 lessons.append(lesson)
assert sorted(seen)==sorted(obj)
for k,c in classes.items():
 if not c['lessons']:print('supplement',k)
def matrix(name):
 return list(csv.DictReader(io.StringIO(files[name].lstrip('\ufeff'))))
m=matrix('Curriculum Compliance Matrix')
for row in m:
 id=row['Objective']
 if id not in obj:continue
 l=next(l for l in lessons if id in l['ids'])
 row.update(Binder=l['code'],RecruitPDF=l['recruit'],InstructorPDF=l['instructor'],RelatedSOPs=' | '.join(s['source']for s in sops.values()if set(s['courses'])&set(obj[id]['modules'])),Deficiencies=obj[id]['gap'])
 if id in ['02-I.02','09-II.28']:row.update(PracticalEvidence='Conflict • coordinator review',InstructionalSheet='')
files['Curriculum Compliance Matrix']=export(m)
files['Department SOP Cross Reference']=export([dict(Procedure=s['source'],Title=s['title'],Modules=', '.join(s['courses']),Binder=', '.join(l['code']for l in lessons if s['source']in l['sops'])) for s in sops.values()])
files['Practical Skills Cross Reference']=export([{**s,'Binder':', '.join(s.get('Binder',[])),'RegisterPage':s.get('RegisterPage','Unresolved alternate')}for s in order+[next(s for s in sheets if s['Key']=='3-117')]])
files['Printed manual revisions']=export([dict(Lesson=l['code'],Title=l['title'],RecruitPDF=str(l['recruit'])+'–'+str(l['recruit']+1),InstructorPDF=l['instructor'],Action='Supplement',Update=' '.join(l['issues']) or 'Attach current objective and SOP references. Verify evaluation applicability.',Objectives=' '.join(l['ids']),Modules=', '.join(l['modules']),References=', '.join(l['sops']),SkillRefs=', '.join(l['skills']),Status='Coordinator review')for l in lessons])
history=data.get('history',[])
assets={}
def track(key,item,keys,refs):
 assets[key]=dict(hash=sha(dump(item).encode()),modules=keys,lessons=refs)
for s in sops.values():track(s['source'],s,s['courses'],[l['code']for l in lessons if s['source'] in l['sops']])
for l in lessons:track(l['code'],l,l['modules'],[l['code']])
for k,o in obj.items():track(k,o,o['modules'],[l['code']for l in lessons if k in l['ids']])
for s in sheets:track(s['Key'],s,[s['Module']],s.get('Binder',[]))
for k,c in classes.items():track(k,[c,[a for a in cards if a['key']==k],sha((S/'media'/(k+'.mp4')).read_bytes())],[k],c['lessons'])
prev=data.get('assets',{})
changes={k:[prev.get(k),assets.get(k)]for k in sorted(set(prev)|set(assets))if prev.get(k)!=assets.get(k)}
if changes:history.append(dict(version='TC356-'+str(len(history)+1),date=__import__('datetime').date.today().isoformat(),status='Department release • certification review open',changes=changes))
data.update(assets=assets,history=history,lessons=lessons,safety=safety)
files['Revision impact']=export([dict(Version=h['version'],Date=h['date'],Status=h['status'],Resource=k,Before=(old or {}).get('hash',''),After=(now or {}).get('hash',''),Modules=', '.join(sorted(set((old or {}).get('modules',[])+(now or {}).get('modules',[])))),Lessons=', '.join(sorted(set((old or {}).get('lessons',[])+(now or {}).get('lessons',[])))))for h in history for k,(old,now) in h['changes'].items()])
(S/'station.js').write_text('window.stationData='+dump(data)+';\nwindow.reviewFiles='+dump(files)+';')
light=js(P/'station.js','stationData')
light.update(classes=classes,sheets=sheets,version=history[-1]['version'])
(P/'station.js').write_text('window.stationData='+dump(light)+';')
print(len(seen),len(order),len(assets),len(changes))
# Preserve PDF page references. Replace the cover and append a two-lesson section insert.
for n,name in [(1,'Recruit'),(2,'Instructor')]:
 original=fitz.open(file(n));pdf=fitz.open(file(n+3))
 pdf.insert_pdf(original,from_page=1)
 for i in range(0,42,2):
  pg=pdf.new_page(width=612,height=792)
  def line(x,y,t,size=11,bold=False):
   pg.insert_text((x,y),t,fontsize=size,fontname='hebo' if bold else 'helv',color=(.06,.16,.25))
  line(32,40,'TC356    /    '+name.upper()+'    /    SECTION '+lessons[i]['code'][:2]+'    /    '+history[-1]['version'],11,True)
  line(32,66,'Classroom and practical cross-reference',19,True)
  for j,l in enumerate(lessons[i:i+2]):
   y=98+j*323
   pg.draw_line((32,y-12),(580,y-12),color=(.75,.48,.12),width=2)
   line(32,y+4,l['code']+'   '+l['title'],12,True)
   line(32,y+23,'Recruit PDF %d-%d    /    Instructor PDF %d    /    %s'%(l['recruit'],l['recruit']+1,l['instructor'],', '.join(l['modules'])),9)
   text='Objectives    '+', '.join(l['ids'])+'\n\nDepartment    '+', '.join(l['sops'])+'\n\nSkill references    '+(', '.join(l['skills']) or 'Verify supervised evidence with the coordinator')+'\n\n'+(' '.join(l['issues']) or l['stop'])+'\n\n'+l['scenario']
   assert pg.insert_textbox((32,y+35,574,y+295),text.replace('•','-').replace('’',"'"),fontsize=10.5,fontname='helv',lineheight=1.21,color=(.09,.2,.3))>=0
  line(32,748,'3 = suppression PDF, 4 = Firefighter II PDF. Number after the hyphen is the PDF page. Verify applicability.',9)
  line(32,765,'Use current signed sheets. No practical credit from classroom attendance alone. SOP 114 controls recruit participation.',9)
 pdf.save(S/('TC356-'+name+'.pdf'),garbage=4,deflate=True)
