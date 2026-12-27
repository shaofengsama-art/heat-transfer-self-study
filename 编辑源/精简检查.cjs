// 对照页从最终目录与实物页取值。每次切换均检查首屏和纸页能否加载。
const assert=require('node:assert/strict'),fs=require('fs'),p=require('path')
const {openLocal,run,send,dir,stop}=require('./本地排印.cjs')
async function main(){
 await openLocal('核验/精简/逐节查看.html',1080,990)
 await send('Network.enable')
 await send('Network.setBlockedURLs',{urls:['http://*','https://*']})
 const result=await run(`(async()=>{
 const rowsOut=[]
 for(let i=0;i<rows.length;i++){
  render(i)
  let boxes=[e('phone'),e('paper'),...(e('left').hidden?[]:[e('old')])]
  await Promise.all(boxes.map(k=>k.decode()))
  let d=rows[i],a=e('links').querySelectorAll('a')
  if(a[0].hash!=='#s'+d.key||a[1].hash!=='#page='+d.page||Number(sel.value)!==i)throw Error('跳转有误 '+i)
  rowsOut.push({section:d.key,page:d.page,imgs:boxes.map(k=>[k.naturalWidth,k.naturalHeight])})
 }
 render(0);e('s').value=0;e('s').dispatchEvent(new Event('change'));return rowsOut
})()`)
 assert.equal(result.length,74)
 for(const r of result){
  assert.deepEqual(r.imgs[0],[390,844])
  assert(r.imgs[1][0]>=880&&r.imgs[1][1]>=1240)
  if(r.imgs.length>2)assert.deepEqual(r.imgs[2],[390,844])
 }
 const summary=[]
 for(let width of [320,390,1080]){
   await send('Emulation.setDeviceMetricsOverride',{width,height:844,mobile:width<500,deviceScaleFactor:1})
   const data=await run(`(async()=>{
   document.querySelector('details').open=true
   const wait=()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))
   let max=0,fail=[],min=100
   for(const i of [0,6,17,27,33,41,51,61,73]){
    render(i);await wait()
    max=Math.max(max,document.documentElement.scrollWidth)
    for(let k of document.querySelectorAll('main *')){
     if(!k.offsetWidth||!Array.from(k.childNodes).some(x=>x.nodeType===3&&x.data.trim().length))continue
     min=Math.min(min,parseFloat(getComputedStyle(k).fontSize))
     if(k.clientWidth && k.scrollWidth>k.clientWidth+1&&!k.matches('select,.pic'))fail.push(k.outerHTML.slice(0,80))
    }
   }
   return {w:innerWidth,max,fail,min}
   })()`)
   assert(data.w===data.max&&data.fail.length===0&&data.min>=18,JSON.stringify(data).slice(0,350))
   summary.push(data)
 }
 console.log('核对',result.length,'处本版首屏、实物页与链接，前版首屏',result.filter(r=>r.imgs.length>2).length,'张。')
 fs.writeFileSync(p.join(dir,'核验/精简/样页检查.json'),JSON.stringify({result,summary},null,1))
}
main().catch(e=>{console.error(e);process.exitCode=1}).finally(stop)
