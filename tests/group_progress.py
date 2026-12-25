from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 t=b.new_page()
 t.set_content('<main></main>')
 for f in ['learning','studyroom']:t.add_script_tag(content=Path('../paused/'+f+'.js').read_text())
 t.evaluate("""()=>{
 window.lessonBookmark=()=>null;window.supervisionNotice=()=>{}
 const db={from:k=>({select(){return this},eq(){return this},order(){return this},data:k==='tc356_group_progress'?['satisfactory','retest','pending'].map((assessment,i)=>({section:'0'+(i+1),assessment,completed:new Date().toISOString(),instructor:'Tester',method:'Group quiz'})):k==='tc356_study'?[{lesson:'01A'}]:[]})}
 studyRoom(document.querySelector('main'),{id:'member',full_name:'Test',role:'firefighter'},db)
 document.querySelector('details').open=true
 }""")
 t.wait_for_selector('.studySummary',timeout=3000)
 assert t.locator('.studySummary b').all_text_contents()==['6','1','0']
 assert 'Classroom quiz passed' in t.locator('.routeList').text_content()
 assert 'Classroom retest required' in t.locator('.routeList').text_content()
 assert 'Quiz ready' in t.locator('.routeList').text_content()
 assert 'undefined%' not in t.locator('main').text_content()
 print('Member progress passed')
 t.add_script_tag(content=Path('../paused/station.js').read_text())
 t.add_script_tag(content=Path('../paused/outside.js').read_text())
 t.evaluate("""()=>{
 const main=document.querySelector('main');main.replaceChildren()
 const db={from:k=>({select(){return this},eq(){return this},order(){return this},
 data:k==='tc356_group_progress'?[{section:'02',assessment:'satisfactory',outside:true,completed:'2025-01-01T18:00:00Z',topic:'School'}]:
 k==='tc356_outside'?['section:02','module:hose'].map(target=>({target,completed:'2025-01-01',provider:'School',certificate_id:'sample'})):[]})}
 studyRoom(main,{id:'member',full_name:'Test',role:'firefighter'},db,false,main)
 main.querySelector('.learn').open=true
 }""")
 t.wait_for_selector('.studySummary',timeout=3000)
 assert t.locator('.studySummary b').all_text_contents()==['2','1','0']
 assert 'Outside training passed' in t.locator('.routeList').text_content()
 assert 'undefined%' not in t.locator('main').text_content()
 assert 'Individual modules credited • 1' in t.locator('.memberProgress').text_content()
 assert 'Certificate verified' in t.locator('.memberProgress').text_content()
 print('Outside progress passed')
 for all_passed in [False,True]:
  t.evaluate("""all=>{
   const main=document.querySelector('main');main.replaceChildren()
   const exams=Array.from({length:all?21:4},(_,i)=>({id:i+1,section:String(i+1).padStart(2,'0'),submitted:!all&&i===3?null:'2025-01-01',passed:all||i!==1,score:90,questions:[],answers:[]}))
   const tables={tc356_quizzes:exams,tc356_study:['05A','06A','06B'].map(lesson=>({lesson})),tc356_quiz_reviews:all?[]:[{quiz:3,decision:'remediate'}]}
   const db={from:k=>({select(){return this},eq(){return this},order(){return this},in(){return this},data:tables[k]||[]})}
   studyRoom(main,{id:'member',full_name:'Test',role:'firefighter'},db,false,main)
  }""",all_passed)
  t.wait_for_selector('.progressHead',timeout=4000)
  assert t.locator('.progressHead span').inner_text()==('100%' if all_passed else '10%')
  t.get_by_text('View sections and results',exact=True).click()
  for status,n in (('Completed',21),) if all_passed else [('Completed',1),('Needs review',1),('In progress',2),('Quiz ready',1),('Retest needed',1),('Not started',15)]:
   t.locator('.memberProgress select').select_option(status)
   assert t.locator('.sectionResults button').count()==n,status
 print('Percentage and status checks passed')
 for passed in (False,True):
  t.evaluate("""passed=>{
   const main=document.querySelector('main');main.replaceChildren()
   const tables={tc356_outside:[{target:'module:construction',provider:'School',completed:'2025-01-01'}],tc356_group_progress:passed?[{section:'21',assessment:'satisfactory',outside:true,completed:'2025-01-01',topic:'School'}]:[]}
   const db={from:k=>({select(){return this},eq(){return this},order(){return this},data:tables[k]||[]})}
   studyRoom(main,{id:'member',full_name:'Test',role:'firefighter'},db,false,main)
  }""",passed)
  t.wait_for_selector('.progressHead',timeout=4000)
  assert t.locator('.progressHead span').inner_text()==('5%' if passed else '2%')
  last=t.locator('.sectionResults button').last
  assert ('Completed' if passed else 'In progress') in last.text_content()
  assert ('collapse awareness' in last.text_content())!=passed
 print('Construction module and full section progression passed')
 t.add_script_tag(content=Path('../paused/letters.js').read_text())
 t.evaluate("""()=>{
  const active=[{target:'section:21',completed:'2025-01-01',provider:'School'}]
  const c=academyCredit(active)
  if(!c.modules.has('construction')||!c.modules.has('collapse')||!c.item('21-II.03H'))throw Error('Section inheritance')
  const m=academyCredit([{...active[0],target:'module:construction'}])
  if(m.item('21-II.03H')||!m.item('21-I.01A')||m.modules.has('collapse'))throw Error('Scope')
  if(academyCredit([{...active[0],revoked:'yes'}]).modules.size)throw Error('Reversal')
  for(const [key,v] of Object.entries(stationData.classes)){
   const credit=academyCredit([{...active[0],target:'module:'+key}])
   if(credit.modules.size!==1||!credit.modules.has(key)||v.ids.some(id=>!credit.item(id)))throw Error(key)
  }
  const all=academyCredit(Array.from({length:21},(_,i)=>({...active[0],target:'section:'+String(i+1).padStart(2,'0')})))
  if(all.modules.size!==41)throw Error('Incomplete coverage')
  const panel=document.createElement('div');document.body.append(panel)
  letterStudy(()=>panel,recruitLessons.find(l=>l.code==='21A'),null,null,c)
  if(!panel.textContent.includes('Passed • approved equivalent'))throw Error('Missing knowledge pass')
 }""")
 print('All module scopes and section inheritance passed')
