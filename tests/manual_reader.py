from playwright.sync_api import sync_playwright
from pathlib import Path
from hashlib import sha256
import json,re,subprocess
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
def read(folder,key,name):
 data=Path(folder,name+'.bin').read_bytes()
 return AESGCM(bytes.fromhex(Path('..',key).read_text().strip())).decrypt(data[:12],data[12:],name.encode())
pdf='TC356-SOP-2026-12-23.pdf'
expected='78282daa122ec877afb9890e02b1bd31d4c1f6e9816633a1f2e0d7a70d462194'
for folder,key in [('locked','.material'),('classroom','.station'),('junior','.junior')]:
 data=read(folder,key,pdf)
 assert sha256(data).hexdigest()==expected
 pages=subprocess.check_output(['pdftotext','-layout','-','-'],input=data).decode().split('\f')
 rows=json.loads(read(folder,key,'junior.js' if folder=='junior' else 'sops.js').decode().splitlines()[0].split(' = ')[1].rstrip(';'))
 assert len(rows)==29 and sorted(r['id'] for r in rows)==list(range(105,134))
 def words(v):return re.findall('[a-z0-9]+',v.lower())
 def flat(v):return v if isinstance(v,str) else ' '.join(map(flat,v))
 for i,row in enumerate(rows):
  n=row['id']
  assert row['source']=='SOP '+str(n)
  assert all(j<len(row['body']) for j in row['points'])
  assert not row['statusNote']
  page=' '.join(pages[row['page']-1:rows[i+1]['page']-1 if i<28 else 48])
  raw=re.sub('TRINITY COUNTY 356 VOLUNTEER FIRE DEPARTMENT|STANDARD OPERATING PROCEDURES +Page +[0-9]+','',page)
  web=flat([row['source'],row['title'],row['body']])
  if (sorted if n in (120,128) else list)(words(raw))!=(sorted if n in (120,128) else list)(words(web)):
   import collections
   raise AssertionError(n,collections.Counter(words(raw))-collections.Counter(words(web)),collections.Counter(words(web))-collections.Counter(words(raw)))
 print(folder,'29 text comparisons and PDF digest passed')
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for w in [360,768,1280]:
  t=browser.new_page(viewport=dict(width=w,height=820))
  js="""export function createClient(){return {auth:{getUser:async()=>({data:{user:{id:'test'}}}),onAuthStateChange(){}},storage:{from:()=>({getPublicUrl:()=>({data:{publicUrl:'icon-192.png'}})})},from:()=>({select(){return this},eq(){return this},maybeSingle(){return {data:{active:true,id:'test'}}}}),rpc:async()=>({data:'KEY'})}}""".replace('KEY',Path('../.material').read_text().strip())
  t.route('https://cdn.jsdelivr.net/**',lambda r:r.fulfill(body=js,content_type='application/javascript'))
  t.set_default_timeout(6000)
  t.goto('http://localhost:8766/manual.html')
  t.wait_for_selector('main a')
  assert t.locator('main a').count()==34
  with t.expect_download() as d:t.get_by_text('Download complete manual (PDF)').click()
  assert sha256(d.value.path().read_bytes()).hexdigest()==expected
  for n in range(105,134):
   t.evaluate('n=>location.hash=String(n)',n)
   t.locator('article h2').filter(has_text='SOP '+str(n)).wait_for()
   assert t.evaluate('document.documentElement.scrollWidth<=innerWidth'),(n,w)
  print(w,'29 procedures opened')

  for page in range(49,54):
   t.get_by_text('Next →',exact=True).first.click()
   t.locator('article img').wait_for()
   t.wait_for_function('document.querySelector("article img")?.naturalWidth>0')
   assert 'Manual page '+str(page) in t.locator('article').inner_text()
   t.get_by_text('Enlarge page').click()
   assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
   t.get_by_text('Fit page').click()
  t.get_by_text('← Previous',exact=True).last.click()
  t.locator('article h2').filter(has_text='Class A Dress').wait_for()
  t.get_by_text('Back to list').first.click()
  t.locator('main a').first.wait_for()
  t.fill('#query','uniforms')
  assert t.locator('main a').filter(has_text='Appendix U').count()==4
  print(w,'uniforms, receipt and navigation passed')
