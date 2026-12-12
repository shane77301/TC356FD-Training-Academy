const make=(tag,text)=>{const e=document.createElement(tag);if(text!=null)e.textContent=text;return e}
function action(label,fn){const b=make('button',label);b.type='button';b.onclick=fn;return b}
function mixed(items){
 const a=[...items]
 for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}
 return a
}
const byId=id=>document.getElementById(id)
function lesson(unit){
 const d=make('details')
 d.className='unit'
 d.id='lesson-'+unit.key
 d.append(make('summary','FF '+unit.level+' · '+unit.title),make('h3','Performance objective'),make('p',unit.skill))
 const v=make('video')
 v.controls=true
 v.preload='none'
 v.playsInline=true
 v.setAttribute('aria-label',unit.title+' silent case review')
 const src='media/'+unit.key+'.mp4'
 v.src=src
 const link=make('a','Open video separately')
 link.href=src
 link.target='_blank'
 link.rel='noopener'
 d.append(make('h3','Six decisions · 72 seconds'),make('p','Silent review. Pause at each question and decide before the explanation appears. The notes below cover each concept.'),v,link)
 const dl=make('dl')
 for(const [term,definition,why] of unit.items){
  dl.append(make('dt',term),make('dd',definition+'. '+why))
 }
 const quiz=make('div')
 function check(){
  const item=mixed(unit.items)[0]
  const feedback=make('p')
  feedback.setAttribute('role','status')
  quiz.replaceChildren(make('h3','Knowledge check'),make('p',item[1]))
  for(const candidate of mixed(unit.items)){
   quiz.append(action(candidate[0],()=>{
    feedback.textContent=(candidate===item?'Correct. ':'Review '+item[0]+'. ')+item[2]
   }))
  }
  quiz.append(feedback,action('Try another concept',check))
 }
 check()
 const exam=make('a','Go to required examination')
 exam.href='#memberpanel'
 exam.dataset.test=unit.key
 d.append(dl,quiz,make('h3','Supervised evaluation'),make('p',unit.skill),make('p','Review the local procedure and equipment instructions before the session. Stop for a safety concern. The evaluator must observe each assigned action, record omissions and repeat the exercise if needed. This exercise alone cannot qualify you for field operations.'),exam)
 return d
}
const library=byId('library')
const find=make('input')
find.type='search'
find.placeholder='Search all lessons or concepts'
find.setAttribute('aria-label',find.placeholder)
const links=make('div')
links.className='directory'
library.append(make('h2','Lesson directory'),find,links)
const local=byId('expanded')
for(const level of ['I','II']){
 local.append(make('h2','Firefighter '+level))
 for(const unit of units.filter(u=>u.level===level))local.append(lesson(unit))
}
for(const d of document.querySelectorAll('details[id^="lesson-"]')){
 const a=make('a',d.querySelector('summary').textContent.trim())
 a.href='#'+d.id
 a.onclick=()=>d.open=true
 links.append(a)
}
find.oninput=()=>{for(const a of links.children)a.hidden=!byId(a.hash.slice(1)).textContent.toLowerCase().includes(find.value.toLowerCase().trim())}
function reveal(){const d=byId(location.hash.slice(1));if(d?.tagName==='DETAILS'){d.open=true;d.scrollIntoView()}}
addEventListener('hashchange',reveal)
reveal()

