from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for edition in ['paused','source']:
  page=b.new_page(viewport={'width':320,'height':700})
  page.add_script_tag(content=Path('..',edition,'lessonfilms.js').read_text())
  for code in ['05B','08A','16A']:
   page.evaluate('c=>{document.body.replaceChildren();cameraStudy(document.body,c)}',code)
   page.get_by_text('Yes',exact=True).click()
   assert 'Review the limitation' in page.get_by_role('status').inner_text()
   page.get_by_text('No',exact=True).click()
   assert 'Correct.' in page.get_by_role('status').inner_text()
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  print(edition,'3 camera exercises passed')
