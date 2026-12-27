// 在两种 file:// 入口分别操作每个装置、短片定位按钮与播放器。
const fs=require('fs'),p=require('path'),{fileURLToPath}=require('url')
const {openLocal,run,stop,send,dir,shot,visibleShot}=require('./本地排印.cjs')
async function probe(){
 let result={width:document.body.scrollWidth,shots:0,zooms:0,voices:0,players:0,clips:[],halts:[],errors:[],remote:[],targets:[...new Set([...document.querySelectorAll('a[href],video[src]')].map(a=>a.href||a.src).filter(a=>a.startsWith('file:')))]}
 const wait=ms=>new Promise(r=>setTimeout(r,ms))
 const until=(v,test,ms=3000)=>new Promise((ok,no)=>{
  let t=performance.now()
  const poll=()=>{if(v.error)no(Error(v.src+' 播放错误 '+v.error.message));else if(test())ok(true);else if(performance.now()-t>ms)no(Error('视频等待超时 '+v.src+' '+v.currentTime+' '+v.readyState));else setTimeout(poll,28)}
  poll()
 })
 const check=(cond,reason)=>{if(!cond)result.errors.push(reason)}
 const ids=[...document.querySelectorAll('[id]')].map(n=>n.id)
 check(new Set(ids).size===ids.length,'编号不唯一')
 for(let el of document.querySelectorAll('a[href^="#"]'))check(ids.includes(el.hash.slice(1)),el.hash+' 没有目标')
 const expected={oven:['−15','+10'],cup:['30 °C'],touch:['20.74','29.75'],vacuum:['54.1'],wall:['50 W','6.5'],wire:['13.36'],fin:['107.07','64.3'],square:['29.96'],bath:['83.23','99.98'],rod:['36 W','84 W'],annular:['73.77'],windplate:['1.74','22.29'],tubebank:['16.57','7.24'],condense:['1.096','35.11','38.65','41.23','§7.2.4'],spectrometer:['147.97','32.22'],shield:['433.5','38.56','154.23'],exchanger:['66.69','86.62','66.62'],diffusion:['20.105','15.958','0.20627'],layout:['28.24','44.28']}
 for(let panel of document.querySelectorAll('[data-lab]')){
  let k=panel.dataset.lab,baseline=panel.innerText,buttons=[...panel.querySelectorAll('.changes button')],svg=panel.querySelector('svg')
  for(let t of expected[k])check(baseline.includes(t),[k,t,baseline.slice(0,320)])
  panel.querySelector('.enlarge').click()
  let dlg=document.querySelector('dialog.labzoom')
  check(dlg?.open&&dlg.querySelector('svg').getAttribute('aria-label')===svg.getAttribute('aria-label'),[k,'放大'])
  if(dlg){dlg.querySelector('button').click();await wait(18);result.zooms++}
  buttons.forEach((b,i)=>{
   b.click()
   if(i<buttons.length-1)check(b.getAttribute('aria-pressed')==='true'&&Number(panel.dataset.state)===i,[k,i,'工况'])
   if(k==='windplate'&&i===0)check(panel.innerText.includes('2.39')&&panel.innerText.includes('19.31'),k+' A')
   if(k==='windplate'&&i===2)check(panel.innerText.includes('1.24')&&panel.innerText.includes('24.51'),k+' C')
   if(k==='condense'&&i<3)check([['20.88','65.01','0.230'],['29.53','45.97','0.652'],['35.11','38.65','1.096','41.23']][i].every(x=>panel.innerText.includes(x)),k+' '+'ABC'[i])
   if(k==='spectrometer'&&i===2)check(['1766.86','24.04','4.83'].every(x=>panel.innerText.includes(x)),k+' 600 K')
   if(k==='tubebank'&&i===1)check(panel.innerText.includes('32.11')&&panel.innerText.includes('6'),k+' 宽排')
   if(k==='wire'&&i===2)check(panel.innerText.includes('图外对照'),k+'图外')
   if(k==='bath'&&i===3)check(panel.innerText.includes('81.80')&&panel.innerText.includes('60.36'),k+'200 s')
   if(k==='wall'&&i===2)check(panel.innerText.includes('53.33')&&panel.innerText.includes('5.33'),k+' h=40')
   if(k==='fin'&&i===2)check(panel.innerText.includes('63.54'),k+'五片')
   const newReadings={
    shield:[['3084.68','771.17'],['1542.34','385.59','433.5'],['771.17','192.79','433.5'],['154.23','38.56','433.5'],['77.12','19.28','433.5']],
    exchanger:[['73.96','72.08','52.08'],['66.69','86.62','66.62'],['69.02','81.97','61.97'],['74.66','70.68','50.68']],
    diffusion:[['0.30000','14.074'],['0.25461','14.986'],['0.20627','15.958'],['0.15481','16.993'],['0.10000','18.095']],
    layout:[['28.24','44.28'],['31.23','36.01'],['29.50','43.40'],['32.25','36.70']]
   }
   if(newReadings[k]?.[i]){
     const active=panel.querySelector('.apparatus').innerText+panel.querySelector('.reason').innerText
     check(newReadings[k][i].every(num=>active.includes(num)),[k,'工况 '+i,active])
     if(k==='diffusion')check(active.includes('20.105')&&active.includes('−'+newReadings[k][i][1])&&active.includes('+'+newReadings[k][i][1]),[k,'通量分解 '+i])
   }
   result.shots++
  })
  check(panel.innerText===baseline,[k,'恢复'])
 }
 for(let a of document.querySelectorAll('.labvideo')){
  a.click();await wait(90)
  let box=document.querySelector(a.hash),v=box.querySelector('video')
  check(box.open&&/^file:.*\/图\/[a-z]+-[hv]\.jpg$/.test(decodeURI(v.poster)),a.hash)
  const btnVoice=box.querySelector('.talk'),gain=box.querySelector('.volume input')
  check(v.paused&&v.defaultMuted&&v.muted&&btnVoice.textContent==='开启讲解'&&btnVoice.getAttribute('aria-pressed')==='false',a.hash+' 默认静音')
  btnVoice.click()
  check(!v.muted&&btnVoice.textContent==='关闭讲解'&&btnVoice.getAttribute('aria-pressed')==='true'&&v.paused,a.hash+' 讲解开关')
  gain.value=42;gain.dispatchEvent(new Event('input'))
  check(Math.abs(v.volume-.42)<.001&&gain.getAttribute('aria-valuetext')==='42%'&&!gain.closest('label').hidden,a.hash+' 音量')
  check(box.scrollWidth<=box.clientWidth+1&&btnVoice.clientHeight>=42&&parseFloat(getComputedStyle(btnVoice).fontSize)>=18,a.hash+' 控件布局')
  btnVoice.click();check(v.muted&&gain.closest('label').hidden&&v.paused,a.hash+' 关闭讲解')
  result.voices++
  v.load()
  await until(v,()=>v.readyState>=2)
  let len=Number(box.querySelector('summary').innerText.match(/(\d+) 秒/)[1])
  const small=innerWidth<=829,expectedSize=small?[1080,1566]:[1920,1080]
  check(v.videoWidth===expectedSize[0]&&v.videoHeight===expectedSize[1]&&Math.abs(v.duration-len)<.1,a.hash+' 媒体信息')
  const px=v.getBoundingClientRect().width*(small?.059:39/1600)
  check(px>17.98,a.hash+' 视频字小 '+px)
  result.minVideoFont=Math.min(result.minVideoFont||1e6,px)
  const btn=box.querySelector('.playbar .toggle'),slider=box.querySelector('.playbar input')
  btn.click();await until(v,()=>v.currentTime>.08&&!v.paused);btn.click();await until(v,()=>v.paused&&btn.textContent==='播放')
  const clock=box.querySelector('.playbar .clock')
  // 解码和 seeked 通知可能落在不同的事件循环。核对拖动当下和通知完成后两个时刻。
  let finished=false
  v.addEventListener('seeked',()=>{finished=true},{once:true})
  slider.value='2.5';slider.dispatchEvent(new Event('input'))
  const readout=()=>clock.textContent.startsWith('0:02 / ')&&slider.getAttribute('aria-valuetext')===clock.textContent&&Number(slider.value)===2.5
  check(readout(),a.hash+' 拖动即时读数 '+clock.textContent)
  await until(v,()=>finished&&Math.abs(v.currentTime-2.5)<.06&&!v.seeking&&v.paused)
  check(!v.controls&&readout(),a.hash+' 定位后读数 '+clock.textContent)
  result.players++
  let stops=[]
  for(let b of box.querySelectorAll('[data-seconds]')){
   b.click()
   await until(v,()=>v.paused&&!v.seeking&&v.readyState>=2&&Math.abs(v.currentTime-Number(b.dataset.seconds))<.08)
   let k=box.closest('.labunit').dataset.lab
   let expected=labCaptions[k].filter(row=>v.currentTime+.001>=row[0]).at(-1)[1]
   await until(v,()=>box.querySelector('.transcript').textContent===expected&&b.getAttribute('aria-pressed')==='true')
   check(box.querySelectorAll('.cuebar [aria-pressed=true]').length===1,k+' 定位状态')
   stops.push(+v.currentTime.toFixed(3))
  }
  await v.play();box.open=false;await until(v,()=>v.paused)
  result.clips.push([a.hash,len,stops])
 }
 result.remote=performance.getEntriesByType('resource').filter(r=>/^https?:/.test(r.name)).map(r=>r.name)
 return result
}
async function main(){
 let list=[]
 for(let [file,width] of [['实验室/实验图解.html',390],['开始学习.html',980]]){
  await openLocal(file,width,940,1,width<600);await require('./本地排印.cjs').allPages()
  await send('Network.enable')
  await send('Network.setBlockedURLs',{urls:['http://*','https://*']})
  if(width===390)await shot('.labindex','核验/手机实验目录.png',1.4)
  else await visibleShot('.labindex','核验/电脑实验目录.png','start')
  await run(`(async()=>{let box=document.getElementById('play-bath');box.open=true
   let v=box.querySelector('video');if(!v.muted)throw Error('首次打开没有静音')
   const event=name=>new Promise((ok,no)=>{const fail=setTimeout(()=>no(Error('没有收到 '+name)),4500);v.addEventListener(name,()=>{clearTimeout(fail);ok()},{once:true})})
   let m=event('loadedmetadata');v.load();await m;let s=event('seeked');v.currentTime=34;await s;await v.play();await new Promise(ok=>setTimeout(ok,170));v.pause()
   await new Promise(ok=>setTimeout(ok,900));return v.currentTime})()`)
  if(width===390)await shot('#play-bath','核验/手机视频定位.png',1.5)
  else await visibleShot('#play-bath','核验/电脑视频定位.png')
  await run("document.getElementById('play-bath').open=false")
  let report=await run('('+probe.toString()+')()')
  if(process.env.MEDIATEST){console.log(file,JSON.stringify(report.errors),report.minVideoFont);if(report.errors.length||report.width!==width)process.exitCode=1;continue}
  let targets={}
  for(let target of report.targets){
   let url=new URL(target),name=fileURLToPath(url)
   if(name!==dir&&!name.startsWith(dir+p.sep))throw Error('路径超出阅读包 '+target)
   if(!fs.existsSync(name))throw Error('缺失 '+name)
   if(url.hash&&name.endsWith('html')){
    if(!targets[name])targets[name]=fs.readFileSync(name,'utf8')
    if(!targets[name].includes('id="'+url.hash.slice(1)+'"'))throw Error('缺少锚点 '+target)
   }
  }
  report.targets=report.targets.length
  console.log(file,JSON.stringify(report));list.push([file,report])
  if(report.errors.length||report.remote.length||report.width!==width||report.clips.length!==11||report.players!==11||report.voices!==11||report.zooms!==19||report.shots!==90)process.exitCode=1
 }
 if(!process.env.BOOK_TEST_ROOT)fs.writeFileSync(p.join(dir,'核验/离线播放与交互.json'),JSON.stringify(list,null,2))
}
main().catch(e=>{console.error(e);process.exitCode=1}).finally(stop)
