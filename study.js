(() => {
  const review = document.querySelector('#practiceReview')
  const form = document.querySelector('#reviewForm')
  const reasons = [
    'One supervisor keeps assignments consistent.',
    'Knowing crew identity and location helps command detect a missing team.',
    'An objective states the outcome that guides assignments.',
    'Clear, brief transmissions keep the channel available.',
    'Removing damaged items from service prevents another crew using them.',
    'Water moving through hose loses pressure to resistance.',
    'Delivery depends on usable water per round trip and the entire cycle time.',
    'Inspection finds defects before exposure.',
    'A safety data sheet describes hazards and protective measures.',
    'A safety officer monitors risk as conditions change.',
    'A survey records access, hazards and resources before a response.',
    'Review compares outcomes with objectives and identifies changes.',
    'Gauge readings express pressure, while flow is volume per unit time.',
    'The nozzle shapes the stream and controls discharge.',
    'Records show what was taught and what still needs evaluation.',
    'Rehabilitation supports rest, hydration and medical assessment.',
    'Checking readiness before dispatch allows time to address defects.',
    'Written procedures provide a consistent basis for routine actions.',
    'Teaching a specific behavior can reduce preventable injuries.',
    'A briefing and announced transfer keep leadership and assignments clear.'
  ]
  const fields = Array.from(form.querySelectorAll('fieldset'))
  const result = document.querySelector('#reviewScore')
  const reset = document.createElement('button')
  reset.type = 'button'
  reset.textContent = 'Shuffle and restart review'
  review.append(reset)
  function shuffle(items) {
    for (let i = items.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1))
      ;[items[i],items[j]] = [items[j],items[i]]
    }
    return items
  }
  function restart() {
    form.reset()
    result.textContent = ''
    const start = form.querySelector('button')
    shuffle([...fields]).forEach((field,i) => {
      field.querySelector('legend').textContent = field.querySelector('legend').textContent.replace(/^\d+/,i+1)
      field.querySelector('p')?.remove()
      field.append(...shuffle([...field.querySelectorAll('label')]))
      form.insertBefore(field,start)
    })
  }
  restart()
  reset.onclick = () => {restart(); review.scrollIntoView()}
  document.querySelectorAll('a[href="#practiceReview"]').forEach(a=>a.onclick=()=>review.open=true)
  const groups=['Command','Command','Command','Command','Equipment','Water','Water','Safety','Safety','Safety','Prevention','Command','Equipment','Water','Command','Safety','Equipment','Command','Prevention','Command']
  const controls=document.createElement('div')
  controls.innerHTML='<label>Topic <select><option>All subjects</option></select></label> <button type="button">Start timed round · 60 seconds per question</button><output></output><details><summary>Practice history on this page</summary><ol></ol></details>'
  review.insertBefore(controls,form)
  const select=controls.querySelector('select')
  for(const group of new Set(groups))select.add(new Option(group,group))
  const clock=controls.querySelector('output')
  const startTimer=controls.querySelector('button')
  let timer,deadline
  function stop(){
    clearInterval(timer)
    deadline=0
    clock.textContent=''
    startTimer.disabled=false
  }
  function resetRound(){
    stop()
    form.querySelectorAll('input,button').forEach(x=>x.disabled=false)
    restart()
    let n=0
    for(const field of form.querySelectorAll('fieldset')){
      field.hidden=select.selectedIndex>0&&groups[fields.indexOf(field)]!==select.value
      field.querySelectorAll('input').forEach(x=>x.disabled=field.hidden)
      if(!field.hidden){
        const legend=field.querySelector('legend')
        legend.textContent=legend.textContent.replace(/^\d+/,++n)
      }
    }
  }
  select.onchange=resetRound
  reset.onclick=()=>{resetRound();review.scrollIntoView()}
  startTimer.onclick=()=>{
    resetRound()
    startTimer.disabled=true
    deadline=Date.now()+60000*fields.filter(f=>!f.hidden).length
    function tick(){
      const left=Math.ceil((deadline-Date.now())/1000)
      if(left<=0)return grade(true)
      clock.textContent='Time left · '+Math.floor(left/60)+':'+String(left%60).padStart(2,'0')
    }
    timer=setInterval(tick,500)
    tick()
  }
  function grade(expired){
    stop()
    const stats=new Map()
    let total=0,score=0
    fields.forEach((field,i)=>{
      if(field.hidden)return
      total++
      const correct=field.querySelector('[value="0"]')
      const note=document.createElement('p')
      const group=groups[i]
      const counts=stats.get(group)||[0,0]
      counts[1]++
      if(correct.checked){score++;counts[0]++}
      stats.set(group,counts)
      note.textContent=(correct.checked?'Correct. ':'Review · '+correct.parentElement.textContent.trim()+'. ')+reasons[i]
      field.append(note)
    })
    form.querySelectorAll('input,button').forEach(x=>x.disabled=true)
    const breakdown=[...stats].sort((a,b)=>a[1][0]/a[1][1]-b[1][0]/b[1][1])
    result.textContent=(expired?'Time expired. ':'')+'Practice score '+score+'/'+total+' · '+breakdown.map(([g,c])=>g+' '+c.join('/')).join(' · ')+(score<total?'. Review '+breakdown[0][0]+' first.':'')
    const entry=document.createElement('li')
    entry.textContent=result.textContent
    controls.querySelector('ol').prepend(entry)
    result.scrollIntoView({block:'center'})
  }
  form.addEventListener('submit',e=>{e.preventDefault();grade(Boolean(deadline&&Date.now()>=deadline))})
  for(const a of document.querySelectorAll('[data-test]')) a.onclick=e=>{
    e.preventDefault()
    const exam=document.getElementById('exam-'+a.dataset.test)
    if(exam) exam.click()
    else document.querySelector('#account').scrollIntoView()
  }
})()
