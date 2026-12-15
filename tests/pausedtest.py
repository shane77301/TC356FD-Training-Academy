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
 for role,w in [('admin',390),('firefighter',1280)]:
  t.set_viewport_size(dict(width=w,height=844))
  active=True
  mock="""export function createClient(){
  const user={full_name:'Test',id:'mock',email:'mock@example.invalid'}
  const chain={upsert(){return this},select(){return this},eq(){return this},neq(){return this},order(){return this},maybeSingle(){return {data:{active:ACTIVE,full_name:'Test',role:'ROLE',id:'mock'}}},data:[]}
  return {auth:{getUser:async()=>({data:{user}}),onAuthStateChange(){},signOut(){}},storage:{from:()=>({getPublicUrl:()=>({data:{publicUrl:'icon-192.png'}})})},from:k=>k==='courses'?{...chain,data:COURSES}:chain,rpc:async()=>({data:'KEY'})}
  }""".replace('ROLE',role).replace('ACTIVE',str(active).lower()).replace('COURSES',json.dumps([dict(id=k,title=k) for k in ['external']])).replace('KEY',open('../.material').read())
  t.route('https://cdn.jsdelivr.net/**',lambda route:route.fulfill(body=mock,content_type='application/javascript'))
  t.goto(url+'?mock='+role+'#lesson-hazmat',wait_until='domcontentloaded')
  t.get_by_text('Sign out',exact=True).first.wait_for()
  t.wait_for_timeout(500)
  print(role,t.locator('#authstatus').inner_text(),t.evaluate('document.documentElement.scrollWidth'),errors[:4],flush=True)
  if role=='admin':
   t.get_by_text('Add New Member',exact=True).click()
   t.get_by_label('New member email').fill('qa@example.invalid')
   t.evaluate("""()=>{const b=[...document.querySelectorAll('button')].find(x=>x.textContent==='Refresh requests');for(let i=0;i<5;i++)b.onclick()}""")
   t.wait_for_timeout(500)
   for title in ['Add New Member','Sign out','Pending registrations','Refresh requests']:
    assert t.get_by_text(title,exact=True).count()==1,title
  else: assert not t.get_by_text('Add New Member').count()
  assert 'My Certificates' in t.locator('body').inner_text()
  t.evaluate("academyNavigate('practiceReview')")
  t.wait_for_selector('#reviewForm')
  if role=='admin':t.on('dialog',lambda d:d.accept())
  for level in ['I','II']:
   t.get_by_label('Review level').select_option(level)
   t.get_by_text('Start 100-question practice exam',exact=True).click()
   t.get_by_text('Finish and score',exact=True).click()
   assert '100 unanswered' in t.locator('#simulation').inner_text()
  assert t.locator('#reviewForm fieldset').count()==20
  assert t.locator('#requiredTraining a[href*="IS-"]').count()>=4
  for path in ['guide','requiredTraining','practiceReview','academyCurriculum','exam-hose','sop-chain','study-123','lesson-radio']:
   t.evaluate('id=>academyNavigate(id)',path)
   t.wait_for_timeout(90)
   assert not t.locator('.courseTile,video,.stage,#academyCurriculum,a[href^="#lesson-"]').count()
   assert t.locator({'practiceReview':'#reviewForm','guide':'#references .sheetDirectory','requiredTraining':'#hazmatOnline'}.get(path,'#account')).is_visible(),path
  t.goto(url+'manual.html?from=radio#106',wait_until='domcontentloaded')
  t.locator('article h2').wait_for()
  assert 'Related lessons' not in t.locator('body').inner_text()
  for i in range(105,134):
   t.evaluate('i=>location.hash=i',i)
   t.wait_for_function('i=>document.querySelector("article h2")?.textContent.includes(i)',arg=str(i))
  print('checked',role,errors[:3])
