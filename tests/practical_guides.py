"""Offline guide checks using unlocked operator fixtures only."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for folder in [Path('../source'),Path('../paused')]:
  data=json.JSONDecoder().raw_decode((folder/'station.js').read_text().split('=',1)[1])[0]
  for width in (360,768,1280):
   t=b.new_page(viewport={'width':width,'height':840})
   t.set_content('<!doctype html><style>*{box-sizing:border-box}</style><main></main>')
   t.add_script_tag(content=(folder/'walk.js').read_text())
   result=t.evaluate("""data=>{
    window.stationData=data
    const root=practicalFinder(document.querySelector('main'))
    root.open=true
    const q=root.querySelector('input')
    q.value='hose';q.oninput()
    if(!root.querySelector('button'))throw Error('Search')
    q.value='';q.oninput()
    let active=0,held=0
    const buttons=[...root.querySelectorAll('button')]
    buttons.forEach((b,i)=>{
     b.click()
     const s=data.sheets[i],g=root.querySelector('.practicalGuide')
     if(!g.innerText.includes(s.Title)||!g.innerText.includes('SOP 114'))throw Error(s.Key)
     if(s.Review.startsWith('Resolve')){
      if(g.querySelector('button'))throw Error('Hold bypass')
      held++
     }else{
      for(let k=0;k<4;k++){
       if(!g.querySelector('h4').innerText.startsWith((k+1)+' of 4'))throw Error('Navigation')
       if(document.documentElement.scrollWidth>innerWidth)throw Error('Overflow '+s.Key)
       if(k===2&&g.querySelectorAll('li').length!==s.rubric.length)throw Error('Criteria')
       if(k<3)g.querySelector('.walkNext').click()
      }
      active++
     }
     g.previousElementSibling.click()
    })
    return [active,held]
   }""",{key:data[key] for key in ('sheets','classes')})
   print(folder,width,result)
   assert result==[105,4]
   t.close()
