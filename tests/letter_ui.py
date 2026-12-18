"""Run with authorized unlocked materials and synthetic data only."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import json
lessons=json.JSONDecoder().raw_decode(Path('../paused/learning.js').read_text().split('=',1)[1])[0]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for w in (360,768,1280):
  t=b.new_page(viewport={'width':w,'height':800})
  t.set_content('<main></main>')
  t.add_script_tag(content=Path('../paused/letters.js').read_text())
  count=t.evaluate("""async lessons=>{
   const main=document.querySelector('main'),seen=new Set()
   let calls=0
   const db={rpc:async(_,p)=>{calls++;return {data:p.target===p.answer?'correct':'retry'}}}
   for(const l of lessons){
    main.replaceChildren()
    letterStudy(()=>main,l,db,'synthetic')
    const s=main.querySelector('select')
    if(!s)continue
    for(let i=0;i<s.options.length;i++){
     s.selectedIndex=i;s.onchange();seen.add(s.value)
     const clue=main.querySelector('div div p:last-of-type').textContent
     main.querySelector('button').click()
     const buttons=[...main.querySelectorAll('button')].filter(b=>b.textContent===clue)
     if(buttons.length!==1||main.scrollWidth>main.clientWidth)throw Error(s.value)
     buttons[0].click();await Promise.resolve()
     if(!main.innerText.includes('practice saved'))throw Error(s.value)
    }
   }
   if(calls<512)throw Error('missing attempts')
   main.replaceChildren()
   const q={like:()=>q,select:()=>q,eq:()=>q,order:()=>q,range:()=>({data:[]})}
   db.from=()=>q
   for(const can of [false,true]){
    main.replaceChildren()
    letterRegister(main,db,{},'student',can,()=>'-')
    main.firstChild.open=true;main.firstChild.ontoggle();await Promise.resolve()
    if(!!main.querySelector('textarea')!==can)throw Error('review permissions')
   }
   return seen.size
  }""",lessons)
  assert count==512,count
  print(w,count)
