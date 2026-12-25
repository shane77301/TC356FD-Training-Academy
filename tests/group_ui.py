from playwright.sync_api import sync_playwright
import sys
url=sys.argv[1]
assert url.startswith('http://localhost:8766/')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 t=b.new_page(viewport={'width':360,'height':800},ignore_https_errors=True)
 t.on('pageerror',lambda e:print('error',str(e)[:110]))
 t.set_default_timeout(30000)
 import json
 keys=['orientation', 'chain', 'radio', 'accountability', 'health', 'survival', 'lighting', 'respiratory', 'behavior', 'combustion', 'construction', 'entry', 'ladders', 'rope', 'hose', 'streams', 'water', 'extinguishers', 'search', 'ventilation', 'control', 'salvage', 'wildland', 'origin', 'education', 'hazmat', 'ics', 'coordination', 'reports', 'testing', 'foam', 'extrication', 'vehicle', 'technical', 'inspection', 'outreach', 'planning', 'systems', 'evidence', 'collapse', 'pump']
 errors=[]
 t.on('pageerror',lambda e:errors.append(str(e)[:120]))
 t.on('console',lambda m:errors.append(m.text[:100]) if m.type=='error' else None)
 t.on('dialog',lambda d:d.accept())
 for role,w in [('admin',360),('admin',768),('admin',1280)]:
  t.set_viewport_size(dict(width=w,height=844))
  active=True
  mock="""export function createClient(){
  const user={full_name:'Test',id:'mock',email:'mock@example.invalid'}
  const certs=[{id:'one',object_path:'peer/test.pdf',user_id:'mock',title:'Example ICS',provider:'Example',status:'pending',completed_on:'2026-09-01',hours:null},{id:'two',user_id:'peer',title:'Example TIM',provider:'Sample',status:'verified',completed_on:'2026-09-01',hours:null}]
  const chain={upsert(){return this},select(){return this},eq(){return this},neq(){return this},order(){return this},maybeSingle(){return {data:{active:ACTIVE,full_name:'Test',role:'ROLE',id:'mock'}}},data:[]}
  return {auth:{getUser:async()=>({data:{user}}),onAuthStateChange(){},signOut(){}},storage:{from:()=>({download:async()=>({data:new Blob(['synthetic'])}),getPublicUrl:()=>({data:{publicUrl:'icon-192.png'}})})},from:k=>k==='tc356_evidence'?{...chain,data:[]}:k==='registration_profiles'?{...chain,data:[{program:'junior',username:'testjr',user_id:'junior1'},{program:'junior',username:'activejr',user_id:'junior2',junior_approved:true}]}:k==='external_training_records'?{...chain,data:certs,update(values){return {eq(key,id){return {eq(k,state){return {select(){const item=certs.find(c=>c.id===id&&c.status===state);if(item)Object.assign(item,values);return {data:item?[item]:[]}}}}}}}}}:k==='members'?{...chain,data:[user,{id:'absent',full_name:'Absent trainee',role:'firefighter',active:true},{id:'other',full_name:'Second'},{id:'peer',full_name:'Sample Learner',role:'firefighter',active:true}]}:k==='courses'?{...chain,data:COURSES}:chain,rpc:async (n,v)=>n==='approve_outside'?(window.approval=v,{data:3}):n==='save_class_roster'?(window.batch=v,{data:'sample'}):({data:n==='academy_owner_access'?true:'KEY'})}
  }""".replace('ROLE',role).replace('ACTIVE',str(active).lower()).replace('COURSES',json.dumps([dict(id=k,title=k) for k in ['external']])).replace('KEY',open('../.material').read())
  t.route('https://cdn.jsdelivr.net/**',lambda route:route.fulfill(body=mock,content_type='application/javascript'))
  t.goto(url+'?mock='+role+'#lesson-hazmat',wait_until='domcontentloaded')
  t.get_by_text('Sign out',exact=True).first.wait_for()
  t.wait_for_timeout(500)
  print(role,t.locator('#authstatus').inner_text(),t.evaluate('document.documentElement.scrollWidth'),errors[:4],flush=True)
  if role=='admin':
   t.get_by_text('Admin Dashboard',exact=True).click()
   t.get_by_text('Accept & file',exact=True).first.wait_for()
   t.get_by_text('Approve outside training',exact=True).click()
   form=t.locator('details.adminGroup').filter(has_text='Approve outside training')
   pick=form.get_by_label('Training covered')
   pick.wait_for()
   assert pick.locator('option').count()==63
   pick.select_option('module:entry')
   form.get_by_label('Completion date').fill('2025-02-01')
   form.get_by_label('Instructor or provider').fill('Training school')
   assert not form.get_by_label('Course name and proof of completion').count()
   for label in ['Test (you)','Sample Learner','Second']:form.get_by_label(label,exact=True).check()
   form.get_by_label('I verified the selected members').check()
   assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
   form.get_by_text('Approve as passed & complete',exact=True).click()
   form.get_by_text('Passed & complete •',exact=False).first.wait_for()
   assert t.evaluate("approval.p_evidence===null&&approval.p_target==='module:entry'&&approval.p_members.length===3&&approval.p_members.includes('mock')&&approval.p_date==='2025-02-01'")
   form.get_by_text('Approve outside training',exact=True).click()
   if role=='admin' and w!=768:
    t.get_by_text('Teach a class',exact=True).click()
    picker=t.get_by_label('Classroom module',exact=True)
    assert picker.locator('option').count()==42
    picker.select_option('entry')
    link=t.get_by_text('Present module ↗',exact=True)
    assert link.get_attribute('target')=='_blank'
    assert link.get_attribute('href').endswith('?instructor=1&group=1#lesson-entry')
    t.get_by_text('Open attendance & quiz results',exact=True).click()
    t.get_by_label('Class module',exact=True).wait_for()
    assert t.get_by_label('Class module',exact=True).input_value()=='entry'
   else:
    t.get_by_text('Record group class & quiz',exact=True).click()
    t.get_by_label('Class module').select_option('entry')
   t.get_by_label('Group progress').select_option('02')
   f=t.locator('[data-roster] form').first
   assert f.get_by_label('Test (you)',exact=True).count()==1
   t.evaluate("""()=>{document.querySelector('#memberpanel').dataset.classToken='qa';dispatchEvent(new StorageEvent('storage',{key:'tcClass:qa',newValue:JSON.stringify({module:'entry',correct:9,total:10,score:90})}))}""")
   assert '90%' in f.locator('.classResult').inner_text()
   for label in ['Sample Learner','Second','Test (you)']:f.get_by_label(label,exact=True).check()
   f.get_by_label('Outcome').last.select_option('retest')
   f.get_by_text('Mark selected pending members as passed').click()
   assert f.get_by_label('Outcome').nth(1).input_value()=='satisfactory'
   assert f.get_by_label('Outcome').last.input_value()=='retest'
   for field in f.locator('input:visible').all():
    kind=field.evaluate('e=>e.type')
    if kind=='checkbox' and 'Absent trainee' not in field.locator('..').inner_text():field.check()
    elif kind=='datetime-local':field.fill('2026-01-01T10:00')
    elif kind=='number':field.fill('45')
    elif kind=='text' and not field.input_value():field.fill('Synthetic observation')
   assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
   f.get_by_text('Send makeup notices',exact=False).click()
   f.get_by_text('Notify all absent',exact=True).click()
   assert f.get_by_label('Notify Absent trainee').is_checked()
   f.get_by_text('Save class attendance',exact=True).click()
   t.get_by_text('Section 02 • 3 completed instruction',exact=False).first.wait_for()
   assert t.evaluate("batch.p_absent.join()==='absent'&&batch.p_section==='02'&&batch.p_attendance.map(x=>x.assessment).join()==='satisfactory,satisfactory,retest'")
