// 正常按需排版，逐工况与独立 Python 结果对照。读取 SVG 实际折线及 HTML 读数。
const {openLocal,run,send,stop,dir,visibleShot}=require('./本地排印.cjs')
const fs=require('fs'),p=require('path'),assert=require('node:assert/strict')
const ref=JSON.parse(fs.readFileSync(p.join(__dirname,'../核验/时间推进基准.json')))
const pause=t=>new Promise(r=>setTimeout(r,t))
const btn=a=>'#evolution [data-a="'+a+'"]'
const press=a=>run("document.querySelector("+JSON.stringify(btn(a))+").click();true")
const settle=()=>run('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(1))))')
const call=(f,...a)=>run('('+f.toString()+')(...'+JSON.stringify(a)+')')
function test(data,width){
 const el=document.getElementById('evolution'),get=q=>el.querySelector(q),next=get('[data-a=next]'),back=get('[data-a=prev]')
 const check=(v,why)=>{if(!v)throw Error(why)}
 let readings=0,points=0,states=0,minPx=100
 for(const [key,v] of Object.entries(data)){
  const f=Number(key.slice(4))
  get('[data-init='+key.slice(0,4)+']').click()
  get('[data-f="'+f.toFixed(2)+'"]').click()
  check(get('[data-dt]').textContent==='每步 '+(10*f)+' s','时间步 '+f)
  for(const row of v){
   if(row.n)next.click()
   const scale=Number(el.dataset.scale),range=get('input')
   check(+range.value===row.n && el.dataset.n===String(row.n),'步数')
   check(get('[data-clock]').textContent.endsWith('　'+row.t+' s'),'时间')
   check(+get('[data-high]').textContent===50+scale&&+get('[data-low]').textContent===50-scale,'刻度')
   check(back.disabled===(row.n===0)&&next.disabled===(row.n===v.length-1),'边界')
   check(range.getAttribute('aria-valuetext').includes('第 '+row.n+' 步'),'读屏')
   for(const s of ['explicit','implicit','exact']){
    const line=[...get('[data-series='+s+']').points],expect=row[s]
    check(line.length===13,'闭合点数')
    line.forEach(({x,y},i)=>{
     const t=(112-y)*scale/90+50
     check(Math.abs(t-expect[i%12])<.00002&&y>=21.999&&y<=202.001&&x===12+i*48,'纵坐标 '+key+' '+i)
     points++
    })
    const number=get('[data-value='+s+']').textContent
    check(/^\d{2}\.\d{3}$/.test(number)&&Math.abs(+number-expect[0])<.000501,'读数')
    readings++
   }
   states++
   if([0,1,v.length-1].includes(row.n)){
    check(el.scrollWidth<=el.clientWidth+1,'宽度')
    for(const item of el.querySelectorAll('button,strong,.eAxis,.eNote,.eValues span,[data-clock],p')){
     minPx=Math.min(minPx,parseFloat(getComputedStyle(item).fontSize))
     check(item.scrollWidth<=el.clientWidth+1 && item.getBoundingClientRect().right<=width+1,'排印 '+item.textContent)
    }
    for(const item of el.querySelectorAll('button,input'))check(item.getBoundingClientRect().height>=43.99,'按钮高度')
   }
  }
  back.click();check(+el.dataset.n===v.length-2,'后退')
  get('[data-a=reset]').click();check(+el.dataset.n===0,'重置')
  get('[data-a=end]').click();check(+el.dataset.n===v.length-1,'终点')
 }
 get('[data-init=wave]').click();get('[data-f="0.60"]').click()
 check(minPx>=18,'字号')
 return {width,states,points,readings,minPx}
}
async function main(){
 const rows=[]
 if(!process.env.BOOK_TEST_ROOT)fs.mkdirSync(p.join(dir,'核验/时间推进'),{recursive:true})
 for(const w of [320,390,768,1200,1440]){
  await openLocal('开始学习.html',w,w<500?1080:1010,1,w<500)
  await send('Emulation.setFocusEmulationEnabled',{enabled:true});await send('Page.bringToFront')
  await run("document.querySelector('a[href=\"#evolution\"]').click();true")
  await pause(370);await settle()
  const gap=await run("document.getElementById('evolution').getBoundingClientRect().top-document.querySelector('.bookbar').getBoundingClientRect().bottom")
  assert(gap>=-1&&gap<72,'锚点 '+w+' '+gap)
  const item=await call(test,ref,w)
  assert(item.states===98&&item.points===3822&&item.readings===294)
  await press('next')
  await run("document.querySelector('#evolution input').focus();true")
  for(const type of ['keyDown','keyUp'])await send('Input.dispatchKeyEvent',{type,key:'ArrowRight',code:'ArrowRight',windowsVirtualKeyCode:39,nativeVirtualKeyCode:39})
  await settle()
  assert.equal(await run("document.querySelector('#evolution').dataset.n"),'2')
  await press('play')
  await pause(835);await press('play')
  assert.equal(await run("document.querySelector('#evolution').dataset.n"),'3')
  await pause(740)
  assert.equal(await run("document.querySelector('#evolution').dataset.n"),'3')
  await press('end')
  await visibleShot('#evolution','核验/时间推进/'+w+'显式失稳.png')
  await press('play');await pause(115);await press('play')
  assert.equal(await run("document.querySelector('#evolution').dataset.n"),'0')
  await run("document.querySelector('#evolution [data-init=spot]').click();true")
  await press('next')
  await visibleShot('#evolution','核验/时间推进/'+w+'单点升温.png')
  rows.push({...item,keys:true,play:true,pause:true,restart:true})
 }
 if(!process.env.BOOK_TEST_ROOT)fs.writeFileSync(p.join(dir,'核验/推进实测.json'),JSON.stringify(rows,null,2))
 console.log('显式与全隐式',rows.length,'档宽度，曲线点',rows.reduce((s,r)=>s+r.points,0),'读数',rows.reduce((s,r)=>s+r.readings,0),'键盘、播放、暂停、重播通过')
}
main().catch(e=>{console.error(e);process.exitCode=1}).finally(stop)
