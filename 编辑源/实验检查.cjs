const {openLocal,run,send,shot,stop,dir}=require('./本地排印.cjs')
const fs=require('fs'),p=require('path')
async function check(){
 await openLocal('实验室/实验图解.html',920,1180)
 const keys=await run('Array.from(document.querySelectorAll("[data-lab]"),p=>p.dataset.lab)')
 console.log('装置',keys)
 if(!keys.length)throw Error('未找到装置')
 for(let k of keys)await shot('#lab-'+k+' .labpaper','核验/图版/'+k+'.png',Number(process.env.SCALE||1))
 for(let width of [920,820,390,360,320]){
  await send('Emulation.setDeviceMetricsOverride',{width,height:900,mobile:width<500,deviceScaleFactor:1})
  await new Promise(r=>setTimeout(r,80))
  let a=await run('('+inspect.toString()+')()')
  console.log(width,JSON.stringify(a));if(a.width!==width||a.problems.length)process.exitCode=1
  if(width==390)for(let k of keys)await shot('#lab-'+k,'核验/图版/手机-'+k+'.png',1.6)
 }
}
function inspect(){
 const problems=[],tested=[];let smallest=1e6
 for(let f of document.querySelectorAll('[data-lab]')){
  const key=f.dataset.lab,bts=Array.from(f.querySelectorAll('.changes button')),initial=f.innerHTML
  if(!f.querySelector('image')||bts.length<2){problems.push(key+' 未绘制');continue}
  for(let [i,b] of bts.entries()){
   b.click()
   let svg=[...f.querySelectorAll('.apparatus svg')].find(s=>s.getBoundingClientRect().width),B=svg.getBoundingClientRect(),texts=[...svg.querySelectorAll('text')],scale=B.width/800
   if(!svg.getAttribute('aria-label')||!f.querySelector('.reason').innerText)problems.push([key,i,'缺少说明'])
   for(let [j,t] of texts.entries()){
    const r=t.getBoundingClientRect(),size=parseFloat(getComputedStyle(t).fontSize)*t.getScreenCTM().a;smallest=Math.min(size,smallest);if(size<17.98)problems.push([key,i,t.textContent,'小字',size])
    if(r.left<B.left-1||r.right>B.right+1||r.top<B.top-1||r.bottom>B.bottom+1)problems.push([key,i,t.textContent,'越界'])
    for(let u of texts.slice(j+1)){
     let v=u.getBoundingClientRect()
     if(v.x<r.right-scale*2&&v.right>r.x+scale*2&&v.y<r.bottom-scale*4&&v.bottom>r.y+scale*4)problems.push([key,i,t.textContent,u.textContent])
    }
   }
   tested.push([key,b.innerText])
  }
  if(f.innerHTML!==initial)problems.push(key+' 未复原')
 }
 return {width:document.body.scrollWidth,tests:tested.length,minPx:+smallest.toFixed(3),problems}
}
check().catch(e=>{console.error(e);process.exitCode=1}).finally(stop)

