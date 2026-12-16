// Run against decrypted teaching files in a private build directory.
const assert=require('node:assert/strict'),path=require('node:path')
global.window=global
const [staff,member,refs]=process.argv.slice(2).map(p=>path.resolve(p))
require(staff+'/station.js')
const master=stationData
require(member+'/station.js')
require(member+'/learning.js')
const lines=require('node:fs').readFileSync
let tagged=0
for(let n=0;n<4;n++){
 for(const line of lines(refs+'/questions'+n+'.txt','utf8').trim().split(/\r?\n/)){
  const [,module,tag]=line.split('|')
  if(!/^\d\d-/.test(tag))continue
  const group=recruitLessons.filter(l=>l.code.startsWith(tag.slice(0,2)))
  assert.equal(group.length,2)
  assert(group.some(l=>l.modules.includes(module)))
  assert(group.some(l=>l.concepts.some(c=>c.tag===tag)||tag===l.code.slice(0,2)+'-TC356-'+l.code))
  tagged++
 }
}
assert.equal(tagged,184)
let total=0
for(const s of master.sheets){
 const m=stationData.sheets.find(x=>x.Key===s.Key)
 assert.deepEqual(m.rubric,s.rubric)
 const pages=lines(refs+'/'+s.Source+'.txt','utf8').split('\f')
 const labels=pages.slice(s.PDF,s.Through).join('\n').match(/^\s*[a-z]\.\s+.+/gm)
 assert.equal(labels.length,s.rubric.length,s.Key)
 total+=labels.length
}
assert.equal(total,1233)
console.log(tagged,'section items matched to concepts or cases,',total,'rubric rows matched')
assert.equal(Object.keys(targetGuide).length,318)
assert.equal(targetGuide['18-I.14'].topics.length,3)
for(const [id,term] of Object.entries({'03-I.11':'NFPA 1932','08-I.04':'cervical','21-I.04':'skylights','04-I.02':'Clapper','09-II.10':'enter a property'})){
 assert(targetGuide[id].topics.some(t=>t.includes(term)),id)
}
// Exercise the actual review resolver without loading any private test questions.
const ui=lines(member+'/studyroom.js','utf8')
const resolver=ui.slice(ui.indexOf(' const displayPrompt='),ui.indexOf(' function download()'))
const {trace,displayPrompt}=require('node:vm').runInNewContext(resolver+';({trace,displayPrompt})',{recruitLessons})
for(let n=0;n<4;n++){
 for(const line of lines(refs+'/questions'+n+'.txt','utf8').trim().split(/\r?\n/)){
  const [,module,tag]=line.split('|')
  if(!/^\d\d-/.test(tag))continue
  const item={module,prompt:'['+tag+'] Practice'}
  const {related,topics}=trace(item,tag.slice(0,2))
  assert.equal(displayPrompt(item),'Practice')
  assert(related.length>0)
  assert(related.every(l=>l.code.startsWith(tag.slice(0,2))))
  if(tag.includes('-TC356-'))assert.deepEqual([...related.map(l=>l.code)],[tag.slice(-3)])
  else assert.equal(topics.size,new Set(recruitLessons.flatMap(l=>l.concepts.filter(c=>c.tag===tag).map(c=>c.title))).size)
 }
}
// Digital teaching assignments may differ from printed binder index entries.
for(const code of ['15A','15B','16A','16B']){
 const lesson=recruitLessons.find(l=>l.code===code)
 assert.deepEqual(lesson.skills,master.lessons.find(l=>l.code===code).skills)
 const other=recruitLessons.find(l=>l.code===code.slice(0,2)+(code.endsWith('A')?'B':'A'))
 assert(lesson.skills.every(k=>!other.skills.includes(k)))
}
assert.deepEqual(master.sheets.filter(s=>s.Review.startsWith('Resolve')).map(s=>s.Key).sort(),['3-117','4-12','4-14','4-16'])
for(const id of ['15-I.03','15-I.04','15-I.05','15-I.06']){
 const row=reviewFiles['Blended completion matrix'].split('\n').find(r=>r.split(',')[1]===id)
 assert(row?.includes('Requires supervised practical training')&&row.includes('Requires live-fire training'),id)
}
assert.equal(lines(staff+'/records.js','utf8'),lines(member+'/records.js','utf8'))
