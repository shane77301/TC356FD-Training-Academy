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
  return {auth:{getUser:async()=>({data:{user}}),onAuthStateChange(){},signOut(){}},storage:{from:()=>({download:async()=>({data:new Blob(['synthetic'])}),getPublicUrl:()=>({data:{publicUrl:'icon-192.png'}})})},from:k=>k==='tc356_evidence'?{...chain,data:[]}:k==='registration_profiles'?{...chain,data:[{program:'junior',username:'testjr',user_id:'junior1'},{program:'junior',username:'activejr',user_id:'junior2',junior_approved:true}]}:k==='external_training_records'?{...chain,data:certs,update(values){return {eq(key,id){return {eq(k,state){return {select(){const item=certs.find(c=>c.id===id&&c.status===state);if(item)Object.assign(item,values);return {data:item?[item]:[]}}}}}}}}}:k==='members'?{...chain,data:[user,{id:'absent',full_name:'Absent trainee',role:'firefighter',active:true},{id:'other',full_name:'Second'},{id:'peer',full_name:'Sample Learner',role:'firefighter',active:true}]}:k==='courses'?{...chain,data:COURSES}:chain,rpc:async (n,v)=>n==='send_academy_invitation'?(window.invited=v.p_email,{data:'ticket'}):n==='academy_invitation_status'?{data:window.reply}:n==='approve_outside'?(window.approval=v,{data:3}):n==='save_class_roster'?(window.batch=v,{data:'sample'}):({data:n==='academy_owner_access'?true:'KEY'})}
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
   email=t.get_by_label('New member email')
   for state in ['rejected','accepted']:
    t.evaluate('s=>window.reply=s',state)
    email.fill('mock@example.invalid')
    send=t.get_by_text('Send invitation',exact=True)
    send.click()
    assert send.is_disabled()
    t.get_by_text('Email service '+state,exact=False).wait_for(timeout=5000)
    assert t.evaluate('window.invited')=='mock@example.invalid'
    assert (email.input_value()=='')==(state=='accepted')
    assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
   assert not errors,errors
   print('Invitation checks passed',w)