function simulation(){
 const root=byId('simulation')
 const level=make('select')
 level.setAttribute('aria-label','Review level')
 level.add(new Option('Firefighter I','I'))
 level.add(new Option('Firefighter II','II'))
 const timing=make('select')
 timing.setAttribute('aria-label','Practice timing')
 timing.add(new Option('Untimed','0'))
 timing.add(new Option('100 minutes','100'))
 const history=make('details')
 history.append(make('summary','Scores during this visit'))
 const body=make('section')
 const clock=make('output')
 let timer
 const start=action('Start 100-question practice exam',()=>{
  const bank=units.filter(u=>u.level===level.value).flatMap(u=>u.items.flatMap(item=>[0,1].map(side=>({u,item,side}))))
  const questions=mixed(bank).slice(0,100)
  const responses=new Map()
  let index=0
  const deadline=Number(timing.value)?Date.now()+6000000:0
  start.disabled=level.disabled=timing.disabled=true
  function finish(){
   clearInterval(timer)
   start.disabled=level.disabled=timing.disabled=false
   clock.textContent=''
   const stats=new Map()
   const missed=make('details')
   missed.append(make('summary','Review missed and unanswered questions'))
   let score=0
   for(const q of questions){
    const {u,item,side}=q
    const v=stats.get(u.title)||[0,0]
    v[1]++
    if(responses.get(q)===item){score++;v[0]++}
    else missed.append(make('h4',item[side]),make('p','Your answer · '+(responses.get(q)?.[1-side]||'No answer')),make('p','Correct · '+item[1-side]+'. '+item[2]))
    stats.set(u.title,v)
   }
   const summary='FF '+level.value+' · '+score+'/100 · '+(100-responses.size)+' unanswered'
   history.append(make('p',summary))
   body.replaceChildren(make('h3',summary),make('p','Topics by score, lowest first'))
   for(const [k,v] of [...stats].sort((a,b)=>a[1][0]/a[1][1]-b[1][0]/b[1][1]))body.append(make('p',k+' · '+v.join('/')))
   body.append(missed)
   body.scrollIntoView()
  }
  function render(){
   const q=questions[index],{item,u,side}=q
   body.replaceChildren(make('p','Question '+(index+1)+' of 100 · '+responses.size+' answered'),make('h3',side?'Identify the term':'Choose the meaning'),make('p',item[side]))
   q.options??=mixed([item,...mixed(u.items.filter(i=>i!==item)).slice(0,3)])
   for(const opt of q.options){
    const b=action(opt[1-side],()=>{if(deadline&&Date.now()>=deadline)return finish();responses.set(q,opt);render()})
    b.setAttribute('aria-pressed',responses.get(q)===opt)
    body.append(b)
   }
   if(index)body.append(action('Previous',()=>{index--;render()}))
   if(index<99)body.append(action('Next',()=>{index++;render()}))
   body.append(action('Finish and score',()=>{if(responses.size===100||confirm('Count unanswered questions as incorrect?'))finish()}))
  }
  if(deadline){
   const tick=()=>{const left=Math.ceil((deadline-Date.now())/1000);if(left<=0)return finish();clock.textContent=Math.floor(left/60)+':'+String(left%60).padStart(2,'0')}
   tick();timer=setInterval(tick,500)
  }
  render()
 })
 root.append(make('h3','Comprehensive terminology practice'),make('p','100 original review items from the new study units. Timing and length are local study options. No official questions or course credit.'),level,timing,start,clock,body,history)
}
simulation()
window.renderIndex=(map,rows)=>{
 window.objectiveList=[]
 const documentGuide=make('a','Download department reference checklist (PDF)');documentGuide.href='TC356-training-sources.pdf';documentGuide.download='TC356-training-sources.pdf';documentGuide.className='studyLink';map.append(documentGuide)
 if(!rows?.length)return
 const filter=make('input')
 filter.type='search'
 filter.placeholder='Find an objective, skill sheet or module'
 filter.setAttribute('aria-label',filter.placeholder)
 map.append(filter)
 const entries=[]
 for(const r of rows){
  const d=make('details')
  d.append(make('summary',r.section+' · '+r.subject))
  let items
  try{items=JSON.parse(r.objectives)}catch{d.append(make('p',r.objectives));map.append(d);continue}
  for(const [code,page,keys,refs,sheets] of items){
   const box=make('article')
   const a=make('a',code+' · Manual PDF p. '+page)
   a.href='https://www.sffmatx.org/s/2025_03_Manual-75wd.pdf#page='+page
   a.target='_blank';a.rel='noopener'
   const [title,external,standards]=r.source_notes?.[code]||['',[],refs]
   window.objectiveList.push({code,page,title,keys,external,sheets})
   box.append(a,make('h4',title),make('p',standards.join(', ')||'Check standard in manual'),make('p',sheets.join(' · ')||'Consult coordinator for documentation'))
   if(external.length)box.append(make('p','Listed coursework · '+external.join(', ')))
   box.append(make('p','Study and assessment references'))
   window.appendStudyLinks(box,code)
   for(const k of keys){
    const l=make('a',byId('lesson-'+k)?.querySelector('summary').textContent||k)
    l.href='#lesson-'+k
    l.style.display='block'
    l.onclick=()=>byId('lesson-'+k).open=true
    box.append(l)
   }
   entries.push(box);d.append(box)
  }
  map.append(d)
 }
 filter.oninput=()=>{
  for(const box of entries)box.hidden=!box.textContent.toLowerCase().includes(filter.value.trim().toLowerCase())
  for(const d of map.querySelectorAll('details')){d.hidden=!d.querySelector('article:not([hidden])');d.open=!!filter.value&&!d.hidden}
 }
}

