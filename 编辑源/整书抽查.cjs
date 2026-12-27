// 从完整的离线教材渲染。保留浏览器导航和相邻文字，现场操作题答、推导与短片。
const {openLocal,run,send,visibleShot,stop,dir}=require('./本地排印.cjs')
const fs=require('fs'),p=require('path')
const folder='核验/整书/'
const required=(ok,msg)=>{if(!ok)throw Error(msg)}
const wait=ms=>new Promise(f=>setTimeout(f,ms))
const sizes=[],actions={}
async function at(width,height=844){
 await send('Emulation.setDeviceMetricsOverride',{width,height,mobile:width<550,deviceScaleFactor:2})
 await run('new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(()=>ok(true))))')
 await wait(100)
}
async function shot(q,name,block='start'){
 await visibleShot(q,folder+name+'.png',block)
 const data=await run('(()=>{const el=document.querySelector('+JSON.stringify(q)+'),r=el.getBoundingClientRect();return {screen:innerWidth,target:el.id||el.dataset.fig||el.className,width:r.width,top:r.top,body:document.documentElement.scrollWidth}})()')
 sizes.push({name,...data})
 required(data.screen===data.body,'页面宽度异常 '+name)
}
async function videoPoint(q){
 let t=Date.now()
 while(Date.now()-t<4500){
  if(await run('(()=>{let v=document.querySelector("#play-spectrometer video");return v.readyState>=2&&!v.seeking&&v.paused&&Math.abs(v.currentTime-38)<.1&&'+q+'})()'))return true
  await wait(60)
 }
 return false
}
async function fullscreen(){
 const result=[]
 for(let entering of [true,false]){
  const expression=`new Promise(resolve=>{
   const frame=document.querySelector('#play-spectrometer .filmFrame'),btn=frame.querySelector('.full'),v=frame.querySelector('video')
   const end=()=>resolve({active:document.fullscreenElement===frame,button:btn.textContent,time:v.currentTime,paused:v.paused})
   document.addEventListener('fullscreenchange',()=>requestAnimationFrame(end),{once:true})
   btn.click();setTimeout(end,1600)
  })`
  const res=await send('Runtime.evaluate',{expression,userGesture:true,returnByValue:true,awaitPromise:true})
  const state=res.result.value
  required(state&&state.active===entering&&state.button===(entering?'退出':'全屏')&&state.paused&&Math.abs(state.time-38)<.1,'黑体全屏进出或暂停异常 '+JSON.stringify(state))
  result.push(state)
 }
 return result
}
async function main(){
 fs.mkdirSync(p.join(dir,folder),{recursive:true})
 await openLocal('开始学习.html',390,844,2,true);await require('./本地排印.cjs').allPages()
 await at(390)
 await shot('body','手机学习入口')
 await shot('.thermo','手机物性表','center')
 for(let sec of ['1.1','2.1','3.1','5.3','6.2.2','7.2','7.2.4','8.2','9.1','9.5','10.3','10.5.2','11.1','11.2.3','11.3.3','12.2','12.3','12.4.2'])await shot('[id="s'+sec+'"]','手机'+sec)
 for(const key of ['condense','spectrometer','shield','exchanger','diffusion','layout']){
  const first=await run('document.getElementById("lab-'+key+'").innerText')
  const count=await run('document.querySelectorAll("#lab-'+key+' .changes button").length-1')
  for(let i=0;i<count;i++){
   await run('document.querySelectorAll("#lab-'+key+' .changes button")['+i+'].click()')
   await shot('#lab-'+key,'手机'+key+'-'+i)
  }
  await run('document.querySelector("#lab-'+key+' .changes button:last-child").click()')
  required(first===await run('document.getElementById("lab-'+key+'").innerText'),'初值未复原 '+key)
 }
 await run('document.getElementById("play-spectrometer").open=true;document.querySelector("#play-spectrometer [data-seconds=\\"38\\"]").click()')
 required(await videoPoint('v.videoWidth===1080'),'黑体竖屏定位失败')
 await shot('#play-spectrometer .filmFrame','手机8.2带内接收','center')
 const msg=await run('document.querySelector("#play-spectrometer .transcript").innerText')
 required(msg.includes('8–13 μm')&&msg.includes('1.88 μW'),'波段或单位缺失')
 actions['黑体38s']=msg
 await at(1050,840)
 required(await videoPoint('v.videoWidth===1920'),'切换横屏丢失播放位置')
 await shot('#play-spectrometer .filmFrame','横屏8.2带内接收','center')
 actions['进入和退出全屏']=await fullscreen()
 await at(390)
 required(await videoPoint('v.videoWidth===1080'),'切换竖屏丢失播放位置')
 actions['横竖屏切换']='竖 → 横 → 竖，保持暂停在 38 秒'
 await run('document.getElementById("play-spectrometer").open=false')
 for(let k of ['7.2-1','6.2-1','8.2-1','9.3-5','10.5-5','11.1-5','12.2-3','12.4-6']){
  let sel='[id="q'+k+'"]'
  const result=await run('(()=>{const root=document.querySelector('+JSON.stringify(sel)+'),[h,a]=root.querySelectorAll("details");let states=[[h.open,a.open]];h.querySelector("summary").click();states.push([h.open,a.open]);h.querySelector("summary").click();a.querySelector("summary").click();states.push([h.open,a.open]);return {states,anchor:a.querySelector("a").hash}})()')
  required(JSON.stringify(result.states)==='[[false,false],[true,false],[false,true]]'&&result.anchor.startsWith('#s'),'题答预展开 '+k)
  actions[k]=result;await shot(sel,'答题'+k)
 }
 await at(320,760)
 await shot('.thermo','窄屏物性表','center')
 await at(320,570)
 const narrow=['critical','finbalance','threshold','profiles','chart','chartpos','chartheat','fitcheck','hydraulic','cavity','microbank','synergy','boil','meltfront','reflection','bandarea','projectray','trianglecavity','gasgap','hxpairs','shellpasses','passarea','flow','pipebypass','filmprofile','reactionpair','layoutnodes','tensorflux','cloak']
 for(const k of narrow){
  const sel='[data-fig="'+k+'"]'
  await run('(()=>{const f=document.querySelector('+JSON.stringify(sel)+');if(f.closest("details"))f.closest("details").open=true;window.fitGraph(f)})()')
  await shot(sel+' .visual','320-'+k,'center')
  if(['chart','chartheat'].includes(k)){
   const ok=await run('(()=>{const f=document.querySelector('+JSON.stringify(sel)+'),all=f.querySelectorAll("svg text");if(f.querySelectorAll("text[display=none]").length!==4)return false;f.querySelector(".figfull").click();const dlg=document.querySelector("dialog.labzoom"),labels=[...dlg.querySelectorAll("svg text")];const valid=labels.length===all.length&&labels.every(t=>t.getBoundingClientRect().width>0);dlg.querySelector("button").click();return valid})()')
   required(ok,'线算图大图还原全部刻度 '+k)
   await wait(25)
  }
 }
 actions['320像素原理图抽查']=narrow
 await at(360,800)
 const tabs=['wall','limit','plane','chart','chartheat','layergrowth','prprofiles','pipeentry','platefraction','rohsenow','stefan','bandarea','fitcheck','projectray','hxpairs','filmprofile','tensorflux']
 for(let k of tabs){
  const sel='[data-fig="'+k+'"]'
  await run('(()=>{const f=document.querySelector('+JSON.stringify(sel)+');if(f.closest("details"))f.closest("details").open=true})()')
  await wait(45)
  await shot(sel,'窄屏-'+k,'center')
  const result=await run('(()=>{const f=document.querySelector('+JSON.stringify(sel)+');f.querySelector(".figfull").click();const d=document.querySelector("dialog.labzoom");let ok=d.open&&d.querySelector("svg").getBoundingClientRect().width>500;d.querySelector("button").click();return ok})()')
  required(result,'图未放大 '+k)
  await wait(28)
 }
 actions['放大复位']=tabs
 await at(1280,900)
 await shot('body','电脑学习入口')
 await shot('#lab-windplate','电脑风洞')
 await shot('#lab-condense','电脑凝结')
 for(let k of ['shield','exchanger','diffusion','layout'])await shot('#lab-'+k+' .labpaper','电脑-'+k,'center')
 fs.writeFileSync(p.join(dir,folder,'抽查记录.json'),JSON.stringify({sizes,actions},null,2))
 console.log('整书截图',sizes.length,'，题答、放大和 38 s 横竖切换通过')
}
main().catch(e=>{console.error(e);process.exitCode=1}).finally(stop)
