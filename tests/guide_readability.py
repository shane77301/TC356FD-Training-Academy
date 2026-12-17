"""Offline fixtures from operator-unlocked files. No member session or database."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,re
root=Path('../paused')
lessons=json.JSONDecoder().raw_decode((root/'learning.js').read_text().split('=',1)[1])[0]
assert len(lessons)==42
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for source in [root,Path('../source')]:
  t=b.new_page()
  css=''.join(re.findall('<style[^>]*>.*?</style>',(source/'index.html').read_text(),re.S))
  t.set_content('<!doctype html><meta name="viewport" content="width=device-width">'+css+'<main class="classroom"><div id="fixture"></div></main>')
  t.add_script_tag(content=(source/'readable.js').read_text())
  t.evaluate("""([lessons,cls])=>{
    const f=document.querySelector('#fixture');f.className=cls
    for(const l of lessons){readableGuide(f,l);f.lastChild.querySelector('button').click()}
  }""",[lessons,'tcLog learn' if source==root else 'stage'])
  for width,size in [(320,16),(375,20),(390,24),(768,20),(1280,16)]:
   t.set_viewport_size({'width':width,'height':850})
   errors=t.evaluate("""size=>{
    document.documentElement.style.fontSize=size+'px'
    const fails=[]
    for(const [i,g] of [...document.querySelectorAll('.readGuide')].entries()){
     const check=(cond,msg)=>{if(!cond)fails.push([i,msg])}
     check(g.querySelectorAll('li:not(.diagramKey li)').length===7,'practice steps')
     check(g.getBoundingClientRect().right<=innerWidth,'guide width')
     let prev=0
     for(const el of g.querySelectorAll('p,li,h4,strong,span,button')){
      const r=el.getBoundingClientRect()
      check(r.width>0 && r.right<=innerWidth+1 && r.left>=0,'outside viewport')
      check(el.scrollWidth<=el.clientWidth+1 && el.scrollHeight<=el.clientHeight+1,'clipping')
      check(parseFloat(getComputedStyle(el).fontSize)>=16,'small type')
      const range=document.createRange();range.selectNodeContents(el)
      const lines=[...range.getClientRects()]
      for(let j=1;j<lines.length;j++)check(lines[j].top>=lines[j-1].bottom-1,'line collision')
     }
     const marks=[...g.querySelectorAll('svg text')]
     check(marks.length===g.querySelectorAll('.diagramKey li').length,'legend')
     for(const m of marks){
       const a=m.getBoundingClientRect(),s=m.closest('svg').getBoundingClientRect()
       check(a.left>=s.left&&a.right<=s.right&&a.top>=s.top&&a.bottom<=s.bottom,'marker')
     }
    }
    return fails
   }""",size)
   print(source,width,size,len(errors),errors[:4],flush=True)
   assert not errors
  t.close()
