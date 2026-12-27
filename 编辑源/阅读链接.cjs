// 在实际 file:// DOM 中解析链接，包含由 JavaScript 创建的两组互动练习。
const assert=require('node:assert/strict'),fs=require('fs'),path=require('path')
const {fileURLToPath,pathToFileURL}=require('node:url')
const {openLocal,dir,run,send,stop}=require('./本地排印.cjs')
const docNames=['开始学习.html','实验室/实验图解.html']
async function main(){
 const input=new Map(),links=[]
 const stats={}
 for(const file of docNames){
  await openLocal(file,390,844,1,true)
  await send('Network.enable')
  await send('Network.setBlockedURLs',{urls:['http://*','https://*']})
  const data=await run(`(()=>{
  const ids=[...document.querySelectorAll('[id]')].map(k=>k.id)
  const targets=[...document.querySelectorAll('a[href]')].map(k=>k.getAttribute('href'))
  const invalid=[...document.querySelectorAll('.q[id^="q"]')].filter(el=>{
   const name=el.id.slice(1)
   const details=[...el.querySelectorAll('details')]
   return details.length!==2||details.some(d=>d.open)||details[1].id!=='a'+name||!details[1].querySelector('a[href="#'+el.id+'"]')||!details[1].querySelector('a[href^="#s"]')
  }).map(k=>k.id)
  return {ids,targets,invalid}
 })()`)
  assert.deepEqual(data.invalid,[])
  const used=new Set()
  for(let id of data.ids){assert(id&&!used.has(id),file+' duplicate '+id);used.add(id)}
  input.set(file,used)
  stats[file]={anchors:used.size,local:0,references:0}
  for(const link of data.targets)links.push([file,link])
  if(file===docNames[0]){
    const tests=['模型换算','实验关联式拟合','外推','温度测量误差','斐克定律','菲克定律','热超构材料','火积耗散','机器学习','拓扑优化','膜状凝结','热流密度','集中参数法','傅里叶导热定律']
    const found=await run(`(()=>{
     const box=document.getElementById('find')
     return Object.fromEntries(${JSON.stringify(tests)}.map(word=>{
      box.value=word;box.dispatchEvent(new Event('input'))
      return [word,[...document.querySelectorAll('#found a')].map(k=>k.hash.slice(1))]
     }))
    })()`)
    for(const [word,m] of Object.entries(found))assert(m.length>0&&m.every(id=>used.has(id)),word+': '+m)
    stats[file].search=found
  }
 }
 stats['阅读说明.md']={local:0,references:0}
 for(const found of fs.readFileSync(path.join(dir,'阅读说明.md'),'utf8').matchAll(/\]\(([^)]+)\)/g))links.push(['阅读说明.md',found[1]])
 for(const [from,href] of links){
  const url=new URL(href,pathToFileURL(path.join(dir,from)))
  if(/^https?:/.test(url.protocol)){stats[from].references++;continue}
  assert.equal(url.protocol,'file:')
  const relative=path.relative(dir,fileURLToPath(url))
  assert(!relative.startsWith('..')&&fs.statSync(path.join(dir,relative)).isFile(),from+' → '+href)
  if(url.hash){
    const id=decodeURIComponent(url.hash.slice(1))
    assert(input.get(relative)?.has(id)||(/\.pdf$/i.test(relative)&&/^page=\d+$/.test(id)),from+' → '+href)
  }
  stats[from].local++
 }
 console.log('本地链接和锚点',Object.values(stats).map(x=>x.local).join(' + '),'，术语检索',Object.keys(stats[docNames[0]].search).length,'项。')
 if(!process.env.BOOK_TEST_ROOT)fs.writeFileSync(path.join(dir,'核验/本地链接与检索.json'),JSON.stringify(stats,null,2))
}
main().catch(e=>{console.error(e);process.exitCode=1}).finally(stop)
