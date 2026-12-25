from playwright.sync_api import sync_playwright
import sys
url=sys.argv[1]
assert url.startswith('http://localhost:8766/')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 t=b.new_page(viewport={'width':360,'height':800},ignore_https_errors=True)
 t.on('pageerror',lambda e:print('error',str(e)[:110]))
 t.set_default_timeout(25000)
 import json
 keys=['orientation', 'chain', 'radio', 'accountability', 'health', 'survival', 'lighting', 'respiratory', 'behavior', 'combustion', 'construction', 'entry', 'ladders', 'rope', 'hose', 'streams', 'water', 'extinguishers', 'search', 'ventilation', 'control', 'salvage', 'wildland', 'origin', 'education', 'hazmat', 'ics', 'coordination', 'reports', 'testing', 'foam', 'extrication', 'vehicle', 'technical', 'inspection', 'outreach', 'planning', 'systems', 'evidence', 'collapse', 'pump']
 errors=[]
 t.on('pageerror',lambda e:errors.append(str(e)[:120]))
 t.on('console',lambda m:errors.append(m.text[:100]) if m.type=='error' else None)
 t.on('dialog',lambda d:d.accept())
 for role,w in [('admin',360),('admin',768),('admin',1280),('firefighter',1280)]:
  t.set_viewport_size(dict(width=w,height=844))
  active=True
  mock="""export function createClient(){
  const user={full_name:'Test',id:'mock',email:'mock@example.invalid'}
  const credits=[];const certs=[{id:'one',object_path:'peer/test.pdf',user_id:'peer',title:'Example ICS',provider:'Example',status:'pending',completed_on:'2026-09-01',hours:null},{id:'two',user_id:'peer',title:'Example TIM',provider:'Sample',status:'verified',completed_on:'2026-09-01',hours:null}]
  const chain={upsert(){return this},select(){return this},eq(){return this},neq(){return this},order(){return this},maybeSingle(){return {data:{active:ACTIVE,full_name:'Test',role:'ROLE',id:'mock'}}},data:[]}
  return {auth:{getUser:async()=>({data:{user}}),onAuthStateChange(){},signOut(){}},storage:{from:()=>({download:async()=>({data:new Blob(['synthetic'])}),getPublicUrl:()=>({data:{publicUrl:'icon-192.png'}})})},from:k=>k==='tc356_outside'?{...chain,data:credits}:k==='registration_profiles'?{...chain,data:[{program:'junior',username:'testjr',user_id:'junior1'},{program:'junior',username:'activejr',user_id:'junior2',junior_approved:true}]}:k==='external_training_records'?{...chain,data:certs,update(values){return {eq(key,id){return {eq(k,state){return {select(){const item=certs.find(c=>c.id===id&&c.status===state);if(item)Object.assign(item,values);return {data:item?[item]:[]}}}}}}}}}:k==='members'?{...chain,data:[{id:'peer',full_name:'Sample Learner',role:'firefighter',active:true}]}:k==='courses'?{...chain,data:COURSES}:chain,rpc:async(n,v)=>{
   if(n==='credit_certificate'){
    const item=certs.find(c=>c.id===v.p_certificate&&c.status===v.p_status)
    item.status='verified'
    credits.push({certificate_id:item.id,target:v.p_target})
    return {data:'synthetic'}
   }
   return {data:n==='academy_owner_access'?true:'KEY'}
  }}
  }""".replace('ROLE',role).replace('ACTIVE',str(active).lower()).replace('COURSES',json.dumps([dict(id=k,title=k) for k in ['external']])).replace('KEY',open('../.material').read())
  t.route('https://cdn.jsdelivr.net/**',lambda route:route.fulfill(body=mock,content_type='application/javascript'))
  t.goto(url+'?mock='+role+'#lesson-hazmat',wait_until='domcontentloaded')
  t.get_by_text('Sign out',exact=True).first.wait_for()
  t.wait_for_timeout(500)
  print(role,t.locator('#authstatus').inner_text(),t.evaluate('document.documentElement.scrollWidth'),errors[:4],flush=True)
  if role=='admin':
   assert not t.get_by_text('Add New Member',exact=True).count()
   t.get_by_text('Admin Dashboard',exact=True).click()
   t.get_by_text('Certificate review • 1 pending').wait_for()
   assert t.locator('[data-certificate]:visible').count()==1
   t.locator('.commandSummary button').first.click()
   assert t.get_by_label('Certificate status').input_value()=='pending'
   assert t.locator('.commandSummary b').all_text_contents()==['1','1','1']
   t.get_by_label('Search certificates').fill('sample learner')
   t.get_by_label('Certificate status').select_option('pending')
   assert t.locator('[data-certificate]:visible').count()==1
   assert 'Example ICS' in t.locator('[data-certificate]:visible').inner_text()
   with t.expect_download() as dl:
    t.locator('[data-certificate]:visible').get_by_text('Download certificate').click()
   assert dl.value.suggested_filename=='Sample_Learner-Example_ICS-2026-09-01.pdf'
   assert dl.value.path().read_text()=='synthetic'
   assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
   t.locator('[data-certificate]:visible textarea').fill('Checked provider and member')
   if w!=768:
    t.locator('[data-certificate]:visible select').select_option('module:entry')
   t.get_by_text('Accept & file',exact=True).first.click()
   t.get_by_text('No certificates awaiting review.').wait_for()
   assert not t.locator('[data-certificate]:visible').count()
   t.get_by_text('Accepted certificates by member',exact=True).click()
   t.get_by_text('Sample Learner • 2 accepted',exact=True).click()
   assert t.locator('.certificateFolder [data-certificate]:visible').count()==2
   assert not t.locator('.certificateFolder').get_by_text('Accept & file').count()
   assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
   if w!=768:
    linked=t.locator('.certificateFolder [data-certificate]').filter(has_text='Example ICS')
    linked.get_by_text('Credit applied •',exact=False).first.wait_for()
    linked.locator('select').select_option('section:02')
    linked.get_by_text('Apply academy credit').click()
    t.get_by_text('Credit applied • Section 02',exact=False).first.wait_for(state='attached')
    t.get_by_text('Sample Learner • 2 accepted',exact=True).click()
    assert linked.locator('option:disabled').count()==2
   t.get_by_text('Pending review',exact=True).click()
   assert not t.locator('[data-certificate]:visible').count()
   t.get_by_text('Add New Member & registrations',exact=True).click()
   t.get_by_text('Approve junior testjr',exact=True).wait_for()
   t.get_by_text('Pause junior access for activejr',exact=True).wait_for()
   t.get_by_text('Add New Member',exact=True).click()
   t.get_by_label('New member email').fill('qa@example.invalid')
   t.evaluate("""()=>{const b=[...document.querySelectorAll('button')].find(x=>x.textContent==='Refresh requests');for(let i=0;i<5;i++)b.onclick()}""")
   t.wait_for_timeout(500)
   for title in ['Add New Member','Sign out','Pending registrations','Refresh requests']:
    assert t.get_by_text(title,exact=True).count()==1,title
  else:
   t.goto(url+'?admin=1#memberpanel')
   t.get_by_text('Sign out',exact=True).first.wait_for()
   assert not t.locator('.adminGroup').count()
   assert not t.get_by_text('Add New Member').count()
  t.get_by_text('My Certificates & External Training',exact=True).first.wait_for(state='attached')
  assert 'My Certificates' in t.locator('body').text_content()
  t.evaluate("academyNavigate('practiceReview')")
  t.wait_for_selector('#reviewForm')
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
