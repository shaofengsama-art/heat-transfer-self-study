// 从印刷源词表向成品中两个搜索框逐条提问，记录排位及真实所在节。
const {openLocal,run,send,stop,dir}=require('./本地排印.cjs')
const fs=require('fs'),p=require('path'),assert=require('node:assert/strict')
const terms=fs.readFileSync(p.join(__dirname,'主题词.txt'),'utf8').trim().split('\n').map(s=>s.split('|').slice(0,3))
const ask=(f,...args)=>run('('+f.toString()+')(...'+JSON.stringify(args)+')')
function read(items){
 const result=[],miss=[],other=[]
 for(let [name,region] of [['find','found'],['quickSearch','quickMatches']]){
  let input=document.getElementById(name),out=document.getElementById(region)
  const query=text=>{input.value=text;input.dispatchEvent(new Event('input'));return [...out.querySelectorAll('a')].map(a=>a.hash.slice(2))}
  for(const [code,zh,en] of items)for(const word of [zh,en]){
   const ids=query(word),rank=ids.indexOf(code)+1
   if(!rank||!document.getElementById('s'+code))miss.push([name,code,word,ids])
   else if(rank!==1)other.push([name,code,word,ids.slice(0,4)])
   result.push([name,code,word,rank,ids.length])
  }
  for(const x of ['西德泰特','齐德泰特','Sieder Tate','Sieder-Tate']){
   const ids=query(x)
   if(!ids.includes('6.1.7')||!ids.includes('6.1.5'))miss.push([name,x,ids])
  }
  query('')
 }
 return {result,miss,other}
}
async function verify(){
 await openLocal('开始学习.html',1280,900)
 await send('Network.enable');await send('Network.setBlockedURLs',{urls:['http://*','https://*']})
 const r=await ask(read,terms)
 assert.deepEqual(r.miss,[])
 assert.deepEqual(r.other,[])
 assert.equal(r.result.length,1152)
 console.log('两个目录共',r.result.length,'次检索，未列首项',JSON.stringify(r.other))
 if(!process.env.BOOK_TEST_ROOT)fs.writeFileSync(p.join(dir,'核验/主题词检索.json'),JSON.stringify(r,null,1))
}
verify().catch(e=>{console.error(e);process.exitCode=1}).finally(stop)
