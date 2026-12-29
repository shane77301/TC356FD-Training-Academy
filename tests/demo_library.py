"""Mock data only. Never intercept credentials on a remotely served page."""
from playwright.sync_api import sync_playwright
from pathlib import Path
url='http://localhost:8766/'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for role,w in [('firefighter',360),('instructor',768),('admin',1280)]:
  t=b.new_page(viewport={'width':w,'height':850},ignore_https_errors=True)
  errors=[]
  t.on('pageerror',lambda e:errors.append(str(e)[:100]))
  t.set_default_timeout(30000)
  mock="""export function createClient(){
   const user={id:'mock',full_name:'Test',role:'ROLE',active:true,email:'mock@example.invalid'}
   const done=[],grades=[],drafts={}
   function from(k){
    let data=k==='members'?[user,{id:'failed',full_name:'Unavailable'}]:k==='tc356_study'?[...done]:k==='tc356_quizzes'?[...grades]:[]
    return {data,select(){return this},eq(key,v){if(key==='learner'&&v==='failed')this.error=Error('Synthetic connection failure');return this},neq(){return this},order(){return this},in(){return this},single(){return {data:grades.at(-1)}},maybeSingle(){return {data:user}}}
   }
   return {auth:{getUser:async()=>({data:{user}}),onAuthStateChange(){},signOut(){}},storage:{from:()=>({getPublicUrl:()=>({data:{publicUrl:'icon-192.png'}})})},from,rpc:async(n,a)=>{
    return {data:n==='academy_material_key'?'KEY':null}
   }}
  }""".replace('ROLE',role).replace('KEY',Path('../.material').read_text().strip())
  t.route('https://cdn.jsdelivr.net/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
  t.goto(url+'?demo=02A#memberpanel',wait_until='domcontentloaded')
  d=t.locator('.videoLibrary')
  d.get_by_text('Watch • Forcible Entry',exact=True).wait_for()
  picker=d.get_by_label('Demonstration lesson')
  assert picker.input_value()=='02A'
  codes=picker.locator('option').evaluate_all('os=>os.map(o=>o.value)')
  assert len(codes)==42
  for code in codes:
   picker.select_option(code)
   assert d.locator('button:visible').filter(has_text='Watch •').count()>0
   assert d.evaluate('d=>d.scrollWidth<=d.clientWidth+1'),code
  picker.select_option('02A')
  d.get_by_text('Watch • Forcible Entry',exact=True).click()
  v=d.locator('.demoPlayer video')
  assert 'player.vimeo.com' in v.get_attribute('src')
  assert v.evaluate('''async v=>{v.muted=true;return Promise.race([v.play().then(()=>"playing").catch(()=>v.error?.code),new Promise(r=>setTimeout(()=>r("timeout"),12000))])}''')=='playing'
  d.get_by_label('Video type').select_option('review')
  assert not v.count()
  print(role,w,'42 lessons, Forcible Entry playback passed')
  t.wait_for_function("document.querySelector('.videoLibrary video')?.readyState>=2")
  d.get_by_text('Close ×',exact=True).click()
  t.close()
