"""Mock data only. Never intercept credentials on a remotely served page."""
from playwright.sync_api import sync_playwright
from pathlib import Path
url='http://localhost:8766/'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for role,w in [('firefighter',360),('instructor',768),('admin',1280)]:
  t=b.new_page(viewport={'width':w,'height':850})
  errors=[]
  t.on('pageerror',lambda e:errors.append(str(e)[:100]))
  t.set_default_timeout(6000)
  mock="""export function createClient(){
   const user={id:'mock',full_name:'Test',role:'ROLE',active:true,email:'mock@example.invalid'}
   const done=[],grades=[],drafts={}
   function from(k){
    let data=k==='members'?[user,{id:'failed',full_name:'Unavailable'}]:k==='tc356_study'?[...done]:k==='tc356_quizzes'?[...grades]:[]
    return {data,select(){return this},eq(key,v){if(key==='learner'&&v==='failed')this.error=Error('Synthetic connection failure');return this},neq(){return this},order(){return this},in(){return this},single(){return {data:grades.at(-1)}},maybeSingle(){return {data:user}}}
   }
   return {auth:{getUser:async()=>({data:{user}}),onAuthStateChange(){},signOut(){}},storage:{from:()=>({getPublicUrl:()=>({data:{publicUrl:'icon-192.png'}})})},from,rpc:async(n,a)=>{
    if(n==='study_complete')done.push({lesson:a.p_lesson,reflection:a.p_reflection,completed:new Date()})
    if(n==='begin_section'){grades.push({section:a.p_section,attempt:1,id:a.p_section,questions:[{id:'1',choices:['Example A','Example B'],prompt:'['+recruitLessons.find(l=>l.code===a.p_section+'A').concepts[0].tag+'] Example prompt',module:'hose'}]});return {data:a.p_section}}
    if(n==='section_progress'){
      if(a.p_answers)drafts[a.p_id]={revision:a.p_revision+1,answers:{...a.p_answers}}
      return {data:structuredClone(drafts[a.p_id]||{revision:0,answers:{}})}
    }
    if(n==='finish_section'){a.p_answers=drafts[a.p_id].answers;Object.assign(grades.at(-1),{answers:[{id:'1',answer:a.p_answers['1'],ok:true}],score:100,passed:true,submitted:new Date()});return {data:100}}
    return {data:n==='academy_material_key'?'KEY':null}
   }}
  }""".replace('ROLE',role).replace('KEY',Path('../.material').read_text().strip())
  t.route('https://cdn.jsdelivr.net/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
  t.goto(url+'#study',wait_until='domcontentloaded')
  root=t.locator('.learn')
  root.locator('select[aria-label="Training section"]').wait_for()
  t.wait_for_function('window.recruitLessons?.length===42')
  assert t.evaluate('typeof reviewFiles')=='undefined'
  assert root.locator('.routeList button').count()==22
  if role=='instructor':
   root.get_by_label('Training history for').select_option('failed')
   root.get_by_text('Synthetic connection failure').wait_for()
   assert root.get_by_label('Training history for').input_value()=='mock'
  viewed=set()
  for n in range(1,22):
   section=str(n).zfill(2)
   root.get_by_label('Training section').select_option(section)
   assert root.get_by_text('Start section quiz').is_disabled()
   for suffix in 'AB':
    code=section+suffix
    assert code in root.locator('.studySummary button').inner_text()
    if suffix=='A':root.locator('.studySummary button').click()
    else:root.get_by_text('Continue to lesson '+code,exact=True).click()
    def advance(dest):
     root.evaluate('''(root,sel)=>{
      for(let i=0;i<60;i++){
       const pages=[...root.querySelectorAll('.walkPage:not([hidden])')]
       if(pages.length!==1||document.documentElement.scrollWidth>innerWidth)throw Error('layout '+sel)
       if(pages[0].querySelector(sel))return
       const next=root.querySelector('.walkNext')
       if(!next)throw Error('No next step for '+sel)
       next.click()
      }
      throw Error('too many steps')
     }''',dest)
    if code=='01A':
     root.get_by_text('Continue →',exact=True).click()
     root.get_by_text('← Back',exact=True).click()
     root.get_by_text('Continue →',exact=True).click()
     root.get_by_text('Leave lesson',exact=True).click()
     root.locator('.studySummary button').click()
     assert root.locator('.walkHeader strong').inner_text().startswith('Step 2 of')
    advance('.readGuide')
    guide=root.locator('.readGuide')
    guide.wait_for()
    assert not root.locator('img[alt*="illustrated recruit"]').count()
    if suffix=='A':assert guide.locator('svg,.commandMap').count()==1
    guide.get_by_text('Practice page',exact=True).click()
    assert guide.locator('li:visible').count()>=7
    assert guide.evaluate('e=>[...e.querySelectorAll("li,p,strong,span,button")].every(x=>x.scrollWidth<=x.clientWidth+1&&parseFloat(getComputedStyle(x).fontSize)>=16)')
    guide.get_by_text('Hide practice page').click()
    assert t.evaluate('document.documentElement.scrollWidth<=innerWidth'),code
    assert root.locator('summary').filter(has_text='Action Training Systems').count()==1
    assert root.locator('.supervision').count()==1
    advance('.tcSafety')
    check=root.locator('.tcSafety')
    assert check.count()==1
    check.locator('summary').first.click()
    assert len(check.locator('details p').first.inner_text())>75
    assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
    if code=='16B':assert check.locator('ol li').count()==16
    if section in ('04','06','10'):
     assert 'Supervised hands-on' in root.locator('.supervision').first.text_content()
    if code in ('06B','10A','10B'):
     field=check.locator('input')
     field.fill('999')
     check.get_by_text('Check calculation').click()
     assert 'try again' in check.locator('[role=status]').inner_text()
     field.fill({'06B':'24','10A':'27','10B':'120'}[code])
     check.get_by_text('Check calculation').click()
     assert 'Correct.' in check.locator('[role=status]').inner_text()
    if section=='16':
     skills=root.locator('.supervision li').all_text_contents()
     assert any('Mayday' in x for x in skills)==(suffix=='B')
     assert any('Lighting' in x for x in skills)==(suffix=='A')
    assert 'quiz pass records knowledge only' in root.locator('.supervision').first.text_content()
    advance('.teachback')
    root.locator('.teachback summary').click()
    assert len(root.locator('.teachback details p').inner_text())>100
    advance('video')
    videos=root.locator('video')
    for j in range(videos.count()):
     video=videos.nth(j)
     title=video.evaluate('v=>v.parentElement.firstChild.textContent')
     if title in viewed:continue
     video.evaluate('v=>{v.parentElement.open=true;v.muted=true}')
     t.wait_for_function("i=>document.querySelectorAll('.learn video')[i].readyState>=2",arg=j)
     video.evaluate('v=>v.play()')
     t.wait_for_function("i=>{const v=document.querySelectorAll('.learn video')[i];return v.currentTime>0 && v.textTracks[0].cues?.length>0}",arg=j)
     video.evaluate('v=>v.pause()')
     viewed.add(title)
    advance('form')
    root.locator('form textarea').fill('Synthetic class response')
    root.locator('input[type=checkbox]').check()
    root.get_by_text('Record lesson completion').click()
    root.locator('.supervision[aria-label="After classroom instruction"]').wait_for()
   root.get_by_text('Continue to section quiz',exact=True).click()
   assert root.locator('legend').first.inner_text()=='1. Example prompt'
   assert root.locator('input[type=radio]').first.bounding_box()['width']<=24
   root.locator('input[type=radio]').first.check()
   root.get_by_text('1 of 1 answered').wait_for()
   if n==1:
    root.get_by_text('Saved',exact=True).wait_for()
    root.get_by_text('Save and leave quiz').click()
    root.get_by_text('Resume section quiz').click()
    assert root.locator('input[type=radio]').first.is_checked()
   root.get_by_text('Submit quiz for grading').click()
   root.get_by_text('Retake section quiz').wait_for()
   reminder=root.locator('.supervision[aria-label="After classroom instruction"]')
   reminder.wait_for()
   if section in ('15','17','20'):assert 'Livingston Fire Academy' in reminder.inner_text()
   if n==1:
    t.once('dialog',lambda d:d.dismiss())
    root.get_by_text('Retake section quiz').click()
    assert root.locator('legend').count()==0
   root.get_by_text('Review this attempt').click()
   assert root.locator('[data-result][open]').count()==1
   root.locator('summary').filter(has_text='Example prompt').first.evaluate('el=>el.parentElement.open=true')
   assert root.locator('button').filter(has_text='Review '+section+'A •').count()==1
  assert root.locator('.studySummary button').count()==0
  root.locator('.routeList summary').click()
  t.evaluate('''()=>{window.print=()=>{const s=document.querySelector('.tcKnowledge');window.report=[s.querySelectorAll('tbody tr').length,s.innerText.includes('21/21 sections passed'),s.innerText.includes('Example prompt')]}}''')
  root.get_by_text('Print knowledge progress').click()
  assert t.evaluate('window.report')==[21,True,False]
  assert not t.locator('.tcKnowledge').count()
  with t.expect_download() as dl:root.get_by_text('Export section results and answers').click()
  assert dl.value.path().read_text().count('Example prompt')>=21
  assert len(viewed)==41,len(viewed)
  assert not errors,errors[:3]
  print(role,w,'42 lessons, 21 quizzes, 41 videos with captions',flush=True)
  t.close()
