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
  t.goto(url+'?video=entry#memberpanel',wait_until='domcontentloaded')
  card=t.locator('.memberProgress')
  card.get_by_text('0%',exact=True).wait_for()
  t.wait_for_function("document.querySelector('.videoLibrary video')?.readyState>=2")
  assert t.get_by_label('Video topic').locator('option').count()==41
  v=t.locator('.videoLibrary video')
  v.evaluate('v=>{v.muted=true;return v.play()}')
  t.wait_for_function("document.querySelector('.videoLibrary video').currentTime>0")
  t.get_by_label('Video topic').select_option('hose')
  t.wait_for_function("document.querySelector('.videoLibrary video')?.readyState>=2")
  t.get_by_text('Close ×',exact=True).click()
  t.get_by_text('Watch videos',exact=True).click()
  t.get_by_text('Close ×',exact=True).click()
  t.get_by_text('Upload certificate',exact=True).first.click()
  assert t.locator('.personalVault').evaluate('e=>e.open')
  assert not t.locator('.learn').evaluate('e=>e.open')
  card.get_by_text('View sections and results',exact=True).click()
  assert card.locator('button').count()==21
  assert card.locator('.sectionResults').evaluate('e=>e.scrollHeight>e.clientHeight')
  assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
  card.get_by_label('Filter by section status').select_option('Completed')
  card.get_by_text('No sections in this category.').wait_for()
  card.get_by_label('Filter by section status').select_option('Not started')
  card.locator('button').last.click()
  assert t.get_by_label('Training section',exact=True).input_value()=='21'
  assert not errors,errors
  print(role,w,'dashboard passed')
