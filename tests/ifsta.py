"""Verify optional review cards in both protected builds without contacting YouTube."""
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for folder,key in [('locked','.material'),('classroom','.station')]:
  cipher=AESGCM(bytes.fromhex(Path('..',key).read_text().strip()))
  t=b.new_page()
  t.set_content('<main style="overflow-wrap:anywhere"></main>')
  t.evaluate('window.memberClient={rpc:async()=>({data:[]})}')
  for name in ['samples.js','lessonfilms.js']:
   data=Path(folder,name+'.bin').read_bytes()
   t.add_script_tag(content=cipher.decrypt(data[:12],data[12:],name.encode()).decode())
  result=t.evaluate("""async()=>{
   const root=document.querySelector('main'),terms=[]
   for(let i=1;i<=21;i++)for(const suffix of ['A','B']){
    const area=document.createElement('div')
    root.append(area)
    await lessonFilms(area,{code:String(i).padStart(2,'0')+suffix})
    const card=area.querySelector('.ifstaReview')
    if([10,11,17].includes(i)){if(card)throw Error('unexpected');continue}
    card.open=true
    const [yt,app]=card.querySelectorAll('a')
    if(yt.pathname!='/user/ifstafpp/search'||yt.hostname!=='www.youtube.com'||app.hostname!=='www.ifsta.org'||!card.textContent.includes('?'))throw Error('bad reference')
    terms.push(new URL(yt.href).searchParams.get('query'))
   }
   return terms
  }""")
  assert len(set(result))==36 and all(result)
  for w in [320,390,768,1280]:
   t.set_viewport_size({'width':w,'height':820})
   assert t.evaluate('document.documentElement.scrollWidth<=innerWidth && !document.querySelector("iframe")')
  print(folder,len(result),'topic searches passed')
