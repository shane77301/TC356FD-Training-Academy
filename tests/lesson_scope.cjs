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
