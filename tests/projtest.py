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
  t.goto(url+'?instructor=1&mock='+role+'#memberpanel',wait_until='domcontentloaded')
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
  total=0;overflow=[]
  for key in keys:
   t.evaluate('id=>academyNavigate(id)','lesson-'+key)
   t.wait_for_timeout(55)
   count=t.locator('.stepRail button').count()
   assert count>3,key
   total+=count
   overflow.extend(t.evaluate("""key=>{
    let result=[]
    for(let i=0;i<document.querySelectorAll('.stepRail button').length;i++){
     document.querySelectorAll('.stepRail button')[i].click()
     const stage=document.querySelector('.stage')
     for(const el of stage.querySelectorAll('button,summary,p,h2,h3,li,legend,label,td,th,strong,span,svg text')){
      const r=el.getBoundingClientRect()
      if(!r.width||!r.height)continue
      if(el.ownerSVGElement){
       const bounds=el.ownerSVGElement.getBoundingClientRect()
       if(r.left<bounds.left-1||r.right>bounds.right+1||r.top<bounds.top-1||r.bottom>bounds.bottom+1||r.left< -1||r.right>innerWidth+1)result.push([key,i,'SVG bounds',el.textContent])
       continue
      }
      if(r.left < -1 || r.right>innerWidth+1 || (el.clientWidth&&el.scrollWidth>el.clientWidth+2) || (el.clientHeight&&el.scrollHeight>el.clientHeight+2)){
        result.push([key,i,el.tagName,el.textContent.slice(0,22)]);break
      }
     }
     if(!document.querySelector('.stage h2')||document.documentElement.scrollWidth>innerWidth)result.push([key,i])
    }return result}""",key))
  print(role,len(keys),total,overflow[:16],len(errors),errors[:5],flush=True)
  assert not errors and not overflow