window.reviewEvidence=async function(db,root,member,me,checks,results,grades,courses,refresh,report){
 const {data,error}=await db.from('training_verifications').select('*').eq('member_id',member).order('evaluated_at',{ascending:false}).order('id',{ascending:false})
 if(error){root.append(make('p','Evidence unavailable · '+error.message));return}
 const canReview=member!==me.id&&['instructor','admin'].includes(me.role)
 if(['admin','instructor','command'].includes(me.role)&&window.objectiveList?.length){
  const panel=make('details')
  const list=window.objectiveList
  const count=list.filter(o=>data.find(v=>v.requirement==='Manual evidence · '+o.code)?.result==='passed').length
  panel.append(make('summary','Manual evidence references · '+count+' of '+list.length+' documented'))
  panel.append(make('p','Record official sheet references and evidence for the coordinator. These references do not change local grades or award credentials. Inspect all subparts on the linked page before recording documentation.'))
  const query=make('input');query.placeholder='Filter by objective, code or skill sheet';query.type='search'
  query.setAttribute('aria-label',query.placeholder)
  const picker=make('select')
  picker.setAttribute('aria-label','Manual objective')
  const detail=make('div')
  const draw=()=>{
   detail.replaceChildren()
   const o=list.find(x=>x.code===picker.value)
   if(!o)return detail.append(make('p','No matching objectives.'))
   const link=make('a','Manual · PDF page '+o.page)
   link.href='https://www.sffmatx.org/s/2025_03_Manual-75wd.pdf#page='+o.page
   link.target='_blank';link.rel='noopener'
   window.appendStudyLinks(detail,o.code)
   const requirement='Manual evidence · '+o.code
   detail.append(link,make('p',o.title),make('p',[...o.sheets,...o.external].join(' · ')||'Refer to the full manual for evidence guidance.'))
   for(const v of data.filter(v=>v.requirement===requirement))detail.append(make('p',v.result+' · '+new Date(v.evaluated_at).toLocaleDateString()+' · '+v.notes))
   if(!canReview)return
   const note=make('textarea')
   note.placeholder='Evidence location, date, evaluator and remaining gaps'
   const message=make('p')
   async function submit(result){
    if(!note.value.trim()){message.textContent='Include the evidence or gap.';return}
    if(!confirm('Save '+result.replace('_',' ')+' for '+o.code+' on this member record?'))return
    a.disabled=b.disabled=true
    const {error}=await db.from('training_verifications').insert({member_id:member,evaluator_id:me.id,course_id:o.keys[0],kind:'task',requirement,result,notes:note.value.trim()})
    if(error){message.textContent=error.message;a.disabled=b.disabled=false}
    else await refresh()
   }
   const a=action('Record documentation reviewed',()=>submit('passed')),b=action('Flag missing evidence',()=>submit('needs_review'))
   detail.append(note,a,b,message)
  }
  function fill(){
   picker.replaceChildren()
   for(const o of list.filter(o=>[o.code,o.title,...o.sheets,...o.external].join(' ').toLowerCase().includes(query.value.toLowerCase().trim()))){
    const v=data.find(v=>v.requirement==='Manual evidence · '+o.code)
    picker.add(new Option(o.code+' · '+(v?.result==='passed'?'Recorded':v?'Review':'Open')+' · '+o.title,o.code))
   }
   draw()
  }
  picker.onchange=draw;query.oninput=fill;fill()
  panel.append(query,picker,detail)
  root.append(panel)
  for(const o of list){
   const v=data.find(v=>v.requirement==='Manual evidence · '+o.code)
   report.push([report[1]?.[0],'Manual evidence',o.code+' · '+o.title,v?.result||'Unrecorded',v?.evaluated_at,v?.evaluator_id,v?.notes])
  }
 }
 const summary=make('details')
 summary.append(make('summary','Certification documentation · department review'))
 root.append(summary)
 summary.append(make('p','Record verified source documents here. Certificate uploads still require review. An application, fee, eligibility notice and official examinations are managed through SFFMA. Only SFFMA issues the credential.'))
 const shared=['Courage to Be Safe','Traffic Incident Management','Approved Cancer Awareness','SFFMA HazMat/WMD Awareness','SFFMA HazMat/WMD Operations and Mission-Specific Responsibilities']
 const options=[]
 const verified=req=>data.find(d=>d.requirement===req&&d.kind==='external')?.result==='passed'
 for(const level of ['I','II']){
  const base=level==='I'?['chain','radio','accountability','water','education','hose']:['ics','planning','evidence']
  const ids=base.concat(units.filter(u=>u.level===level).map(u=>u.key))
  const docs=[...shared,'FF '+level+' · coordinator verification of complete training documentation','FF '+level+' · Board written exam or approved reciprocity','FF '+level+' · Board skill exam or approved reciprocity']
  if(level==='II')docs.push('SFFMA structural Firefighter I certificate')
  const missing=docs.filter(x=>!verified(x))
  const pending=ids.filter(k=>!courses.some(c=>c.id===k)||!grades.some(g=>g.course_id===k&&g.passed)||!checks.some(s=>s.course_id===k)||checks.some(s=>s.course_id===k&&!results.find(r=>r.skill_id===s.id)?.passed))
  const state=pending.length||missing.length?'Incomplete':'Local checks recorded · confirm with coordinator'
  const headline='FF '+level+' · '+state+' · '+pending.length+' modules and '+missing.length+' documents outstanding'
  root.insertBefore(make('p',headline),summary)
  summary.append(make('h4','Firefighter '+level))
  report.push([me.id===member?me.full_name:report[1]?.[0],'Local review','FF '+level,state])
  for(const doc of docs){
   const row=data.find(d=>d.requirement===doc&&d.kind==='external')
   const status=verified(doc)?'Verified':row?'Needs review':'Pending'
   summary.append(make('p',doc+' · '+status))
   if(!options.includes(doc)){
    report.push([report[1]?.[0],'Evidence',doc,status,row?.evaluated_at,row?.evaluator_id,row?.notes])
    options.push(doc)
   }
  }
 }
 if(canReview){
  const select=make('select')
  select.setAttribute('aria-label','Source document')
  for(const x of options)select.add(new Option(x,x))
  const note=make('textarea')
  note.placeholder='Source, issue date, verification basis and reference'
  const output=make('p')
  output.setAttribute('role','status')
  const save=async result=>{
   if(!note.value.trim()){output.textContent='Document your review first.';return}
   const req=select.value
   if(!confirm('Record '+result.replace('_',' ')+' for '+req+'?'))return
   yes.disabled=no.disabled=true
   const {error}=await db.from('training_verifications').insert({member_id:member,evaluator_id:me.id,course_id:req.startsWith('FF II')?'coordination':'orientation',requirement:req,kind:'external',result,notes:note.value.trim()})
   if(error){output.textContent=error.message;yes.disabled=no.disabled=false}
   else await refresh()
  }
  const yes=action('Verify source document',()=>save('passed')),no=action('Return for review',()=>save('needs_review'))
  summary.append(select,note,yes,no,output)
 }
 const history=make('details')
 history.append(make('summary','Verification history'))
 for(const v of data){
  history.append(make('p',[v.requirement,v.result,new Date(v.evaluated_at).toLocaleString(),v.notes].join(' · ')))
  report.push([report[1]?.[0],'Verification history',v.requirement,v.result,v.evaluated_at,v.evaluator_id,v.notes])
 }
 summary.append(history)
}
