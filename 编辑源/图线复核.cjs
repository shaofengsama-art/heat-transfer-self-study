// 对普通原理图的可见描边做近似筛查。只做很可能穿字的候选定位，不是逐字形碰撞检测。
const fs=require('node:fs'),p=require('node:path')
const {send,openLocal,dir,run,stop}=require('./本地排印.cjs')
function inspect(paper){
 const out=[]
 for(let box of document.querySelectorAll('article figure[data-fig]')){
  const steps=paper?[]:[...box.querySelectorAll('.controls button')]
  for(let key of steps.length?steps:[null]){
   if(key)key.click()
   if(!paper)window.fitGraph?.(box)
   const fig=box.querySelector('svg')
   const row={section:box.closest('article').id,fig:box.dataset.fig,view:paper?'print':innerWidth,state:key?.textContent||'默认',labels:0,candidates:[]}
   const words=[]
   for(let el of fig.querySelectorAll('text')){
    const b=el.getBoundingClientRect(),M=el.getScreenCTM()
    const size=parseFloat(getComputedStyle(el).fontSize)*Math.hypot(M.a,M.b)
    if(!b.width||b.height<8)continue
    words.push({label:el.textContent,l:b.left+.10*size,r:b.right-.10*size,t:b.top+.21*size,b:b.bottom-.24*size,size})
   }
   row.labels=words.length
   const paths=[...fig.querySelectorAll('path,line,polyline,rect,circle,polygon')].filter(el=>!el.closest('defs')).map(el=>{
     const style=getComputedStyle(el),M=el.getScreenCTM(),bounds=el.getBoundingClientRect()
     return {el,M,bounds,stroke:style.stroke!=='none'&&parseFloat(style.strokeOpacity)>.45&&style.display!=='none',mask:style.fill!=='none'&&+style.fillOpacity>.95&&+style.opacity>.95&&['rect','circle','polygon'].includes(el.tagName),inverse:M.inverse()}
   })
   for(let [i,{el,M,stroke,bounds:r}] of paths.entries()){
    if(!stroke)continue
    const wordsHere=words.filter(a=>r.left<a.r&&r.right>a.l&&r.top<a.b&&r.bottom>a.t)
    if(!wordsHere.length)continue
    const L=el.getTotalLength(),step=1.5/Math.hypot(M.a,M.b)
    if(L<1||L>5000)continue
    const above=paths.slice(i+1).filter(q=>q.mask)
    const hits=new Map()
    for(let t=0;t<L;t+=step){
     const pt=el.getPointAtLength(t).matrixTransform(M)
     for(let w of wordsHere){
      if(pt.x<w.l||pt.x>w.r||pt.y<w.t||pt.y>w.b)continue
      if(above.some(q=>q.el.isPointInFill(pt.matrixTransform(q.inverse))))continue
      hits.set(w,(hits.get(w)||0)+1.5/w.size)
     }
    }
    for(const [w,v] of hits)if(v>.28)row.candidates.push({label:w.label,width:+v.toFixed(2),trace:el.getAttribute('d')?.slice(0,34)||el.tagName})
   }
   if(!row.labels)throw Error(row.fig+' 空图')
   out.push(row)
  }
 }
 return out
}
async function main(){
 const expected=require('node:fs').readFileSync(require('node:path').join(__dirname,'图题.txt'),'utf8').trim().split('\n').length
 if(expected<159)throw Error('原有图版缺失')
 const all=[]
 for(const paper of [false,true]){
  await openLocal(paper?'印刷底稿/主教材.html':'开始学习.html',940,870);await require('./本地排印.cjs').allPages()
  if(paper)await send('Emulation.setEmulatedMedia',{media:'print'})
  await run('document.querySelectorAll("details").forEach(d=>d.open=true)')
  for(const width of paper?[639]:[320,350,390,540,940]){
   await send('Emulation.setDeviceMetricsOverride',{width,height:870,mobile:width<=540,deviceScaleFactor:1})
   await run('document.fonts.ready.then(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true)))))')
   const rows=await run('('+inspect.toString()+')('+paper+')')
   if(new Set(rows.map(x=>x.fig)).size!==expected)throw Error('未覆盖全书')
   console.log(width,rows.length,'状态，重复计入各状态的标签',rows.reduce((v,r)=>v+r.labels,0),'项，候选',rows.reduce((v,r)=>v+r.candidates.length,0))
   all.push(...rows)
  }
 }
 fs.writeFileSync(p.join(dir,'核验','图线复核.json'),JSON.stringify(all,null,1))
 const flagged=all.filter(x=>x.candidates.length)
 if(flagged.length)console.warn('请复查',flagged.slice(0,10).map(v=>JSON.stringify(v)))
}
main().catch(e=>{console.error(e);process.exitCode=1}).finally(stop)
