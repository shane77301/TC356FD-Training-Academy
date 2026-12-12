(() => {
 const manual='https://www.sffmatx.org/s/2025_03_Manual-75wd.pdf'
 const source=page=>{
  const a=make('a','SFFMA manual · printed page '+page)
  a.href=manual+'#page='+(page+1)
  a.target='_blank'
  a.rel='noopener'
  return a
 }
 const local={
  '01-I.02':'TC356 roster, response map and current operating procedures',
  '01-I.03':'department rules and training policies',
  '01-I.06':'member support contacts and confidentiality policy',
  '01-I.13':'local emergency operations plan',
  '03-I.03':'ladder labels, adopted load tables and service records',
  '04-I.01':'hose inventory by apparatus, length, size and use',
  '04-I.02':'apparatus appliance inventory and model sheets',
  '04-II.02':'approved hose test procedure and current equipment ratings',
  '06-I.15':'nozzle pressure and flow tables for the actual models',
  '06-II.07':'approved concentrate listing, application chart and disposal rules',
  '09-II.03':'adopted code edition and amendments',
  '09-II.06':'local storage limits for this use and material',
  '09-II.15':'approved preplan symbol key and survey form',
  '09-II.21':'adopted egress provisions for each occupancy',
  '10-I.01':'district supply map and seasonal source records',
  '10-I.13':'utility minimum sizes by residential, business and industrial use',
  '13-I.06':'assigned radio plan and approved training channels',
  '13-I.08':'alarm definitions and dispatch procedures',
  '13-II.01':'current first-alarm response map',
  '13-II.07':'current reporting platform and department forms',
  '15-I.01':'adopted live-fire edition, prerequisites, flow minima and signed training plan',
  '17-I.04':'local response time standards and route map',
  '18-I.06':'the assigned SCBA manual and respiratory protection program',
  '18-I.13':'authorized fill-station procedures and model instructions',
  '19-I.04':'rated rope tables for each material, construction and diameter',
  '19-I.05':'department-approved life safety rope ratings',
  '20-I.06':'actual extinguisher labels and manufacturer instructions'
 }
 const routes=new Map()
 const blocks=new Map()
 const cardLink=c=>{
  const a=make('a',c.tag+' · '+c.title)
  a.className='studyLink'
  a.href='#'+c.anchor
  a.onclick=()=>{byId('lesson-'+c.key).open=true;byId(c.anchor).open=true}
  return a
 }
 window.appendStudyLinks=(root,id)=>{
  for(const c of routes.get(id.replace('*',''))||[])root.append(cardLink(c))
 }
 for(const c of studyCards){
  c.anchor='study-'+c.tag.replace(/[^A-Za-z0-9]/g,'-')+'-'+c.key
  if(byId(c.anchor))c.anchor+='-extension'
  const d=make('details')
  d.id=c.anchor
  d.className='concept'
  d.append(make('summary',c.tag+' · '+c.title),make('p',c.lesson))
  const refs=make('details')
  refs.append(make('summary','Objectives and references'))
  for(const id of c.ids){
   const [name,page,star]=manualGuide[id]
   refs.append(make('p',id+(star?'*':'')+' · '+name),source(page))
   if(local[id])d.append(make('p','Confirm with your officer before applying this material · '+local[id]+'.'))
   if(!routes.has(id))routes.set(id,[])
   routes.get(id).push(c)
  }
  d.append(refs)
  if(!blocks.has(c.key)){
   const root=byId('lesson-'+c.key)
   const box=make('div')
   box.className='studyGroup'
   box.append(make('h3','Study by objective'))
   root.querySelector('summary').after(box)
   blocks.set(c.key,box)
  }
  blocks.get(c.key).append(d)
 }
 for(const [key,box] of blocks){
  const link=make('a','Take the recorded module exam')
  link.dataset.test=key;link.href='#memberpanel'
  box.append(link)
 }
 const index=make('details')
 index.id='guide'
 index.append(make('summary','Browse all 21 SFFMA sections'),make('p','March 2025 manual · An asterisk marks preparation SFFMA recommends before live fire training. Use the manual for the complete task and its subparts. An exam pass records department knowledge credit. Required physical demonstrations remain separate.'))
 const section=make('select'),level=make('select'),filter=make('input')
 section.setAttribute('aria-label','Manual section')
 level.setAttribute('aria-label','Firefighter level')
 section.add(new Option('All sections',''))
 manualSections.forEach((name,i)=>section.add(new Option((i+1)+' · '+name,String(i+1).padStart(2,'0'))))
 level.add(new Option('Both levels',''))
 for(const l of ['I','II'])level.add(new Option('Firefighter '+l,l))
 filter.type='search'
 filter.placeholder='Search by objective, topic or equipment'
 filter.setAttribute('aria-label',filter.placeholder)
 const count=make('p'),results=make('div')
 count.setAttribute('role','status')
 results.className='guideResults'
 index.append(section,level,filter,count,results)
 byId('library').querySelector('h2').after(index)
 const list=Object.entries(manualGuide).map(([id,[name,page,star]])=>{
  const row=make('article')
  row.append(make('strong',id+(star?'*':'')+' · '+name))
  window.appendStudyLinks(row,id)
  row.append(source(page))
  return {id,row,search:[id,name,...routes.get(id).flatMap(c=>[c.title,c.lesson])].join(' ').toLowerCase()}
 })
 function draw(){
  const items=list.filter(x=>x.id.startsWith(section.value)&&(!level.value||x.id.includes('-'+level.value+'.'))&&x.search.includes(filter.value.trim().toLowerCase()))
  count.textContent=items.length+' objectives'
  results.replaceChildren(...items.map(x=>x.row))
  results.scrollTop=0
 }
 section.onchange=level.onchange=filter.oninput=draw
 draw()
 function deepLink(){
  if(!location.hash.startsWith('#study-'))return
  const el=byId(location.hash.slice(1))
  if(!el)return
  el.closest('.unit,details[id^="lesson-"]').open=true
  el.open=true
  el.scrollIntoView()
 }
 addEventListener('hashchange',deepLink)
 deepLink()
})()
