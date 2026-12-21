from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 t=b.new_page()
 t.set_content('<main></main>')
 for f in ['learning','studyroom']:t.add_script_tag(content=Path('../paused/'+f+'.js').read_text())
 t.evaluate("""()=>{
 window.lessonBookmark=()=>null;window.supervisionNotice=()=>{}
 const db={from:k=>({select(){return this},eq(){return this},order(){return this},data:k==='tc356_group_progress'?['satisfactory','retest','pending'].map((assessment,i)=>({section:'0'+(i+1),assessment,completed:new Date().toISOString(),instructor:'Tester',method:'Group quiz'})):k==='tc356_study'?[{lesson:'01A'}]:[]})}
 studyRoom(document.querySelector('main'),{id:'member',full_name:'Test',role:'firefighter'},db)
 document.querySelector('details').open=true
 }""")
 t.wait_for_selector('.studySummary',timeout=3000)
 assert t.locator('.studySummary b').all_text_contents()==['6','1','0']
 assert 'Classroom quiz passed' in t.locator('.routeList').text_content()
 assert 'Classroom retest required' in t.locator('.routeList').text_content()
 assert 'Quiz ready' in t.locator('.routeList').text_content()
 assert 'undefined%' not in t.locator('main').text_content()
 print('Member progress passed')
