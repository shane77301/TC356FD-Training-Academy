from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
url=sys.argv[1]
assert url.startswith('http://localhost:8766/')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 t=b.new_page(viewport={'width':360,'height':800},ignore_https_errors=True)
 t.on('pageerror',lambda e:print('error',str(e)[:110]))
 t.set_default_timeout(4500)
 import json
 keys=['orientation', 'chain', 'radio', 'accountability', 'health', 'survival', 'lighting', 'respiratory', 'behavior', 'combustion', 'construction', 'entry', 'ladders', 'rope', 'hose', 'streams', 'water', 'extinguishers', 'search', 'ventilation', 'control', 'salvage', 'wildland', 'origin', 'education', 'hazmat', 'ics', 'coordination', 'reports', 'testing', 'foam', 'extrication', 'vehicle', 'technical', 'inspection', 'outreach', 'planning', 'systems', 'evidence', 'collapse', 'pump']
 errors=[]
 t.on('pageerror',lambda e:errors.append(str(e)[:120]))
 t.on('console',lambda m:errors.append(m.text[:100]) if m.type=='error' else None)
 for role,w in [('admin',390),('admin',768),('admin',1280)]:
  t.set_viewport_size(dict(width=w,height=844))
  active=True
  mock="""export function createClient(){
  const user={full_name:'Test',id:'mock',email:'mock@example.invalid'}
  const chain={upsert(){return this},select(){return this},eq(){return this},neq(){return this},order(){return this},maybeSingle(){return {data:{active:ACTIVE,full_name:'Test',role:'ROLE',id:'mock'}}},data:[]}
  return {auth:{getUser:async()=>({data:{user}}),onAuthStateChange(){},signOut(){}},storage:{from:()=>({getPublicUrl:()=>({data:{publicUrl:'icon-192.png'}})})},from:k=>k==='courses'?{...chain,data:COURSES}:chain,rpc:async()=>({data:'KEY'})}
  }""".replace('ROLE',role).replace('ACTIVE',str(active).lower()).replace('COURSES',json.dumps([dict(id=k,title=k) for k in keys])).replace('KEY',open('../.station').read())
  t.route('https://cdn.jsdelivr.net/**',lambda route:route.fulfill(body=mock,content_type='application/javascript'))
  t.goto(url+'?instructor=1&mock='+role+str(w)+'#memberpanel',wait_until='domcontentloaded')
  t.locator('.schoolNav').wait_for()
  t.wait_for_timeout(500)
  print(role,t.locator('#authstatus').inner_text(),t.evaluate('document.documentElement.scrollWidth'),errors[:4],flush=True)
  assert not t.locator('#account').is_visible()
  assert not t.locator('#memberpanel').is_visible()
  assert not t.locator('#authstatus').is_visible()
  for path in ['guide','requiredTraining','practiceReview','academyCurriculum']:
   t.evaluate('id=>academyNavigate(id)',path)
   t.wait_for_timeout(70)
   print(path,t.evaluate('document.documentElement.scrollWidth'),flush=True)
  t.evaluate("academyNavigate('guide')")
  t.get_by_placeholder('Lesson, objective, skill, SOP or module').fill('')
  t.get_by_text('42 matched lessons',exact=True).wait_for()
  t.get_by_text('YouTube demonstrations • lesson assignments',exact=True).click()
  assert t.get_by_text('Open the supplied training playlist').get_attribute('href').endswith('PLlnFyVFquCpMuCZ0LwycCjENfP1AbVVsB')
  assert t.get_by_label('Matching binder lesson').locator('option').count()==42
  assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
  t.get_by_text('YouTube demonstrations • lesson assignments',exact=True).click()
  t.get_by_placeholder('Lesson, objective, skill, SOP or module').fill('02-I.02')
  t.get_by_text('1 matched lessons',exact=True).wait_for()
  for name in ('TC356-Recruit.pdf','TC356-Instructor.pdf','TC356-SOP-2026-12-23.pdf'):
   with t.expect_download() as d:t.get_by_text('Download '+name,exact=True).click()
   assert d.value.suggested_filename==name and d.value.path().stat().st_size>(750000 if name.startswith("TC356-SOP") else 1000000)
  t.evaluate("academyNavigate('lesson-entry')")
  t.wait_for_timeout(150)
  t.locator('.stepRail button').filter(has_text='02A').first.evaluate('e=>e.click()')
  if w!=390:t.get_by_text('Start from beginning',exact=True).click()
  def advance(sel):
   t.locator('.stage').evaluate('''(stage,sel)=>{
     while(!stage.querySelector('.walkPage:not([hidden]) '+sel)){
      const b=stage.querySelector('.walkNext')
      if(!b)throw Error('Missing '+sel)
      b.click()
     }
   }''',sel)
  advance('textarea[placeholder^="Describe one observation"]')
  t.route('https://player.vimeo.com/**',lambda r:r.fulfill(body=Path('../source/media/entry.mp4').read_bytes(),content_type='video/mp4'))
  assert t.locator('.stage summary').filter(has_text='Action Training Systems').evaluate('e=>e.parentElement.open')
  t.locator('.stage button').filter(has_text='Watch • Forcible Entry').click()
  t.wait_for_function("document.querySelector('.stage video')?.readyState>=2")
  t.locator('.stage button').filter(has_text='Compare with the lesson').click()
  t.get_by_text('Record an observation before comparing.').wait_for()
  advance('.readGuide svg')
  t.get_by_text('Practice page',exact=True).click()
  assert t.locator('.stage .readGuide li:visible').count()>=7
  t.wait_for_timeout(200)
  assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
  assert not errors,errors[:2]
  print('materials passed',w)
