// 实际点击 全部原理图和 19 组装置，检查弹窗内的字号、字框、轴名边距及关闭按钮。
const fs=require('fs'), path=require('path')
const {openLocal,send,run,stop,dir}=require('./本地排印.cjs')
function collect(){
 let results=[],out=[],tiny=[],over=[],empty=[]
 let btns=[...document.querySelectorAll('article .figfull,article .enlarge')]
 let minSize=Infinity,minWords=Infinity
 for(const b of btns){
   const type=b.matches('.figfull')?'原理图':'装置'
   const host=b.closest('[data-fig],[data-lab]')
   let key=host?.dataset.fig||host?.dataset.lab
   b.closest('details')?.setAttribute('open','')
   b.click()
   let d=document.querySelector('dialog.labzoom[open]')
   if(!d){empty.push(key);continue}
   const r=d.getBoundingClientRect()
   const svg=d.querySelector('svg')
   const a=svg.getBoundingClientRect()
   const labels=Array.from(svg.querySelectorAll('text')).filter(t=>t.getBoundingClientRect().width>0)
   if(type==='原理图')for(let [ix,t] of labels.entries()){
     const rect=t.getBoundingClientRect()
     for(let u of labels.slice(ix+1)){
      const inner=u.getBoundingClientRect(),x=Math.min(rect.right,inner.right)-Math.max(rect.left,inner.left),y=Math.min(rect.bottom,inner.bottom)-Math.max(rect.top,inner.top)
      const scale=t.getScreenCTM().a
      if(x/scale>1&&y/scale>2.5)over.push([key,t.textContent,u.textContent,+x.toFixed(1),+y.toFixed(1)])
     }
   }
   let m=Infinity,n=Infinity
   for(const t of svg.querySelectorAll('text')){
     if(!t.textContent.trim())continue
     const box=t.getBoundingClientRect()
     if(!box.width)continue
     const ctm=t.getScreenCTM(),sz=parseFloat(getComputedStyle(t).fontSize)*Math.hypot(ctm.a,ctm.b)
     m=Math.min(m,sz);minSize=Math.min(minSize,sz)
     if(sz<17.976)tiny.push([key,t.textContent,sz])
     if(box.left<a.left-1||box.right>a.right+1||box.top<a.top-1||box.bottom>a.bottom+1)out.push([key,t.textContent])
   }
   for(const el of d.querySelectorAll('button,strong,.zoomnote')){
    n=Math.min(n,parseFloat(getComputedStyle(el).fontSize));minWords=Math.min(minWords,n)
    if(el.scrollWidth>el.clientWidth+1||el.getBoundingClientRect().width<1||n<17.976)over.push([key,el.tagName,n,el.scrollWidth-el.clientWidth])
   }
   if(r.left<0||r.right>innerWidth+1||d.scrollWidth>d.clientWidth+1)over.push([key,'dialog',r.left,r.width,r.right,d.scrollWidth,d.clientWidth])
   results.push({type,key,m,n})
   d.close();d.remove()
 }
 return {results,minSize,minWords,width:innerWidth,out,tiny,over,empty}
}
async function main(){
 const expected=require('node:fs').readFileSync(require('node:path').join(__dirname,'图题.txt'),'utf8').trim().split('\n').length
 if(expected<159)throw Error('原有图版缺失')
 await openLocal('开始学习.html',390,844,1,true);await require('./本地排印.cjs').allPages()
 let reports=[]
 for(const w of [320,390,1280]){
  await send('Emulation.setDeviceMetricsOverride',{width:w,height:844,mobile:w<500,deviceScaleFactor:1})
  await run('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))')
  let d=await run('('+collect.toString()+')()');reports.push(d)
  if(d.results.length!==(expected+19)||new Set(d.results.map(t=>[t.type,t.key].join('/'))).size!==(expected+19)||d.out.length||d.tiny.length||d.over.length||d.empty.length)process.exitCode=1
  console.log(w,'图数',d.results.length,d.minSize,d.minWords,'问题项',d.out.length,d.tiny.length,d.over.length,d.empty.length,JSON.stringify([d.out.slice(0,4),d.tiny.slice(0,3),d.over.slice(0,3),d.empty.slice(0,3)]))
 }
 if(!process.env.BOOK_TEST_ROOT)fs.writeFileSync(path.join(dir,'核验/放大检查.json'),JSON.stringify(reports,null,1))
}
main().catch(e=>{console.error(e);process.exitCode=1}).finally(stop)
