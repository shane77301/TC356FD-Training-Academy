"""Use operator fixtures locally. No production or member access."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright


def data(path):
    return json.JSONDecoder().raw_decode(path.read_text().split('=', 1)[1])[0]


with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    for folder in [Path('../paused'), Path('../source')]:
        station = data(folder/'station.js')
        lessons = station.get('lessons') or data(folder/'learning.js')
        assert len(lessons) == 42
        assert {i for l in lessons for i in l['ids']} == {
            o['id'] for o in station['objectives'] if o['level'] in ('I', 'II')}
        assert {k for l in lessons for k in l['skills']} == {s['Key'] for s in station['sheets']}
        assert sum(len(s['rubric']) for s in station['sheets']) == 1233
        t = browser.new_page(viewport={'width':360,'height':800})
        t.set_content('<style>main{overflow-wrap:anywhere}</style><main></main>')
        t.add_script_tag(content=(folder/'walk.js').read_text())
        t.evaluate("""([data,lessons])=>{
          window.stationData=data
          const box=document.querySelector('main')
          for(const l of lessons){
            box.replaceChildren()
            drillReview(box,l)
            for(const d of box.querySelectorAll('details'))d.open=true
            const rows=data.sheets.filter(s=>l.skills.includes(s.Key))
            if(box.querySelectorAll('li').length!==rows.reduce((n,s)=>n+s.rubric.length,0)
              || rows.some(s=>s.live)!==box.innerText.includes('TEEX or Livingston Fire Academy')
              || box.scrollWidth>box.clientWidth+1
              || !box.innerText.includes(drillCases[l.code][1])
              || rows.some(s=>s.Review.startsWith('Resolve'))&&!box.innerText.includes('Review only'))
                throw Error(l.code)
          }
        }""",[station, lessons])
        print(folder, '42 lesson reviews passed')
        t.close()
