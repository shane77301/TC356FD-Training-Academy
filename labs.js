(()=>{
  function lab(key,title,svg,parts){
    const box=make('section')
    box.append(make('h3',title),make('p','Conceptual side view · Select the named part. Shapes and proportions vary by manufacturer.'))
    const target=make('strong')
    box.append(target)
    const frame=make('div')
    frame.innerHTML='<svg viewBox="0 0 340 282" width="100%" role="img" aria-label="'+title+' with numbered leader lines"><rect width="340" height="282" rx="12" fill="#eef3f6"/><g stroke="#17344e" stroke-linejoin="round" fill="none">'+svg+'</g>'+parts.map(([label,x,y,a,b],i)=>'<path stroke="#935317" stroke-width="2" d="M'+x+' '+y+' L'+a+' '+b+'"/><circle cx="'+x+'" cy="'+y+'" r="4" fill="#935317"/><circle cx="'+a+'" cy="'+b+'" r="15" fill="#10263b"/><text x="'+a+'" y="'+(b+6)+'" text-anchor="middle" font-size="17" fill="#fff">'+(i+1)+'</text>').join('')+'</svg>'
    const output=make('p');output.setAttribute('aria-live','polite')
    const choices=make('div');choices.className='partChoices'
    const order=mixed(parts)
    let current=0
    function next(){target.textContent='Locate the '+order[current][0]}
    parts.forEach((part,i)=>choices.append(action(String(i+1),()=>{
      if(part!==order[current]){output.textContent='That is the '+part[0]+'. Check the leader line and try again.';return}
      output.textContent='Correct · '+part[0]+'. '+part[5]
      current++
      if(current===order.length){target.textContent='All parts identified.';choices.hidden=true}
      else next()
    })))
    box.append(frame,choices,output,action('Restart identification',()=>{current=0;output.textContent='';choices.hidden=false;next()}))
    next()
    byId('lesson-'+key).querySelector('dl').before(box)
  }
  lab('ladders','Single-section ground ladder',
    '<path stroke-width="9" d="M117 22V252M219 22V252"/><path stroke-width="6" d="M117 45H219M117 82H219M117 119H219M117 156H219M117 193H219M117 230H219"/><path stroke-width="11" d="M109 253H125M211 253H227"/>',
    [['beam',117,102,43,102,'The rails support the rungs.'],['rung',187,156,293,162,'Check for secure attachment and damage.'],['butt',219,253,293,249,'This end bears on the supporting surface.'],['tip',117,22,43,30,'This is the upper end.']])
  lab('extinguishers','Stored-pressure extinguisher with hose',
    '<rect x="128" y="87" width="92" height="164" rx="26" fill="#a23132" stroke-width="3"/><path stroke-width="14" d="M174 87V53"/><path stroke-width="8" d="M167 53L246 28M173 58L246 68"/><circle cx="161" cy="64" r="16" fill="white" stroke-width="4"/><path stroke-width="2" d="M161 64L166 53"/><path stroke-width="9" d="M147 57Q80 45 96 112L101 166"/><path stroke-width="15" d="M101 166L106 221"/><rect x="142" y="124" width="64" height="79" fill="#fff"/><path stroke-width="3" d="M150 140H198M150 150H198M150 160H198M150 170H190"/>',
    [['pressure gauge',161,64,86,24,'Check the indicated range alongside the rest of the inspection.'],['hose',98,130,34,130,'Look for damage, obstruction and deterioration.'],['operating lever',224,35,296,38,'Check condition without accidental discharge.'],['instruction label',176,173,293,170,'Read the listed classes and limitations.'],['cylinder',179,236,293,241,'Remove damaged units from service.']])
  for(const [key,title,label,unit,factor,explanation] of [
    ['collapse','Retained water load','Gallons retained','lb',8.34,'This estimate ignores drainage and distribution. It cannot establish structural safety.'],
    ['foam','Classroom proportioning','Gallons of finished solution','gallons of concentrate',0.03,'Fixed 3% arithmetic example only. Actual use depends on the product listing, fuel and approved response plan.'],
    ['ladders','Approximate ladder geometry','Vertical rise in feet','feet of setback',0.25,'The four-to-one estimate uses vertical rise. Confirm the actual angle with the manufacturer’s instructions.']
  ]){
    const panel=make('section'),field=make('input'),response=make('output')
    field.type='number';field.min='0';field.step='any';field.value='20'
    const caption=make('label',label);caption.append(field)
    field.oninput=()=>{response.textContent=field.value!==''&&field.validity.valid&&Number.isFinite(field.valueAsNumber*factor)?' × '+factor+' = '+Number((field.valueAsNumber*factor).toFixed(3))+' '+unit:' Enter a nonnegative number.'}
    field.oninput()
    panel.append(make('h3',title),caption,response,make('p',explanation))
    byId('lesson-'+key).querySelector('dl').after(panel)
  }
})()
