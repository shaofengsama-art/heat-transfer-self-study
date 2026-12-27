// 使用实际成品的默认按需渲染，含锚点、键盘、备份下载、错误路径和浏览器重载。
const {openLocal,run,send,stop,dir}=require('./本地排印.cjs')
const fs=require('fs'),p=require('path'),os=require('os'),assert=require('node:assert/strict'),{pathToFileURL}=require('node:url')
const book='开始学习.html',tmp=fs.mkdtempSync(p.join(os.tmpdir(),'heat-export-'))
const delay=t=>new Promise(r=>setTimeout(r,t))
const data={views:[]}
const call=(f,...a)=>run('('+f.toString()+')(...'+JSON.stringify(a)+')')
const click=s=>call(s=>{let e=document.querySelector(s);if(!e||e.disabled)throw Error('按钮不可用 '+s);e.click();return true},s)
const grade=(code,k)=>click('#q'+code.replace('.','\\.')+' [data-grade='+k+']')
const read=s=>call(s=>document.querySelector(s)?.textContent,s)
async function wait(expr){
 for(let i=0;i<125;i++){try{if(await run(expr))return}catch{}await delay(55)}
 throw Error(expr+' 未满足')
}
async function settle(){
 await run("document.fonts.ready.then(()=>new Promise(y=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(()=>y(1))))))")
}
async function key(name,code){
 for(const type of ['keyDown','keyUp'])await send('Input.dispatchKeyEvent',{type,key:name,code:name,windowsVirtualKeyCode:code,nativeVirtualKeyCode:code})
}
async function reload(){
 const old=await run('performance.timeOrigin')
 await send('Page.reload',{ignoreCache:true})
 await wait('performance.timeOrigin!=='+old+'&&document.readyState==="complete"&&document.querySelectorAll(".q>.self").length===509')
 await settle()
}
async function importJSON(file,ok=true){
 await send('Page.setInterceptFileChooserDialog',{enabled:true})
 await send('Runtime.evaluate',{expression:"document.getElementById('importProgress').click()",userGesture:true})
 const {root}=await send('DOM.getDocument',{depth:0})
 const {nodeId}=await send('DOM.querySelector',{nodeId:root.nodeId,selector:'#progressFile'})
 assert.equal(await run('document.getElementById("progressFile").value'), '')
 await send('DOM.setFileInputFiles',{nodeId,files:[file]})
 await wait(ok?'!document.getElementById("applyBox").hidden':'document.getElementById("notice").textContent.startsWith("导入失败")')
 await settle()
}
async function shot(tag){
 if(process.env.BOOK_TEST_ROOT)return
 const x=await send('Page.captureScreenshot',{captureBeyondViewport:false,fromSurface:true})
 fs.mkdirSync(p.join(dir,'核验','学习工具'),{recursive:true})
 fs.writeFileSync(p.join(dir,'核验','学习工具',tag+'.png'),Buffer.from(x.data,'base64'))
}
async function markTest(){
 const first=await call(()=>{
  const qs=[...document.querySelectorAll('.q[id^=q]')],marks={}
  const bad=[]
  for(const [i,q] of qs.entries()){
   const buttons=[...q.querySelectorAll(':scope>.self button')]
   const mode=()=>buttons.filter(k=>k.getAttribute('aria-pressed')==='true').map(k=>k.dataset.grade).join()
   if(buttons.map(b=>b.textContent).join('|')!=='已独立完成|加入错题本|未做'||mode()!=='new')bad.push([q.id,'初值'])
   for(const b of buttons){b.click();if(mode()!==b.dataset.grade)bad.push([q.id,b.textContent])}
   const s=i%3
   if(s<2){buttons[s].click();marks[q.id.slice(1)]=mode()}
  }
  return {marks,bad,graded:qs.length,all:qs.map(q=>[q.id.slice(1),q.querySelector('strong').textContent.match(/L\d/)[0]])}
 })
 assert.deepEqual(first.bad,[]);assert.equal(first.graded,509)
 assert.deepEqual(first.all.slice(0,9).map(([k])=>k),Array.from({length:9},(_,i)=>'D'+(i+1)))
 assert.deepEqual(first.all.slice(-12).map(([k])=>k),['F','G'].flatMap(x=>Array.from({length:6},(_,i)=>x+(i+1))))
 const saved=await run('JSON.parse(localStorage.getItem(Object.keys(localStorage).find(k=>k.startsWith("afe.heat.v7.")&&!k.endsWith("collapsed"))))')
 assert.deepEqual(saved.marks,first.marks)
 const states=()=>call(()=>Object.fromEntries([...document.querySelectorAll('.q[id^=q] .self button[aria-pressed=true]')].filter(x=>x.dataset.grade!=='new').map(x=>[x.closest('.q').id.slice(1),x.dataset.grade])))
 await reload();assert.deepEqual(await states(),first.marks)
 await click('#showProgress');await click('#showChapters')
 const progress=await call(()=>[...document.querySelectorAll('#chapterTotals button')].map(b=>[b.dataset.group,b.lastChild.textContent]))
 for(const [c,value] of progress){
  const qs=first.all.filter(([k])=>(/^\d/.test(k)?k.split('.')[0]:k[0])===c)
  const d=qs.filter(([k])=>first.marks[k]==='done').length
  assert.equal(value,d+'/'+qs.length+'　'+Math.floor(d*100/qs.length)+'%')
 }
 assert.equal(progress.length,16)
 await click('#showChapters')
 const check=await call(()=>{
  const id=s=>document.getElementById(s),select=(s,v)=>{id(s).value=v;id(s).dispatchEvent(new Event('change'))}
  let rows=[]
  for(const {value:c} of id('pickChapter').options){
   select('pickChapter',c)
   for(let l of ['all','L1','L2','L3','L4','L5']){
    select('pickLevel',l)
    for(let mode of ['all','done','wrong','new']){
     select('pickState',mode)
     while(!id('loadMore').hidden)id('loadMore').click()
     rows.push([c,l,mode,[...id('matchList').querySelectorAll('a')].map(a=>a.hash.slice(2))])
    }
   }
  }
  id('resetFilter').click()
  return rows
 })
 for(const [c,l,mode,ids] of check){
  const wanted=first.all.filter(([k,d])=>(c==='all'||(/^\d/.test(k)?k.split('.')[0]:k[0])===c)&&(l==='all'||l===d)&&(mode==='all'||(first.marks[k]||'new')===mode)).map(([k])=>k)
  assert.deepEqual(ids,wanted,c+' / '+l+' / '+mode)
 }
 assert.equal(check.length,408)
 await send('Browser.setDownloadBehavior',{behavior:'allow',downloadPath:tmp})
 await click('#exportProgress')
 let file
 for(let i=0;i<100;i++){file=fs.readdirSync(tmp).find(f=>f.endsWith('.json'));if(file)break;await delay(30)}
 assert.ok(file,'进度备份未生成')
 file=p.join(tmp,file)
 const out=JSON.parse(fs.readFileSync(file,'utf8'));assert.deepEqual(out,saved)
 await click('#closeProgress');await grade('D3','wrong');await grade('D2','new')
 assert.equal(await run('document.querySelector("#relearn a:last-child")?.hash'),'#s0.2.1')
 const before=await states()
 await click('#showProgress')
 const broken=['{',JSON.stringify([]),' '.repeat(100001),JSON.stringify({...out,bank:'unknown'}),JSON.stringify({...out,schema:0}),JSON.stringify({...out,marks:[]}),JSON.stringify({...out,marks:{Z123:'wrong'}}),JSON.stringify({...out,marks:{D1:'<img>'}}),JSON.stringify({...out,marks:{['__proto__']:'done'}})]
 for(let [i,text] of broken.entries()){
  const name=p.join(tmp,'坏文件'+i+'.json')
  fs.writeFileSync(name,text);await run("document.getElementById('notice').textContent=''")
  await importJSON(name,false)
  assert.equal(await run('document.getElementById("applyBox").hidden'),true)
  assert.deepEqual(await states(),before)
 }
 await importJSON(file);await click('#cancelImport');assert.deepEqual(await states(),before)
 await importJSON(file);await click('#confirmImport');assert.deepEqual(await states(),first.marks)
 await click('#undoProgress');assert.deepEqual(await states(),before)
 await importJSON(file);await click('#confirmImport');await reload();assert.deepEqual(await states(),first.marks)
 await click('#showProgress');await click('#reviewWrong');await settle()
 assert.equal(await run('location.hash'),'#qD2')
 assert.equal(await run('document.querySelectorAll("#qD2 details[open]").length'),0)
 await grade('D2','done')
 await click('#reviewLine button:first-of-type');await settle()
 assert.equal(await run('location.hash'),'#qD5')
 await click('#reviewLine button:last-of-type');await settle()
 assert.equal(await run('document.querySelector("#progress[open] #pickState").value'),'wrong')
 assert.equal(await run('!!document.querySelector("#matchList a[href=\\"#qD2\\"]")'),false)
 await click('#closeProgress')
 const injection=await send('Page.addScriptToEvaluateOnNewDocument',{source:"Object.defineProperty(window,'localStorage',{get(){throw new DOMException('本次测试模拟浏览器限制','SecurityError')}})"})
 await reload()
 assert.equal(await run('document.getElementById("saveWarning").hidden'),false)
 assert.deepEqual(await states(),{})
 await grade('G6','done');assert.deepEqual(await states(),{G6:'done'})
 await click('#showProgress');await importJSON(file);await click('#confirmImport')
 assert.deepEqual(await states(),first.marks)
 assert.match(await read('#saveState'),/存储受限/)
 await click('#closeProgress')
 await send('Page.removeScriptToEvaluateOnNewDocument',injection)
 await reload()
 assert.equal((await states()).D2,'done')
 Object.assign(data,{graded:first.graded,choices:3*first.graded,filters:check.length,groups:progress.length,damaged:broken.length,download:true,reload:true,cancel:true,undo:true,limited:true,review:['D2','D5']})
}
async function screen(width){
 const wide=width>=1200
 await send('Emulation.setDeviceMetricsOverride',{width,height:844,mobile:width<600,deviceScaleFactor:1})
 await settle()
 if(process.env.OUT)console.log("size",width)
 const get=()=>call(()=>{
  const el=document.getElementById(location.hash.slice(1)),art=el?.closest('article')
  const top=el?.getBoundingClientRect().top??0
  return {hash:location.hash,delta:top-document.querySelector('nav').getBoundingClientRect().bottom,
  current:document.querySelector('#outline a[aria-current=location]')?.hash??null,section:art?'#'+art.id:null,
  total:document.documentElement.scrollWidth,pinned:!!document.querySelector('#sideDock #outline')?.clientWidth,
  auto:[...document.querySelectorAll('article')].filter(e=>getComputedStyle(e).contentVisibility==='auto').length}
 })
 const frame=async key=>{
  if(process.env.OUT)console.log("target",width,key)
  await settle();await delay(65)
  const r=await get()
  assert.equal(r.hash,'#'+key)
  assert.equal(r.total,width);assert.equal(r.pinned,wide)
  assert(r.delta>=-1&&r.delta<=80,JSON.stringify(r))
  if(key==='s2.1.3')assert.equal(r.section,'#s2.1')
  if(r.section)assert.equal(r.current,r.section)
  assert.equal(r.auto,74)
  return r
 }
 await run("location.hash='s10.3';true");await frame('s10.3')
 if(wide){
  await shot(width+'目录与图解')
  await click('#toggleIndex');assert.equal((await get()).pinned,false)
  await click('#toggleIndex')
 }else{
  await click('#toggleIndex');await settle()
  assert.equal(await run('document.getElementById("drawer").open'),true)
  if(width===390)await shot(width+'快捷目录')
 }
 const ids=await call(()=>{
  const box=document.getElementById('outline'),links=[...box.querySelectorAll('#catalog a[href^="#s"]')],host=box.closest('dialog')||box
  const q=document.getElementById('quickSearch').getBoundingClientRect(),r=box.querySelector('a[aria-current]').getBoundingClientRect()
  const bad=[...box.querySelectorAll('*')].filter(e=>e.clientWidth>0&&e.scrollWidth>e.clientWidth+2).map(e=>[e.outerHTML.slice(0,43),e.textContent.slice(0,15),e.scrollWidth,e.clientWidth])
  return [links.length,bad,host.scrollWidth-host.clientWidth,q.top,q.bottom,r.top,r.bottom]
 })
 assert.deepEqual(ids.slice(0,3),[74,[],0])
 assert(ids[3]>=0&&ids[4]<ids[5]&&ids[6]<=844,JSON.stringify(ids))
 await run("{const b=document.getElementById('quickSearch');b.value='傅里叶导热定律';b.dispatchEvent(new Event('input'));b.focus();true}")
 if(process.env.OUT)console.log('enter')
 await key('Enter',13);await frame('s2.1.3')
 await click('article[id="s2.1"] .turnPage a:last-child');await frame('s2.2')
 await click('article[id="s2.2"] .turnPage a:first-child');await frame('s2.1')
 const ids2=['s3.3.7','q6.1-3','s9.5','lab-fin','s10.4.6','s12.4','qG6','s0.1']
 for(const key of ids2){
  await call(k=>{location.hash=k;return true},key)
  await frame(key)
 }
 await call(()=>{location.hash='q1.2-2';return true});await frame('q1.2-2')
 await grade('1.2-2','wrong');await settle()
 if(width===390)await shot(width+'自评')
 await click('#showProgress');await settle()
 await run("document.getElementById('pickState').value='wrong';document.getElementById('pickState').dispatchEvent(new Event('change'));true")
 if(width===390||width===1280)await shot(width+'错题本')
 const errors=await call(()=>{
  const d=document.getElementById('progress'),bad=[]
  for(const e of [d,...d.querySelectorAll('*'),...document.querySelectorAll('.bookbar *,[id="q1.2-2"] .self *')]){
   const b=e.getBoundingClientRect()
   if(!b.width||!b.height||e.matches('option'))continue
   if(e.clientWidth&&e.scrollWidth-e.clientWidth>2||parseFloat(getComputedStyle(e).fontSize)<18||b.left<-.5||b.right>innerWidth+.5||e.matches('a,button,select')&&b.height<43.95)bad.push([e.tagName,e.textContent.slice(0,25),b.x,b.width,b.height])
  }
  return bad
 })
 assert.deepEqual(errors,[])
 await key('Escape',27);await delay(110)
 await send('Page.bringToFront')
 if(process.env.HEAT_DEBUG)console.log('escape',await run('[document.readyState,document.fonts.status,document.visibilityState,document.activeElement?.tagName]'))
 assert.equal(await run('document.getElementById("progress").open'),false)
 data.views.push({width,pinned:wide,targets:ids2.length+5,errors})
}
async function main(){
 await openLocal(book,390,844,1,true)
 // 隔离 Chrome 即使不是 macOS 最前窗口，也要向按需排版页发出真实渲染帧。
 await send('Emulation.setFocusEmulationEnabled',{enabled:true})
 await send('Page.bringToFront')
 const turns=await call(()=>{
  const arts=[...document.querySelectorAll('article')]
  return arts.every((a,i)=>{
   const links=[...a.querySelectorAll('.turnPage a')]
   return links.length===2&&links[0].hash==='#'+(arts[i-1]?.id||'menu')&&links[1].hash==='#'+(arts[i+1]?.id||'test')
  })&&arts.length
 })
 assert.equal(turns,74);data.sectionLinks=turns*2
 for(const width of [320,390,820,1199,1200,1280]){await screen(width);console.log('按需跳转、快捷目录、自评与键盘通过',width)}
 await send('Page.navigate',{url:pathToFileURL(p.join(dir,book)).href+'#s9.1.5'})
 await wait('location.hash==="#s9.1.5"&&!!document.querySelector("#catalog a[aria-current]")')
 await settle()
 assert.equal(await run('document.querySelector("#catalog a[aria-current]").hash'),'#s9.1')
 await run('localStorage.clear();true')
 await reload()
 await markTest()
 if(!process.env.BOOK_TEST_ROOT)fs.writeFileSync(p.join(dir,'核验','进度与目录实测.json'),JSON.stringify(data,null,2))
 console.log('学习工具',data)
}
main().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>{stop();fs.rmSync(tmp,{recursive:true,force:true})})
