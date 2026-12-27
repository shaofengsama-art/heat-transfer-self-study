// 核对 9–12 章的实际文字尺寸。先缩小 DOM，再逐图截取。原文与数据不变。
const {openLocal,run,send,shot,stop,dir}=require('./本地排印.cjs')
const fs=require('fs'),path=require('path')
async function inspect(){
 const root='核验/专题图'
 fs.mkdirSync(path.join(dir,root),{recursive:true})
 await openLocal('开始学习.html',940,1060);await require('./本地排印.cjs').allPages()
 const figs=await run(String.raw`(()=>{
  const all=[...document.querySelectorAll('article')].filter(v=>parseInt(v.id.slice(1))>=9)
  const list=all.flatMap(v=>[...v.querySelectorAll('figure')])
  for(let a of all){for(let item of [...a.children])if(item.tagName!=='FIGURE')item.remove()}
  document.querySelector('main').replaceChildren(...all)
  for(let nav of document.querySelectorAll('nav'))nav.remove()
  return list.map(q=>q.dataset.fig)
 })()`)
 let stats=[]
 for(let width of [940,390,320]){
  await send('Emulation.setDeviceMetricsOverride',{width,height:920,deviceScaleFactor:1,mobile:width<640})
  await run('document.fonts.ready.then(()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(()=>ok(true)))))')
  for(let f of figs){
   const sel='figure[data-fig="'+f+'"]'
   if(width!==390)await shot(sel,root+'/'+f+'-'+width+'.png',1)
   const state=await run('('+checkState.toString()+')('+JSON.stringify(f)+')')
   stats.push({width,f,...state})
   if(state.bad.length)console.log(width,f,state.bad)
  }
 }
 console.log('图种',figs.length,'图幅',stats.length,'最小像素',Math.min(...stats.map(s=>s.min)))
 fs.writeFileSync(path.join(dir,root,'图幅检查.json'),JSON.stringify(stats,null,2))
 if(stats.some(s=>s.bad.length))throw Error('需检查文字和边界')
}
function checkState(key){
 let bad=[],min=300
 const fig=document.querySelector('figure[data-fig="'+key+'"]')
 const b=[...fig.querySelectorAll('.controls button')]
 for(let j of (b.length?b:[null])){
  if(j)j.click()
  const s=fig.querySelector('svg'),r=s.getBoundingClientRect(),t=[...s.querySelectorAll('text')]
  if(s.parentElement.scrollWidth>s.parentElement.clientWidth+1)bad.push(['原理图横移',s.parentElement.scrollWidth,s.parentElement.clientWidth])
  if(!s.getAttribute('aria-label')||!t.length)bad.push('无图题')
  for(let [i,v] of t.entries()){
   let a=v.getBoundingClientRect(),u=v.getScreenCTM(),scale=Math.hypot(u.a,u.b)
   min=Math.min(min,parseFloat(getComputedStyle(v).fontSize)*scale)
   if(a.left<r.left-1||a.right>r.right+1||a.top<r.top-1||a.bottom>r.bottom+1)bad.push([v.textContent,'边界'])
   for(let t2 of t.slice(i+1)){
    let d=t2.getBoundingClientRect()
    if(a.left<d.right-1&&a.top<d.bottom-3&&a.right>d.left+1&&a.bottom>d.top+3)bad.push([v.textContent,t2.textContent,'交叠'])
   }
  }
 }
 if(min<17.97)bad.push(['字号',min])
 return {bad,min,states:Math.max(1,b.length-1)}
}
inspect().catch(err=>{console.error(err);process.exitCode=1}).finally(stop)
