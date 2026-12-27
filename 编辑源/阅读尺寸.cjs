/* 两个离线入口按 CSS 实际宽度测字。SVG 取当前变换矩阵，纸本按 96 px/in 换算。
   不把数学上下标、空白、隐藏的另一个方向或已折起的区域当成普通文字。 */
const fs=require('fs'),p=require('path'),{openLocal,send,run,dir,stop}=require('./本地排印.cjs')
async function ready(){
 document.documentElement.classList.add('readingAll')
 document.body.offsetHeight
 document.querySelectorAll('.calcTitle[aria-expanded="false"]').forEach(b=>b.click())
 document.querySelectorAll('details').forEach(d=>d.open=true)
 await document.fonts.ready
 const frames=()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))
 await frames()
 if(window.layoutFormulas)window.layoutFormulas()
 if(window.fitGraph)for(const f of document.querySelectorAll('figure[data-fig]'))window.fitGraph(f)
 await frames()
 return true
}
function examine(paper){
 let unit=paper?.75:1, threshold=paper?12.2:17.976, tiny=[],clip=[],cross=[],sizes={},scripts=[],width=innerWidth
 const put=(kind,v,el)=>{
   if(!isFinite(v)||v<=0)return
   let item=sizes[kind]||(sizes[kind]={min:1000,count:0})
   let z=v*unit;item.count++;item.min=Math.min(item.min,z)
   if(z<threshold)tiny.push([kind,where(el),z.toFixed(3),el.textContent.slice(0,24)])
 }
 function where(el){
   return el.closest('[data-lab],[data-fig],.q,article,section,.labindex')?.id||el.closest('[data-fig]')?.dataset.fig||el.tagName
 }
 for(const el of document.querySelectorAll('body *:not(style,script)')){
  if(el.closest('math,sub,sup,defs'))continue
  let r=el.getBoundingClientRect()
  if(!r.width||!r.height)continue
  if(el.clientWidth&&el.scrollWidth>el.clientWidth+2&&!el.matches('.visual,svg *')){
    clip.push([where(el),el.tagName,el.className,el.scrollWidth-el.clientWidth,el.textContent.slice(0,25)])
  }
  if(el.matches('video')){
    // 双屏影片.js 的最小画布字级，分别基于 1000 / 1600 画布。视频比例固定。
    let portrait=el.classList.contains('portrait')
    put(portrait?'短片竖屏预计':'短片横屏预计',r.width*(portrait?59/1000:39/1600),el)
  }
  if(![...el.childNodes].some(t=>t.nodeType===3&&t.data.trim()))continue
  const cs=getComputedStyle(el),sz=parseFloat(cs.fontSize)
  if(el.getScreenCTM){
    const mat=el.getScreenCTM();if(!mat)continue
    if(el.matches('tspan[baseline-shift=sub]')){scripts.push(+(sz*unit*Math.hypot(mat.a,mat.b)).toFixed(3));continue}
    put(el.closest('.apparatus')?'装置图':'原理图',sz*Math.hypot(mat.a,mat.b),el)
    const box=el.closest('svg').getBoundingClientRect()
    if(r.x<box.x-1||r.top<box.top-1||r.right>box.right+1||r.bottom>box.bottom+1)cross.push([where(el),el.textContent])
  }else{
    put(el.closest('nav, .toc,.entry,.subs,.routes,header,footer,.coverlinks')?'导航':el.closest('button,summary,.figtools,input')?'按钮与展开':el.closest('.tableframe')?'表格':el.closest('.q')?'题答':el.closest('figcaption,.labunit')?'图注与实验':el.closest('article>p')?'正文段落':'其余文字',sz,el)
  }
 }
 for(let m of document.querySelectorAll('math')){
  let r=m.getBoundingClientRect();if(!r.width||!r.height)continue
  put('数学基准字级',parseFloat(getComputedStyle(m).fontSize),m)
  if(r.x<-1||r.right>width+1)cross.push([where(m),m.textContent.slice(0,24),r.left,r.right])
 }
 // 深入到数学式里逐个查数字、标识符和单位。数学指数、积分限、下标和根指数按原生字级保留。
 const script=(el)=>{
   for(let ancestor=el.parentElement,node=el;ancestor&&ancestor.localName!=='math';node=ancestor,ancestor=ancestor.parentElement){
     if(['msub','msup','msubsup','mroot','mover','munder','munderover'].includes(ancestor.localName)&&node!==ancestor.firstElementChild)return true
   }
   return false
 }
 for(const token of document.querySelectorAll('math mn,math mi,math mtext')){
   if(script(token))continue
   const r=token.getBoundingClientRect()
   if(!r.height||!r.width)continue
   const kind=(token.closest('mfrac')?'分式内':'式内')+(token.localName==='mn'?'数字':'符号及单位')
   put(kind,parseFloat(getComputedStyle(token).fontSize),token)
 }
 let formulas=[...document.querySelectorAll('.expression')].filter(m=>m.clientWidth)
 let quantities=0,mathUnits=0
 for(const el of document.querySelectorAll('.measureword')){
   const boxes=[...el.getClientRects()].filter(r=>r.width>0&&r.height>0)
   if(!boxes.length)continue
   quantities++;if(el.classList.contains('mathunit'))mathUnits++
   if(boxes.some(r=>Math.abs(r.y-boxes[0].y)>3))cross.push([where(el),'数值与单位断行',el.textContent])
   if(el.classList.contains('mathunit')){
     const m=el.querySelector('math'),n=el.lastChild,r=m.getBoundingClientRect(),range=new Range()
     range.selectNodeContents(n);const t=range.getBoundingClientRect()
     if(t.top>r.bottom||t.bottom<r.top||t.left<r.right-1)cross.push([where(el),'行内公式与单位分离',el.textContent])
   }
 }
 for(let s of Object.values(sizes))s.min=+s.min.toFixed(3)
 return {width,quantities,mathUnits,scrollWidth:document.documentElement.scrollWidth,unit:paper?'pt':'px',sizes,svgSubscripts:scripts,figures:document.querySelectorAll('figure').length,labs:document.querySelectorAll('[data-lab]').length,
   scrollFigures:[...document.querySelectorAll('.visual')].filter(e=>e.scrollWidth>e.clientWidth).length,
   displays:formulas.length,splitDisplays:formulas.filter(m=>m.classList.contains('eqLines')).length,small:tiny,overflow:clip,escaped:cross}
}
async function main(){
 const results=[]
 for(let file of ['开始学习.html','实验室/实验图解.html','印刷底稿/主教材.html','印刷底稿/练习册.html','印刷底稿/解析册.html','印刷底稿/考试复习手册.html']){
   const paper=file.startsWith('印刷')
   await openLocal(file,960,844,1,false)
   if(paper)await send('Emulation.setEmulatedMedia',{media:'print'})
   for(let w of paper?[639]:process.env.TYPE_PROBE?[320,390]:[320,324,330,335,345,347,350,353,354,360,375,390,414,540,541,736,796,801,820,829,830,858,960,1280]){
     await send('Emulation.setDeviceMetricsOverride',{width:w,height:844,mobile:w<541,deviceScaleFactor:1})
     await run('('+ready.toString()+')()')
     let result=await run('('+examine.toString()+')('+paper+')')
     let {small,overflow,escaped,scrollWidth,sizes}=result
     let failed=small.length||overflow.length||escaped.length||scrollWidth!==w
     console.log(file,w,Math.min(...Object.values(sizes).map(s=>s.min)),result.unit,'小字 / 溢出 / 越界',small.length,overflow.length,escaped.length,'总宽',scrollWidth, failed?JSON.stringify([small.slice(0,2),overflow.slice(0,3),escaped.slice(0,3)]):'')
     if(failed)process.exitCode=1
     results.push({file,...result})
   }
 }
 fs.writeFileSync(p.join(process.env.TYPE_PROBE||p.join(dir,'核验'),'全书屏幕字号.json'),JSON.stringify(results,null,2))
}
main().catch(e=>{console.error(e);process.exitCode=1}).finally(stop)
