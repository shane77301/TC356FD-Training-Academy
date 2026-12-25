from playwright.sync_api import sync_playwright
import sys
url=sys.argv[1]
assert url.startswith('http://localhost:8766/')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 t=b.new_page(viewport={'width':360,'height':800},ignore_https_errors=True)
 t.on('pageerror',lambda e:print('error',str(e)[:110]))
 t.set_default_timeout(20000)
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
  return {auth:{getUser:async()=>({data:{user}}),onAuthStateChange(){},signOut(){}},storage:{from:()=>({getPublicUrl:()=>({data:{publicUrl:'icon-192.png'}})})},from:k=>k==='tc356_outside'?{...chain,data:[],eq(col,id){this.data=id==='learner'?['section:21','module:extinguishers'].map(target=>({target,learner:id,completed:'2025-01-01',provider:'School'})):[];return this}}:k==='tc356_evidence'&&'ROLE'==='admin'?{...chain,data:[{kind:'classroom',subject:'learner',actor:'mock',seq:1,topic:'Orientation',started:'2026-01-01',minutes:30,detail:{module:'accountability',assessment:'satisfactory',notes:'Example'}}]}:k==='members'?{...chain,data:[{id:'mock',full_name:'Test'},{id:'learner',full_name:'Learner'}]}:k==='courses'?{...chain,data:COURSES}:chain,rpc:async n=>({data:n==='academy_owner_access'?true:'KEY'})}
  }""".replace('ROLE',role).replace('ACTIVE',str(active).lower()).replace('COURSES',json.dumps([dict(id=k,title=k) for k in ['external']])).replace('KEY',open('../.material').read())
  t.route('https://cdn.jsdelivr.net/**',lambda route:route.fulfill(body=mock,content_type='application/javascript'))
  t.goto(url+'?mock='+role+'#lesson-hazmat',wait_until='domcontentloaded')
  t.get_by_text('Sign out',exact=True).first.wait_for()
  t.wait_for_timeout(500)
  print(role,t.locator('#authstatus').inner_text(),t.evaluate('document.documentElement.scrollWidth'),errors[:4],flush=True)
  if role=='admin':
   t.get_by_text('Admin Dashboard',exact=True).click()
   t.get_by_text('Add New Member & registrations',exact=True).click()
   t.get_by_text('Add New Member',exact=True).click()
   t.get_by_label('New member email').fill('qa@example.invalid')
   t.evaluate("""()=>{const b=[...document.querySelectorAll('button')].find(x=>x.textContent==='Refresh requests');for(let i=0;i<5;i++)b.onclick()}""")
   t.wait_for_timeout(500)
   for title in ['Add New Member','Sign out','Pending registrations','Refresh requests']:
    assert t.get_by_text(title,exact=True).count()==1,title
  else: assert not t.get_by_text('Add New Member').count()
  if role=='admin': t.get_by_text('Quiz results, records & sign-offs',exact=True).click()
  t.locator('summary').filter(has_text='Demonstrations & Sign-Offs').click()
  t.get_by_text('Instructor demonstration station',exact=True).wait_for()
  if role=='admin':
   t.get_by_text('Station classroom • teach and take attendance',exact=True).click()
   assert t.get_by_label('Class module').locator('option').count()==41
   t.get_by_label('Class module').select_option('radio')
   assert t.get_by_text('Open instructor presentation ↗').get_attribute('href').endswith('#lesson-radio')
   assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
   t.get_by_label('Member for review').select_option('learner')
   t.get_by_text('Learner • TC356 record',exact=True).wait_for()
   t.get_by_text('Module outcomes • attendance, grades and skills',exact=True).click()
   assert t.locator('.tcLog summary').filter(has_text='No grade').count()==38
   assert t.locator('.tcLog summary').filter(has_text='Grade: Pass • Approved equivalent').count()==3
   assert t.locator('.tcLog summary').filter(has_text='satisfactory • No grade').count()==1
   t.get_by_text('Final results and retests',exact=True).click()
   assert t.locator('select[aria-label="Assessment"]').locator('option').count()==47
   t.locator('select[aria-label="Assessment"]').select_option('SFFMA II practical')
   assert not t.get_by_label('TC356 score • percent').is_visible()
  assert t.get_by_label('Choose a skill').locator('option').count()==110
  t.get_by_label('Choose a skill').select_option('3-5')
  if role=='admin':
   t.get_by_text('Record instructor demonstration',exact=True).click()
   t.get_by_text('Evaluate member performance',exact=True).click()
   assert t.locator('.tcLog select:has(option[value="U"])').count()==6
   assert t.locator('.tcLog input[type="file"]').count()==1
  else:
   assert not t.get_by_text('Evaluate member performance',exact=True).count()
   assert not t.get_by_label('Member for review').count()
  print(role,t.evaluate('document.documentElement.scrollWidth'),errors[:3])
  assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
  assert not errors
