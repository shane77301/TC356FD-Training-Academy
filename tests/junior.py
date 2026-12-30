from playwright.sync_api import sync_playwright
from pathlib import Path
import sys
url=sys.argv[1]
mock="""export function createClient(){
const user={id:'mock',email:'fake@example.invalid'}
const profile={program:'junior',junior_approved:APPROVED,junior_reviews:{}}
return {auth:{getUser:async()=>({data:{user}}),onAuthStateChange(){},signOut(){return {}}},storage:{from:()=>({getPublicUrl:()=>({data:{publicUrl:'icon-192.png'}})})},
from:k=>({select(){return this},eq(){return this},maybeSingle(){return {data:k==='members'?null:profile}}}),
rpc:async(n,args)=>n==='junior_material_key'?{data:'KEY'}:n==='junior_review'?{data:args.choice===[2,1,3,2,3,1,2,3,1,2][args.topic-1]}:{error:true}}
}"""
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for width,path in [(360,''),(768,'manual.html'),(1280,'?instructor=1'),(360,'?admin=1')]:
  t=b.new_page(viewport={'width':width,'height':800},ignore_https_errors=True)
  errors=[]
  t.on('pageerror',lambda e:errors.append(str(e)[:90]))
  t.set_default_timeout(6000)
  pending='admin' in path
  js=mock.replace('APPROVED',str(not pending).lower()).replace('KEY',Path('../.junior').read_text().strip())
  t.route('https://cdn.jsdelivr.net/**',lambda r:r.fulfill(body=js,content_type='application/javascript'))
  t.goto(url+path,wait_until='domcontentloaded')
  if pending:
   t.get_by_text('Account awaiting department approval.').wait_for()
   assert not t.locator('#lessons').count()
  else:
   t.locator('#list summary').first.wait_for()
   assert t.locator('#procedures summary').count()==34
   from hashlib import sha256
   with t.expect_download() as download:t.get_by_text("Download complete manual (PDF)").click()
   assert sha256(download.value.path().read_bytes()).hexdigest()=="78282daa122ec877afb9890e02b1bd31d4c1f6e9816633a1f2e0d7a70d462194"
   assert t.locator('#outside a').count()==12
   for i,correct in enumerate([2,1,3,2,3,1,2,3,1,2]):
    card=t.locator('#list details').nth(i)
    if i==0:card.locator('summary').click()
    if not i:
     card.locator('input').first.check()
     card.get_by_text('Check answer',exact=True).click()
     card.get_by_text('Review the lesson above and try again.').wait_for()
    card.locator('input').nth(correct-1).check()
    card.get_by_text('Check answer',exact=True).click()
    card.get_by_text('Correct. Knowledge check saved.').wait_for()
    if i<9:card.get_by_text('Continue to lesson',exact=False).click()
   t.get_by_text('10 of 10 knowledge checks passed').wait_for()
   t.fill('#filter','SOP 133')
   t.locator('#procedures summary:visible').click()
   t.locator('#procedures button:visible').filter(has_text='Next →').click()
   t.locator('#procedures img:visible').first.wait_for()
   assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
   t.locator('#procedures button:visible').filter(has_text='Back to list').click()
   assert t.locator('#procedures details[open]').count()==0
  assert not errors,errors
  print(width,path,'passed')
  t.close()
