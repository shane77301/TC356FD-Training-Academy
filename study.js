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
  form.addEventListener('submit',()=>{
    const missed=[]
    fields.forEach((field,i)=>{
      const correct=field.querySelector('[value="0"]')
      const note=field.querySelector('p')||document.createElement('p')
      if(!correct.checked) missed.push(field.querySelector('legend').textContent.split('.')[0])
      note.textContent=(correct.checked?'Correct. ':'Review · '+correct.parentElement.textContent.trim()+'. ')+reasons[i]
      field.append(note)
    })
    if(missed.length) result.textContent+=' Review questions '+missed.sort((a,b)=>a-b).join(', ')+'.'
    result.scrollIntoView({block:'center'})
  })
  for(const a of document.querySelectorAll('[data-test]')) a.onclick=e=>{
    e.preventDefault()
    const exam=document.getElementById('exam-'+a.dataset.test)
    if(exam) exam.click()
    else document.querySelector('#account').scrollIntoView()
  }
})()
