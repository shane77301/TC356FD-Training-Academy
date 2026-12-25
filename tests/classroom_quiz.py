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
 for role,w in [('admin',390),('admin',768),('admin',1280)]:
  t.set_viewport_size(dict(width=w,height=844))
  active=True
  mock="""export function createClient(){
  const user={full_name:'Test',id:'mock',email:'mock@example.invalid'}
  const chain={upsert(){return this},select(){return this},eq(){return this},neq(){return this},order(){return this},maybeSingle(){return {data:{active:ACTIVE,full_name:'Test',role:'ROLE',id:'mock'}}},data:[]}
  return {auth:{getUser:async()=>({data:{user}}),onAuthStateChange(){},signOut(){}},storage:{from:()=>({getPublicUrl:()=>({data:{publicUrl:'icon-192.png'}})})},from:k=>k==='courses'?{...chain,data:COURSES}:chain,rpc:async()=>({data:'KEY'})}
  }""".replace('ROLE',role).replace('ACTIVE',str(active).lower()).replace('COURSES',json.dumps([dict(id=k,title=k) for k in keys])).replace('KEY',open('../.station').read())
  t.route('https://cdn.jsdelivr.net/**',lambda route:route.fulfill(body=mock,content_type='application/javascript'))
  t.goto(url+'?instructor=1&group=1&session=qa&mock='+role+'#memberpanel',wait_until='domcontentloaded')
  t.locator('.schoolNav').wait_for()
  t.wait_for_timeout(500)
  print(role,t.locator('#authstatus').inner_text(),t.evaluate('document.documentElement.scrollWidth'),errors[:4],flush=True)
  assert not t.locator('#account').is_visible()
  assert not t.locator('#memberpanel').is_visible()
  assert not t.locator('#authstatus').is_visible()
  t.get_by_text('Pause class',exact=True).click()
  t.get_by_text('Resume presentation',exact=True).click()
  for key in keys:
   t.evaluate('id=>academyNavigate(id)','lesson-'+key)
   t.wait_for_function('k=>location.hash==="#lesson-"+k && document.querySelector(".stage button")?.textContent==="Start group quiz"',arg=key)
   result=t.evaluate("""()=>{
    const click=name=>{
      const b=[...document.querySelectorAll('.stage button')].find(b=>b.textContent===name)
      if(!b)throw Error(name)
      b.click()
    }
    click('Start group quiz')
    let i=0
    while(i++<100){
      click('Reveal answer')
      if(document.documentElement.scrollWidth>innerWidth)throw Error('overflow')
      click('Class answered correctly')
      if(document.querySelector('.stage').textContent.includes('Class result'))break
    }
    return i<100&&document.querySelector('.stage').textContent.includes('100%')
   }""")
   assert result,key
   assert t.evaluate("k=>JSON.parse(localStorage.getItem('tcClass:qa')).module===k",key)
  print('Class quizzes',len(keys),w)
  assert not errors
