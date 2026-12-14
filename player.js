(() => {
  const $=id=>document.getElementById(id)
  const node=(tag,cls='',text='')=>{
    const e=document.createElement(tag)
    e.className=cls
    if(text)e.textContent=text
    return e
  }
  const btn=(text,fn,cls='')=>{
    const b=node('button',cls,text)
    b.type='button';b.onclick=fn;return b
  }
  const link=(text,id,cls='')=>{
    const a=node('a',cls,text);a.href='#'+id;return a
  }
  const area=$('academyCurriculum'),account=$('account'),external=$('requiredTraining').closest('main')
  const sources=area.lastElementChild
  const practice=$('practiceReview'),guide=$('guide')
  const top=document.querySelector('body > main:first-of-type')
  const install=top.querySelector('details')
  const nav=node('nav','schoolNav')
  nav.setAttribute('aria-label','Academy')
  const routes=[['academyCurriculum','Courses'],['memberpanel','Sign in / dashboard'],['requiredTraining','External courses'],['practiceReview','Exam prep'],['guide','References']]
  for(const [id,text] of routes)nav.append(link(text,id))
  const manual=node('a','','SOP/SOG Library')
  manual.href='manual.html'
  nav.append(manual)
  top.replaceChildren(nav)
  top.className='schoolMenu'
  const home=node('div','courseHome'),player=node('div','classroom'),references=node('section','referenceDesk')
  const groups=[
    ['I','Firefighter I','orientation chain radio accountability health survival lighting respiratory behavior combustion construction entry ladders rope hose streams water extinguishers search ventilation control salvage wildland origin education hazmat'],
    ['II','Firefighter II','ics coordination reports testing foam extrication vehicle technical inspection outreach planning systems evidence collapse'],
    ['D','Department','pump']
  ]
  const courses=groups.flatMap(([level,label,ids])=>ids.split(' ').map(key=>{
    const source=$('lesson-'+key)
    const title=source.querySelector('summary').textContent.trim().replace(/^(FF|Firefighter) II? · /,'')
    const cards=studyCards.filter(c=>c.key===key)
    const sops=departmentSops.filter(sop=>sop.courses.includes(key))
    const sopSearch=sops.map(sop=>[sop.source,sop.title,sop.prompt].join(' ')).join(' ')
    return {key,title,source,cards,level,label,sops,unit:units.find(u=>u.key===key),search:(title+' '+source.textContent+' '+sopSearch).toLowerCase()}
  }))
  const deck=new Map(courses.map(c=>[c.key,c]))
  const title=node('h2','','Course library'),filters=node('div','courseFilters'),grid=node('div','courseGrid')
  const search=node('input');search.type='search';search.placeholder='Find a course or skill';search.setAttribute('aria-label',search.placeholder)
  const count=node('span','courseCount');count.setAttribute('aria-live','polite')
  const pages=node('div','coursePages'),resume=node('div','resume')
  let filter='all',page=0,active=null,current=0,member='guest',passed=new Set(),restore=()=>{},lastCard=null
  const perPage=6
  function read(key){
    try{return JSON.parse(localStorage.getItem('tc356:study:'+member+':'+key))}catch{return null}
  }
  function save(key,value){
    try{localStorage.setItem('tc356:study:'+member+':'+key,JSON.stringify(value))}catch{}
  }
  function fill(){
    const query=search.value.toLowerCase().trim()
    const matches=courses.filter(c=>(filter==='all'||filter===c.level)&&c.search.includes(query))
    const total=Math.ceil(matches.length/perPage)
    page=Math.max(0,Math.min(page,total-1))
    const last=deck.get(read('recent'))
    resume.replaceChildren()
    if(last)resume.append(link('Resume · '+last.title+' →','lesson-'+last.key,'continue'))
    grid.replaceChildren()
    count.textContent=matches.length+' courses'
    for(const c of matches.slice(page*perPage,(page+1)*perPage)){
      const state=read(c.key)
      const tile=link('','lesson-'+c.key,'courseTile')
      const badge=passed.has(c.key)?'Knowledge passed':state?'Resume step '+(state.step+1):'Start course'
      tile.append(node('small','',c.label),node('h3','',c.title),node('span','',badge+' →'))
      if(window.fieldFilms?.[c.key])tile.querySelector('small').append(' · FSRI film')
      grid.append(tile)
    }
    if(!matches.length)grid.append(node('p','','No matches. Try another topic or level.'))
    pages.replaceChildren()
    if(total>1){
      const turn=dir=>{page+=dir;fill();home.scrollIntoView({block:'start'});grid.firstChild.focus({preventScroll:true})}
      const prev=btn('← Previous',()=>turn(-1)),next=btn('Next →',()=>turn(1))
      prev.disabled=page===0;next.disabled=page===total-1
      pages.append(prev,node('span','',(page+1)+' / '+total),next)
    }
  }
  for(const [v,t] of [['all','All courses'],...groups]){
    const b=btn(t,()=>{
      filter=v;page=0
      for(const x of filters.children)x.setAttribute('aria-pressed',String(x===b))
      fill()
    })
    b.setAttribute('aria-pressed',String(v==='all'));filters.append(b)
  }
  search.oninput=()=>{page=0;fill()}
  const head=node('div','courseHead')
  head.append(title,count)
  home.append(head,resume,search,filters,grid,pages,install)
  const standards=sources.querySelector('aside')
  references.append(guide,standards)
  function sheetLink([key,level,type,file,page,code,title]){
    const a=link(title+' · FF '+level+' · '+type+' · PDF p. '+page,'','sheetLink')
    a.href='https://www.sffmatx.org/s/'+file+'.pdf#page='+page
    a.target='_blank';a.rel='noopener'
    a.title=code
    return a
  }
  const directory=node('section','sheetDirectory')
  const lookup=node('input'),kind=node('select'),rank=node('select'),matches=node('div')
  lookup.type='search';lookup.placeholder='Find a skill or course'
  lookup.setAttribute('aria-label',lookup.placeholder)
  for(const [control,label,values] of [[kind,'Sheet type',['Instruction','Testing']],[rank,'Firefighter level',['I','II']]]){
    control.setAttribute('aria-label',label)
    control.add(new Option('All · '+label,''))
    for(const v of values)control.add(new Option(v,v))
  }
  const more=btn('Show more',()=>listSheets(limit+6),'quiet')
  let limit=6
  function listSheets(n=6){
    limit=n
    const rows=skillSources.filter(([key,l,t,f,p,c,name])=>(!rank.value||rank.value===l)&&(!kind.value||kind.value===t)&&[c,name,deck.get(key).title].join(' ').toLowerCase().includes(lookup.value.trim().toLowerCase()))
    matches.replaceChildren(node('p','smallNote',rows.length+' matching sheets'),...rows.slice(0,n).map(sheetLink))
    more.hidden=n>=rows.length
  }
  for(const control of [lookup,kind,rank])control.oninput=()=>listSheets()
  directory.append(node('h2','','Practical skill sheets'),node('p','','Use Instruction to prepare for a supervised drill and Testing to review published examination criteria. PDF page numbers count from the start of each file. These links do not assign skills or record credit.'),lookup,kind,rank,matches,more)
  references.prepend(directory)
  listSheets()
  window.practiceCourses=()=>courses
  window.practiceIdentity=()=>member
  guide.open=true
  area.append(home,player,references)
  $('library').hidden=true;sources.hidden=true
  practice.querySelector('summary').style.display='none'
  practice.querySelector('summary').after(node('h2','','Optional SFFMA Exam Preparation'))
  const simulator=$('simulation'),quick=node('div'),modes=node('div','courseFilters')
  while(simulator.nextSibling)quick.append(simulator.nextSibling)
  practice.append(quick)
  simulator.before(modes)
  function selectMode(short){
    quick.hidden=!short;simulator.hidden=short
    for(const [i,button] of [...modes.children].entries())button.setAttribute('aria-pressed',String(i===Number(short)))
  }
  modes.append(btn('Full practice exam',()=>selectMode(false)),btn('Quick subject review',()=>selectMode(true)))
  selectMode(false)
  function move(el,box){
    const marker=document.createComment('course activity')
    el.before(marker);box.append(el)
    const old=restore;restore=()=>{marker.replaceWith(el);old()}
  }
  function cleanup(){
    player.querySelectorAll('video').forEach(v=>v.pause())
    restore();restore=()=>{}
    player.replaceChildren()
  }
  function practiceQuestion(box,prompt,answer,options,why){
    const status=node('div','coach')
    status.setAttribute('role','status')
    const controls=node('div','responses')
    box.append(node('p','situation',prompt),controls,status)
    for(const text of mixed([answer,...options])){
      const option=btn(text,()=>{
        const ok=text===answer
        for(const x of controls.children)x.className=''
        option.className=ok?'right':'wrong'
        status.replaceChildren(node('strong','',ok?'Correct. ':'Try again. '),document.createTextNode(why))
        if(ok)for(const x of controls.children)x.disabled=true
        status.scrollIntoView({block:'nearest'})
      })
      controls.append(option)
    }
  }
  function scenario(c,box){
    const [question,correct,a,b,reason]=courseCases[c.key]
    practiceQuestion(box,question,correct,[a,b],reason)
  }
  function video(c,box){
    const v=node('video')
    v.controls=true;v.playsInline=true;v.preload='metadata'
    v.src='media/'+c.key+'.mp4?v=natural2'
    v.setAttribute('aria-label',c.title+' narrated review')
    const track=node('track')
    track.kind='captions';track.label='English';track.srclang='en';track.src='captions/'+c.key+'.vtt?v=natural2'
    v.append(track)
    const note=node('p','smallNote','Synthetic narration · English captions available. Pause at each question to think through your answer.')
    const full=node('a','','Open video separately');full.href=v.src;full.target='_blank';full.rel='noopener'
    const transcript=node('div','transcript')
    transcript.hidden=true
    const toggle=btn('Show transcript',()=>{
      transcript.hidden=!transcript.hidden
      toggle.textContent=transcript.hidden?'Show transcript':'Hide transcript'
      toggle.setAttribute('aria-expanded',String(!transcript.hidden))
    },'quiet')
    for(const [i,line] of courseTranscripts[c.key].entries()){
      transcript.append(node(i%2?'p':'strong','',line))
    }
    const films=window.fieldFilms?.[c.key]||[]
    const lesson=node('div','academyVideo')
    lesson.append(v,note,full,toggle,transcript)
    if(!films.length){box.append(lesson);return}
    const chooser=node('div','filmChooser'),panel=node('section','fieldPanel')
    chooser.setAttribute('role','group')
    chooser.setAttribute('aria-label','Choose a lesson video')
    function switchVideo(index){
      for(const [i,b] of [...chooser.children].entries())b.setAttribute('aria-pressed',String(i===index))
      v.pause()
      panel.replaceChildren()
      lesson.hidden=index!==0
      panel.hidden=index===0
      if(!index)return
      const film=films[index-1]
      const frame=node('iframe','fieldPlayer')
      frame.title='Fire Safety Research Institute · '+film.title
      frame.referrerPolicy='strict-origin-when-cross-origin'
      frame.allow='fullscreen; picture-in-picture'
      frame.allowFullscreen=true
      frame.src='https://player.vimeo.com/video/'+film.id+'?dnt=1&autoplay=0'
      const source=node('a','','Open on the FSRI website ↗')
      source.href=film.source;source.target='_blank';source.rel='noopener noreferrer'
      panel.append(node('small','overline','Fire Safety Research Institute · '+film.duration),node('h3','',film.title),node('p','',film.watch),frame,source)
      const check=node('div','filmCheck')
      check.append(node('h3','','After watching'))
      practiceQuestion(check,film.question,film.correct,[film.other],film.why)
      panel.append(check)
    }
    chooser.append(btn('Academy review',()=>switchVideo(0)))
    films.forEach((film,i)=>chooser.append(btn('FSRI film · '+film.title+' ('+film.duration+')',()=>switchVideo(i+1))))
    lesson.append(node('p','smallNote','Optional films load from Vimeo only when selected. They illustrate research and do not authorize field operations.'))
    box.append(chooser,lesson,panel)
    switchVideo(0)

  }
  function cardPage(c,card,box){
    const p=node('div','reading')
    p.append(node('p','',card.lesson))
    const original=$(card.anchor)
    for(const note of original.querySelectorAll(':scope > p:not(:first-of-type)'))p.append(node('p','smallNote',note.textContent))
    const related=c.cards.filter(x=>x!==card)
    const choices=[card,...mixed(related),...mixed(studyCards.filter(x=>x.key!==c.key))]
    const candidates=choices.filter((x,i)=>choices.findIndex(y=>y.title===x.title)===i).slice(0,3)
    const review=btn('Practice matching',()=>{
      const pool=mixed(candidates)
      function match(){
        p.replaceChildren()
        const target=pool.pop()
        const lines=target.lesson.split(/(?<=[.!?])\s+/)
        box.querySelector('h2').textContent='Match the principle to the topic'
        practiceQuestion(p,lines.slice(-2).join(' '),target.title,candidates.filter(x=>x!==target).map(x=>x.title),lines[0])
        if(pool.length)p.append(btn('Next match',match))
        p.append(btn('Read again',()=>show(current),'quiet'))
      }
      match()
    },'quiet')
    p.append(review)
    box.append(p,node('p','smallNote','Objective '+card.tag))
  }
  function legacy(c,add){
    const s=c.source
    const scenario=s.querySelector('.scenarioLab')
    if(scenario)add('Written response',box=>{
      const field=scenario.querySelector('textarea')
      box.append(node('p','',scenario.querySelector('p').textContent))
      field.setAttribute('aria-label','Your response')
      move(field,box)
      const feedback=node('div','coach')
      box.append(btn('Compare your response',()=>{
        const answer=scenario.querySelector('details').cloneNode(true)
        answer.querySelector('summary').remove()
        feedback.textContent=field.value.trim()?answer.textContent.trim():'Write your response before comparing.'
      }),feedback)
    })
    const visual=s.querySelector('.visualLesson')
    if(visual)add('Visual walkthrough',box=>{
      const figures=[visual.querySelector('figure'),visual.querySelector(':scope > svg')]
      const frame=node('div','visualFrame')
      const steps=[...visual.querySelectorAll('ol li')].map(x=>x.textContent)
      let n=0
      function paint(){
        frame.replaceChildren(figures[n].cloneNode(true))
        if(n)frame.append(node('p','smallNote','Conceptual diagram. Check the equipment and procedures used by your department.'))
      }
      const change=btn('View labeled diagram',()=>{n=1-n;paint();change.textContent=n?'View overview':'View labeled diagram'},'quiet')
      paint();box.append(frame,change)
      const guide=node('ol')
      for(const text of steps)guide.append(node('li','',text))
      box.append(guide)
      const q=visual.querySelector('details p'),a=visual.querySelector('details details')
      if(q&&a){
        const answer=a.cloneNode(true);answer.querySelector('summary').remove()
        const out=node('p','coach')
        box.append(node('p','situation',q.textContent),btn('Check your reasoning',()=>out.textContent=answer.textContent.trim()),out)
      }
    })
    const chapters=[...s.querySelectorAll(':scope > h4,:scope > h3')]
    for(const h of chapters){
      if(['Knowledge instruction','Required supervised practical objectives'].includes(h.textContent))continue
      const nodes=[]
      for(let x=h.nextElementSibling;x&&x.matches('p,ul,ol');x=x.nextElementSibling){
        if(!x.textContent.startsWith('Pass the recorded exam'))nodes.push(x)
      }
      if(nodes.length)add(h.textContent,box=>nodes.forEach(x=>box.append(x.cloneNode(true))))
    }
    const fig=s.querySelector(':scope > figure'),aside=s.querySelector(':scope > aside')
    if(fig||aside)add('Further study',box=>{
      if(fig)box.append(fig.cloneNode(true))
      if(aside)box.append(aside.cloneNode(true))
    })
  }
  function departmentProcedures(c,box){
    box.append(node('p','smallNote','Review these TC356 procedures before the practical. Use the current department-issued manual and instructor direction for field application.'))
    for(const sop of c.sops){
      const section=node('section','procedure')
      const open=node('a','','Read full '+sop.source)
      open.href='manual.html?from='+c.key+'#'+sop.id
      const details=node('details')
      details.append(node('summary','','Department requirements'))
      for(const i of sop.points)renderProcedurePart(details,sop.body[i])
      const check=node('details')
      check.append(node('summary','','Check your answer'),node('p','',sop.answer))
      section.append(node('h3','',sop.source+' · '+sop.title),open,details,node('p','situation',sop.prompt),check)
      box.append(section)
    }
    for(const example of departmentScenarios.filter(e=>e.courses.includes(c.key))){
      const check=node('details')
      check.append(node('summary','','Discuss the scenario'),node('p','',example.answer))
      box.append(node('p','situation',example.prompt),check)
    }
  }
  function build(c){
    const steps=[]
    const add=(label,run,anchor)=>steps.push({label,run,anchor})
    add('Your first decision',box=>scenario(c,box))
    add('Watch and listen',box=>video(c,box))
    if(c.unit){
      const list=c.unit.items
      for(let start=0;start<list.length;start+=3){
        const slice=list.slice(start,start+3)
        add('Key concepts '+(1+start/3),box=>{
          let idx=0
          const body=node('div','flashcard')
          function draw(){
            const [term,def,why]=slice[idx]
            body.replaceChildren(node('small','','Card '+(idx+1)+' of '+slice.length),node('h3','',term),node('p','',def+'.'))
            const expand=btn('How does this apply?',()=>{
              expand.remove()
              body.append(node('p','coach',why),btn(idx===slice.length-1?'Review cards':'Next card →',()=>{idx=(idx+1)%slice.length;draw()}))
            })
            body.append(expand)
          }
          draw();box.append(body)
        })
      }
    }else legacy(c,add)
    for(const card of c.cards)add(card.title,box=>cardPage(c,card,box),card.anchor)
    for(const lab of c.source.querySelectorAll(':scope > section')){
      if(lab.querySelector('video')||lab.matches('.visualLesson,.scenarioLab'))continue
      add(lab.querySelector('h3')?.textContent||'Skill lab',box=>move(lab,box))
    }
    add('Knowledge check',box=>{
      const lines=courseTranscripts[c.key]
      const pool=mixed(c.unit?.items||lines.flatMap((line,i)=>i%2?[[line,lines[i-1],line]]:[]))
      let n=0
      const next=()=>{
        box.querySelectorAll('.situation,.responses,.coach,.another').forEach(x=>x.remove())
        const item=pool[n++%pool.length]
        practiceQuestion(box,item[1],item[0],mixed(pool.filter(x=>x!==item)).slice(0,3).map(x=>x[0]),item[2])
        box.append(btn('Another question',next,'quiet another'))
      }
      next()
    })
    if(c.sops.length)add('TC356 department procedures',box=>departmentProcedures(c,box),'sop-'+c.key)
    add('Practical and exam',box=>{
      box.append(node('h3','','Supervised training'))
      const tasks=c.source.querySelector(':scope > ul')
      if(tasks)box.append(tasks.cloneNode(true))
      else box.append(node('p','',c.unit?.skill||c.source.querySelector(':scope > p').textContent))
      box.append(node('p','smallNote','Practice does not award credit. Pass the recorded 10-question exam at 80% or higher. An authorized evaluator records hands-on performance separately.'))
      const sheets=skillSources.filter(row=>row[0]===c.key)
      const prep=node('div','drill')
      const check=node('p','coach')
      check.setAttribute('role','status')
      prep.append(node('h3','','Prepare for the drill'),node('p','','Review each item with your instructor. This self-check clears when you leave.'))
      for(const text of ['Identify the task and explain the required result.','Locate the equipment list and confirm the setup with your evaluator.','Explain hazards, protective measures and when to stop.','Review the scoring criteria and how to repeat a missed step.']){
        const label=node('label'),tick=node('input')
        tick.type='checkbox'
        tick.onchange=()=>{
          const count=prep.querySelectorAll('input:checked').length
          check.textContent=count===4?'Discussion complete. Wait for instructor authorization before practice.':count+' of 4 items reviewed'
        }
        label.append(tick,document.createTextNode(text));prep.append(label)
      }
      prep.append(check)
      if(sheets.length){
        const select=node('select'),result=node('div')
        select.setAttribute('aria-label','Related SFFMA skill sheet')
        select.add(new Option('Related skill sheets ('+sheets.length+')',''))
        sheets.forEach((r,i)=>select.add(new Option(r[2]+' · '+r[6],i)))
        select.onchange=()=>result.replaceChildren(...(select.value?[sheetLink(sheets[select.value])]:[]))
        prep.append(select,result)
      }
      prep.append(link('Browse all skill sheets','guide'))
      box.append(prep)
      const start=btn('Go to recorded exam',()=>{
        const exam=$('exam-'+c.key)
        location.hash='memberpanel'
        if(exam)setTimeout(()=>{exam.scrollIntoView({block:'center'});exam.click()},80)
      })
      box.append(start,link('Return to library','academyCurriculum','returnLibrary'))
    })
    return steps
  }
  const sheet=node('div','lessonSheet')
  const bar=node('div','lessonBar')
  const stage=node('section','stage')
  const rail=node('div','stepRail')
  const foot=node('div','stepNav')
  const body=node('div','courseBody')
  function show(index,scroll=true){
    cleanup()
    const c=active
    current=Math.max(0,Math.min(index,c.steps.length-1))
    const step=c.steps[current]
    const title=node('h2','',step.label)
    title.tabIndex=-1
    stage.replaceChildren(node('small','overline','STEP '+(current+1)+' OF '+c.steps.length),title)
    if(c.key==='hazmat'){
      const online=node('details','localRules')
      online.open=current===0
      online.append(node('summary','','HCFMO online training and signup'))
      for(const part of $('hazmatOnline').children)online.append(part.cloneNode(true))
      stage.append(online)
    }
    if(c.sops.length && step.anchor!=='sop-'+c.key){
      const notice=node('aside','localRules')
      notice.append(link('Review TC356 requirements before practice','sop-'+c.key))
      if(c.sops.some(s=>[114,119,125,127].includes(s.id)))
        notice.append(node('p','','SOP 114 · Recruits currently in recruit training must not mask up under any circumstances. Respiratory protection course completion is required before mask-up. Verify eligibility with your instructor.'))
      stage.append(notice)
    }
    step.run(stage)
    const progress=node('progress')
    progress.max=c.steps.length;progress.value=current+1;progress.setAttribute('aria-label','Position in this course')
    bar.replaceChildren(link('← Courses','academyCurriculum'),node('strong','',c.title),progress)
    rail.replaceChildren()
    rail.setAttribute('aria-label','Course steps')
    c.steps.forEach((s,i)=>{
      const b=btn((i+1)+'. '+s.label,()=>show(i))
      if(i===current)b.setAttribute('aria-current','step')
      rail.append(b)
    })
    const previous=btn('← Back',()=>show(current-1),'quiet')
    previous.disabled=!current
    const outline=btn('Steps',()=>{rail.classList.toggle('expanded');outline.setAttribute('aria-expanded',rail.classList.contains('expanded'))},'mobileSteps')
    rail.classList.remove('expanded')
    foot.replaceChildren(previous,outline,current<c.steps.length-1?btn('Next →',()=>show(current+1)):link('Courses','academyCurriculum'))
    sheet.replaceChildren(stage,foot)
    body.replaceChildren(rail,sheet)
    player.append(bar,body)
    save(c.key,{step:current,sopStep:c.sops.length>0});save('recent',c.key)
    const route=step.anchor||'lesson-'+c.key
    if(location.hash!=='#'+route)history.replaceState(null,'','#'+route)
    if(scroll){player.scrollIntoView({block:'start'});title.focus({preventScroll:true})}
  }
  function resumeStep(c){
    const state=read(c.key)
    if(c.sops.length&&!state?.sopStep&&state?.step===c.steps.length-2)return state.step+1
    return state?.step||0
  }
  function route(){
    const id=location.hash.slice(1)
    let c=deck.get(id.replace(/^lesson-/,''))
    if(id.startsWith('sop-'))c=deck.get(id.slice(4))
    if(id.startsWith('study-'))c=deck.get(studyCards.find(x=>x.anchor===id)?.key)
    const login=['account','memberpanel','login','register'].includes(id)||id.includes('access_token=')||id.includes('type=recovery')||id.startsWith('exam-')
    const tab=login?'memberpanel':['practiceReview','guide','requiredTraining'].includes(id)?id:'academyCurriculum'
    for(const a of nav.children)a.setAttribute('aria-current',a.hash==='#'+tab?'page':'false')
    area.hidden=login||tab==='requiredTraining'
    account.hidden=!login;external.hidden=tab!=='requiredTraining'
    practice.hidden=tab!=='practiceReview';practice.open=!practice.hidden
    references.hidden=tab!=='guide'
    player.hidden=!c
    home.hidden=!!c||tab!=='academyCurriculum'
    cleanup()
    active=c
    if(c){
      if(!c.source.open)c.source.open=true
      else c.source.ontoggle?.()
      c.steps??=build(c)
      const at=c.steps.findIndex(x=>x.anchor===id)
      show(at>=0?at:resumeStep(c))
    }else{
      fill()
      if(id&&!id.includes('access_token='))top.scrollIntoView()
    }
  }
  window.academyMember=(id,grades=[])=>{
    const changed=member!==id
    nav.children[1].textContent=id?"Member dashboard":"Sign in / dashboard"
    if(changed)window.resetSimulation?.()
    member=id;passed=new Set(grades)
    if(active&&changed&&!/^#(?:study|sop)-/.test(location.hash))show(resumeStep(active),false)
    fill()
  }
  window.academyNavigate=id=>{if(location.hash==='#'+id)route();else location.hash=id}
  window.addEventListener('hashchange',route)
  route()
})()
