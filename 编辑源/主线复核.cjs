// 对照同一章、节、元件的排印结果。仅加载两入口中的整书。基线由已交付的 HTML 生成一次，随编辑源保存。
const fs=require('fs'),p=require('path'),{openLocal,run,send,dir,stop}=require('./本地排印.cjs')
const out=process.env.PROOF_DIR||p.join(dir,'核验','精简')
fs.mkdirSync(out,{recursive:true})
const command=func=>'('+func.toString()+')()'
function readBook(){
 const rows=[],all=(q,r=document)=>Array.from(r.querySelectorAll(q))
 const chars=s=>Array.from(s.replace(/\s+/gu,'')).length
 const text=el=>{
   const walker=document.createTreeWalker(el,NodeFilter.SHOW_TEXT)
   let str=''
   while(walker.nextNode()){
    const n=walker.currentNode,e=n.parentElement
    if(!n.textContent.trim()||e.closest('defs,.web.figtools,.controls,button,.tasks,.changes,script,style,dialog,.figtools,output,.labbase,.labunit .web:not(.changes),.transposed,.labunit .slim,.readouts,[hidden]'))continue
    if(!e.getClientRects().length)continue
    str+=n.textContent
   }
   return str
 }
 for(const root of all('article')){
  const entry={i:root.id.slice(1),title:root.querySelector('h2').textContent,main:0,example:0,compact:0,plus:0,plusLines:0,each:0,steps:0,short:0,figures:0,experiments:0,eqs:0,qs:0,task:0,answer:0}
  for(const tag of root.children){
    if(tag.matches('p,aside,div.check,div.predict')){
      const t=text(tag).replace(/^例\s?\d+\.\d+·\d+\s*/u,'')
      entry.main+=chars(t)
      if(tag.matches('aside')){entry.example+=chars(t);entry.steps++}
      entry.each=Math.max(entry.each,chars(t))
      if(chars(t)<30)entry.short++
    }
    if(tag.matches('.extend')){
      let clone=tag.cloneNode(true)
      clone.querySelector('summary').remove()
      entry.plus+=chars(clone.textContent)
      entry.plusLines++
    }
    if(tag.matches('p,aside,.check,.predict,.eq,.display,figure,.tableframe,.labunit'))entry.compact+=chars(text(tag))
  }
  entry.figures=all('figure[data-fig]',root).length;entry.experiments=all('[data-lab]',root).length
  entry.eqs=all('.display,.eq',root).length
  for(const item of all('.tasks .q',root)){
    let copy=item.cloneNode(true)
    for(const e of all('strong,details,.self,.memoryOnly,.reviewLine',copy))e.remove()
    entry.qs++;entry.task+=chars(copy.textContent)
    for(const d of all('details',item)){
     let box=d.cloneNode(true)
     for(const a of all('a,summary,b,.self',box))a.remove()
     entry.answer+=chars(box.textContent.replace(/ · /g,''))
    }
  }
  rows.push(entry)
 }
 return rows
}
function leads(){
 const rows={}
 const all=(q,r=document)=>Array.from(r.querySelectorAll(q))
 for(const root of all('article')){
 const key=root.id.slice(1)
 const offset=root.getBoundingClientRect().top,slack=parseFloat(getComputedStyle(root).scrollMarginTop||0)
 const y=el=>el?Math.round(el.getBoundingClientRect().top-offset+slack):null
 const p=root.querySelector('p.scene'),clip=root.querySelector('.labunit .apparatus,.visual svg'),val=root.querySelector('.readouts'),aside=root.querySelector('aside'),eq=root.querySelector('.display')
 const filter=document.createTreeWalker(root,NodeFilter.SHOW_TEXT)
 let n=0,s='',heading=0
 while(filter.nextNode()){
   const t=filter.currentNode,e=t.parentElement
   if(!t.textContent.trim()||!e.getClientRects().length||e.closest('script,defs,style,.tasks'))continue
   const rect=e.getBoundingClientRect()
   if(rect.top-offset+slack>innerHeight)break
   for(let k=0;k<t.length;k++){
    if(!t.data[k].trim())continue
    const range=document.createRange()
    range.setStart(t,k);range.setEnd(t,k+1)
    const a=range.getBoundingClientRect(),top=a.top-offset+slack
    if(!a.width||top+a.height>innerHeight+0.1||top<0||a.left<0||a.right>innerWidth+1)continue
    n++;s+=t.data[k]
    if(e.closest('header,.labtop,article h2,article h3,article>small'))heading++
   }
 }
 rows[key]={n,heading,lead:y(p),firstVisual:y(clip),readout:val?y(val):null,readoutEnd:val?Math.round(y(val)+val.getBoundingClientRect().height):null,firstExample:y(aside),formula:y(eq),screen:s}
 }
 return rows
}
async function main(){
 await openLocal('开始学习.html',1280,960);await require('./本地排印.cjs').allPages()
 await send('Network.enable')
 await send('Network.setBlockedURLs',{urls:['http://*','https://*']})
 await run("document.fonts.ready.then(()=>true)")
 let rows=await run(command(readBook))
 if(rows.length!==74||rows.reduce((n,s)=>n+s.qs,0)!==488)throw Error('节号或任务不全')
 await send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true})
 await run('new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(()=>{window.layoutFormulas?.();ok(true)})))')
 await new Promise(r=>setTimeout(r,300))
 const screens=await run(command(leads))
 for(const r of rows)r.phone=screens[r.i]
 const output=p.join(out,'主线实测.json')
 fs.writeFileSync(output,JSON.stringify(rows,null,2))
 console.log('实际渲染',rows.length,'节',rows.reduce((n,t)=>n+t.main,0),'主线非空字符',rows.reduce((n,t)=>n+t.compact,0),'含图式表',rows.reduce((n,t)=>n+t.steps,0),'例块')
 for(const r of rows){
  if(process.env.SHORT_SCREEN&&!(process.env.SHORT_SCREEN.split(',').includes(r.i)))continue
  const box=await run('new Promise(resolve=>{const el=document.getElementById("s'+r.i+'");el.scrollIntoView({block:"start",behavior:"instant"});requestAnimationFrame(()=>requestAnimationFrame(()=>resolve([el.getBoundingClientRect().top,parseFloat(getComputedStyle(el).scrollMarginTop),document.querySelector("nav").getBoundingClientRect().bottom])))})')
  if(Math.abs(box[0]-box[1])>1 || box[0]<box[2])throw Error('偏移 '+r.i+' '+box)
  const d=await send('Page.captureScreenshot',{fromSurface:true,captureBeyondViewport:false})
  fs.writeFileSync(p.join(out,'首屏'+r.i+'.png'),Buffer.from(d.data,'base64'))
 }
}
main().catch(e=>{console.error(e);process.exitCode=1}).finally(stop)
