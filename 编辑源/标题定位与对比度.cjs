// 点击回看后的落点和固定导航间距。对比度只统计纯色背景下的普通文字。
const fs=require('fs'),p=require('path'),{openLocal,run,dir,stop}=require('./本地排印.cjs')
async function reader(){
 const by=id=>document.getElementById(id),all=s=>[...document.querySelectorAll(s)],nav=document.querySelector('nav')
 const txt=e=>e.textContent.trim().slice(0,26)
 const problems=[],targets=new Set(),q=all('.q .backlinks a[href^="#s"]')
 for(const a of q){
  const pin=by(a.hash.slice(1))
  if(!pin||pin.tagName!=='H3'||!a.getAttribute('aria-label').endsWith(pin.textContent.trim().replace(/^\d+\.\d+\.\d+\s*/,'')))problems.push([a.hash,txt(a),pin&&txt(pin)])
  else targets.add(pin)
 }
 const top=nav?nav.getBoundingClientRect().bottom:0
 let min=1e3,max=0,keys=[...all('article,article h3[id],section[id^=ch]')],tested=0
 for(let el of keys){
  el.scrollIntoView({block:'start',behavior:'instant'})
  let box=el.getBoundingClientRect()
  let gap=box.top-top
  if(gap<-1||gap>100||box.width<1)problems.push(['遮字',el.id,Math.round(gap),box.width])
  min=Math.min(gap,min);max=Math.max(gap,max);tested++
 }
 for(let e of all('details'))e.open=true
 await document.fonts.ready
 await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))
 const rgb=s=>s.match(/[\d.]+/g)?.map(Number)||[0,0,0,0]
 const lum=a=>a.slice(0,3).reduce((acc,n,i)=>acc+[.2126,.7152,.0722][i]*(n/255<=.04045?n/(255*12.92):((n/255+.055)/1.055)**2.4),0)
 let n=0,weak=0,worst=22,colors=new Map(),skipped=0,minfont=1e3
 for(const el of all('body *')){
  if(el.closest('svg,math,button:disabled,sub,sup,script,style,[hidden]')||!Array.from(el.childNodes).some(t=>t.nodeType===3&&t.data.trim())||el.getBoundingClientRect().width<1)continue
  let prop=getComputedStyle(el),fg=prop.color,bg
  for(let o=el;o;o=o.parentElement){
   const ci=getComputedStyle(o)
   if(ci.backgroundImage!=='none')break
   if(!ci.backgroundColor.startsWith('rgba(')){bg=ci.backgroundColor;break}
  }
  if(!bg){skipped++;continue}
  n++
  const x=lum(rgb(fg))+.05,y=lum(rgb(bg))+.05,r=Math.max(x/y,y/x)
  const sz=parseFloat(prop.fontSize)
  if(sz<17.97)problems.push(['字号',sz,txt(el)])
  minfont=Math.min(minfont,sz);worst=Math.min(r,worst)
  const tag=fg+' / '+bg
  if(!colors.has(tag))colors.set(tag,{pair:tag,n:0,example:txt(el),ratio:+r.toFixed(3),tag:el.tagName})
  colors.get(tag).n++
  if(r<4.5)weak++
 }
 return {width:innerWidth,links:q.length,targets:targets.size,tested,range:tested?[min,max]:[],n,weak,skipped,minfont,worst,colors:[...colors.values()].sort((a,b)=>a.ratio-b.ratio),problems}
}
async function main(){
 const data=[]
 for(let file of ['开始学习.html','实验室/实验图解.html'])for(let width of [320,390,1280]){
  await openLocal(file,width,844,1,width<=500);await require('./本地排印.cjs').allPages()
  const v=await run('('+reader.toString()+')()')
  console.log(file,width,v.links,v.targets,v.tested,v.range,v.n,v.weak,v.minfont,v.worst,v.problems.length,JSON.stringify(v.problems.slice(0,3)),JSON.stringify(v.colors.filter(x=>x.ratio<4.5).slice(0,3)))
  data.push({file,...v})
 }
 if(!process.env.BOOK_TEST_ROOT)fs.writeFileSync(p.join(dir,'核验','标题定位与对比度.json'),JSON.stringify(data,null,1))
 if(data.some(rec=>rec.problems.length||rec.weak||!rec.n))throw Error('需核对锚点或普通文字对比度')
}
main().catch(e=>{console.error(e);process.exitCode=1}).finally(stop)
