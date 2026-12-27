// 对读者可见的目录、题号、检索结果及跳转做离线交互检验，不依赖输出 CSV。
const assert=require('node:assert/strict'),fs=require('fs'),p=require('path')
const {pathToFileURL}=require('node:url')
const {dir,openLocal,send,run,stop,visibleShot}=require('./本地排印.cjs')
const book='开始学习.html'
const output=p.join(dir,'核验')
const rows=[]
for(let c=1;c<=12;c++){
 let pg
 for(const l of fs.readFileSync(p.join(__dirname,'逐题导读',String(c).padStart(2,'0')+'.txt'),'utf8').trim().split(/\r?\n/)){
  if(l.startsWith('@')){pg=+l.slice(1);continue}
  const [tag,section,subject,first,note='']=l.split('|'),k=tag.startsWith('R')?'r':'o',n=+tag.replace('R','')
  const id=k+c+'-'+n,code=c+(k==='o'?'-':'.')+n
  rows.push({id,code,c,pg,k,section,subject,first,note})
 }
}
const call=(fn,arg)=>run('('+fn.toString()+')('+JSON.stringify(arg)+')')
const frame=()=>run('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))')
function testInputs(rows){
 const q=id=>document.getElementById(id),all=(sel,r=document)=>Array.from(r.querySelectorAll(sel))
 const same=(v,msg)=>{if(!v)throw Error(msg)}
 const tidy=t=>t.normalize('NFKC').replace(/\s/g,'')
 const box=q('oqText'),ch=q('oqChapter'),k=q('oqKind'),n=q('oqNumber'),status=q('oqStatus')
 const set=(el,v)=>{el.value=v;el.dispatchEvent(new Event(el.tagName==='INPUT'?'input':'change',{bubbles:true}))}
 const shown=()=>all('#oqShelf .oqCard:not([hidden])')
 const check=(id,msg=id)=>{const a=shown();same(id?a.length===1&&a[0].id===id:!a.length,msg+' 可见题号 '+a.map(e=>e.id))}
 same(!all('details[open]').length,'展开项应默认关闭')
 check('','初始')
 let withNotes=0,exercise=0,review=0,checked=0
 const items=all('#oqShelf .oqCard')
 same(items.length===rows.length,'导读条数')
 for(const r of rows){
  const {id,c,k:kind,section,code,subject,pg,first,note}=r
  set(box,(kind==='r'?'复习 ':'')+code)
  check(id)
  const item=q(id),pp=all(':scope>p',item),link=pp.at(-1).querySelector('a')
  same(ch.value===String(c)&&k.value===kind&&n.value===id&&!n.disabled,id+' 选题同步')
  same(item.dataset.no===code&&item.querySelector('h3').textContent.endsWith(subject),id+' 标题')
  same(pp.length===(note?3:2)&&tidy(pp[0].textContent)===tidy('第一步'+first),id+' 首步')
  if(note){same(tidy(pp[1].textContent)===tidy(note),id+' 条件');withNotes++}
  same(item.querySelector('.oqBase span').textContent==='原书第 '+pg+' 页',id+' 页码')
  same(item.querySelector('.oqBase a').hash==='#'+id,id+' 直达')
  same(link.hash==='#s'+section&&q('s'+section)?.tagName==='H3'&&tidy(link.textContent)===tidy('§'+q('s'+section).textContent),id+' 知识点 '+link.textContent)
  same(all('a',item).every(a=>a.hash&&q(a.hash.slice(1))),id+' 内部链接')
  if(kind==='o')exercise++;else review++
 }
 for(const chapter of Array.from(ch.options).map(t=>t.value).filter(Boolean)){
  set(ch,chapter)
  check('','按章切换')
  same(k.querySelector('[value=o]').disabled===(chapter==='12'),'第12章复习题')
  for(const kind of ['o','r']){
   const expected=rows.filter(r=>r.k===kind&&String(r.c)===chapter)
   if(!expected.length)continue
   set(k,kind)
   same(n.options.length===expected.length+1&&n.value==='','按类型筛选 '+chapter+kind)
   for(const r of expected){
    set(n,r.id);check(r.id)
    same(box.value===(kind==='r'?'复习 ':'')+r.code,r.id+' 回填')
    checked++
   }
   set(n,'');check('','重置选题')
  }
 }
 for(const [query,id] of [['１－９','o1-9'],['7-2','o7-2'],['复习 12.2','r12-2'],['4-R3','r4-3'],['第2章习题97','o2-97'],['1.3','r1-3'],['复习题 1-3','r1-3'],['习题1.3','o1-3']]){
  set(box,query);check(id,query)
 }
 for(const val of ['2-999','12-1','没有这个主题xyz']){set(box,val);check('',val);same(status.textContent.length>0,'缺错误提示')}
 set(box,'砖墙');check('o1-9','砖墙')
 set(box,'导热')
 const hits=all('#oqMatches a')
 same(hits.length>0&&hits.length<=7&&hits.every(a=>q(a.hash.slice(1)).textContent.includes('导热')),'导热关键词')
 const firstWord=hits[0].hash.slice(1)
 set(box,'导热')
 const more=q('oqMatches').querySelector('button')
 same(!!more,'分批展开');more.click()
 same(all('#oqMatches a').length===14,'第二组结果')
 q('oqForm').reset();check('','清空')
 same(!n.value&&n.disabled&&!ch.value&&!box.value&&!status.textContent&&!q('oqMatches').childElementCount,'清空筛选')
 const tree=all('.course'),links=all('.courseItems a[href^="#s"]')
 same(tree.length===13&&links.length===74,'首层目录')
 for(const item of tree){
  item.querySelector('summary').click()
  same(item.open&&all('.course[open]').length===1,item.id+' 展开')
  for(const a of all('.courseItems a[href^="#s"]',item))same(tidy(a.textContent)===tidy(q(a.hash.slice(1)).querySelector('h2').textContent),a.hash+' 节名不同')
 }
 tree.at(-1).querySelector('summary').click()
 const terms={}
 for(const [word,target] of [['Bi','s3.1.2'],['Fo','s3.1.2'],['3.66','s6.1.4'],['4.36','s6.1.4'],['NTU','s10.4.2'],['1.1','s1.1'],['§3.1','s3.1'],['傅里叶导热定律','s2.1.3'],['传热学的研究内容','s1.1'],['非稳态导热的基本概念','s3.1']]){
  set(q('find'),word)
  let a=all('#found a').map(a=>a.hash.slice(1))
  same(a.includes(target)&&a.every(k=>q(k)),'关键词 '+word+' '+a)
  if(word==='傅里叶导热定律')same(a[0]==='s2.1.3'&&q(a[0]).closest('article').id==='s2.1','定律直达知识点，归属第 2.1 节')
  if(word==='1.1')same(a[0]==='s1.1'&&a.every(id=>/^s1\.1(\.|$)/.test(id)),'节号误匹配')
  terms[word]=a
 }
 set(q('find'),'')
 const task=q('q1.1-1'),[hint,solution]=all('details',task)
 const click=d=>d.querySelector('summary').click()
 click(hint);same(hint.open&&!solution.open,'仅第一步');click(hint);click(solution)
 same(!hint.open&&solution.open,'仅解答');click(solution)
 return {exercise,review,withNotes,checked,firstWord,chapters:tree.length,sections:links.length,terms}
}
function measure(){
 let all=q=>Array.from(document.querySelectorAll(q)),bad=[],min=999
 const cards=all('.oqCard'),courses=all('.course')
 for(const c of cards)c.hidden=false
 for(const d of courses)d.open=true
 for(const el of all('#originals *,#menu *')){
  if(!el.offsetWidth||el.matches('option'))continue
  if(el.clientWidth&&el.scrollWidth>el.clientWidth+2)bad.push([el.tagName,el.closest('[id]')?.id,'过宽',el.scrollWidth-el.clientWidth])
  let rect=el.getBoundingClientRect()
  if(rect.left<-.5||rect.right>innerWidth+.5)bad.push([el.tagName,el.closest('[id]')?.id,'出界'])
  if(el.matches('input,select,button')||[...el.childNodes].some(t=>t.nodeType===3&&t.data.trim()))
    min=Math.min(min,parseFloat(getComputedStyle(el).fontSize))
 }
 const width=innerWidth,overall=document.documentElement.scrollWidth
 for(const c of cards)c.hidden=true
 for(const d of courses)d.open=false
 if(bad.length||min<18||width!==overall)throw Error(JSON.stringify({width,min,overall,bad:bad.slice(0,6)}))
 return {width,min,cards:cards.length,courses:courses.length}
}
async function main(){
 assert.equal(rows.length,754)
 const screen='核验/整书/'
 if(!process.env.BOOK_TEST_ROOT)fs.mkdirSync(p.join(dir,screen),{recursive:true})
 await openLocal(book,390,844,1,true)
 await send('Network.enable')
 await send('Network.setBlockedURLs',{urls:['http://*','https://*']})
 await frame()
 const tests=await call(testInputs,rows)
 assert.deepEqual([tests.exercise,tests.review,tests.withNotes,tests.checked],[624,130,404,754])
 tests.sizes=[]
 for(const width of [320,1280,390]){
  await send('Emulation.setDeviceMetricsOverride',{width,height:844,deviceScaleFactor:1,mobile:width<540})
  await frame()
  tests.sizes.push(await call(measure))
 }
 const type=val=>call(s=>{const box=document.querySelector('#oqText');box.value=s;box.dispatchEvent(new Event('input'));return box.value},val)
 await run('document.querySelector("#menu2 summary").click()')
 await visibleShot('#menu',screen+'学科目录.png','start')
 await run('document.querySelector("#menu2 a").click()')
 await frame()
 assert.equal(await run('location.hash'),'#s2.1')
 await run('document.querySelector("nav a[href=\\"#originals\\"]").click()')
 await frame()
 await type('导热')
 await run('document.querySelector("#oqMatches a").click()')
 await frame()
 assert.equal(await run('location.hash'),'#'+tests.firstWord)
 assert.equal(await run('document.querySelector(".oqCard:not([hidden])").id'),tests.firstWord)
 await run('document.getElementById("oqForm").reset()')
 await frame()
 assert.equal(await run('location.hash'),'#originals')
 await type('1-9')
 await frame()
 await visibleShot('#originals',screen+'原书查题.png','start')
 await run('document.querySelector("#o1-9 .oqBase a").click()')
 await frame()
 assert.equal(await run('location.hash'),'#o1-9')
 const link=await run('document.querySelector("#o1-9 p:last-of-type a").hash')
 await run('document.querySelector("#o1-9 p:last-of-type a").click()')
 await frame()
 assert.equal(await run('location.hash'),link)
 await run('history.back();true')
 for(let i=0;i<25;i++){await frame();if(await run('location.hash')==='#o1-9')break}
 assert.equal(await run('location.hash'),'#o1-9')
 assert.equal(await run('document.getElementById("oqText").value'),'1-9')
 await type('4-34')
 await run('document.querySelector("#o4-34 p:last-of-type a").click()')
 await frame()
 await run('history.back();true')
 for(let i=0;i<25;i++){await frame();if(await run('location.hash')==='#o4-34')break}
 assert.equal(await run('location.hash'),'#o4-34')
 assert.equal(await run('document.querySelector(".oqCard:not([hidden])").id'),'o4-34')
 await send('Page.navigate',{url:'about:blank'})
 await new Promise(r=>setTimeout(r,100))
 await send('Page.navigate',{url:pathToFileURL(p.join(dir,book)).href+'#r12-2'})
 for(let i=0;i<70;i++){
  await new Promise(r=>setTimeout(r,85))
  if(await run('document.readyState==="complete"&&document.querySelector(".oqCard:not([hidden])")?.id==="r12-2"'))break
 }
 await frame()
 tests.direct=await run('Array.from(document.querySelectorAll(".oqCard:not([hidden])")).map(el=>el.id)')
 assert.deepEqual(tests.direct,['r12-2'])
 assert.equal(await run('document.querySelector("#oqNumber").value'),'r12-2')
 assert.equal(await run('document.querySelector("#r12-2").getBoundingClientRect().bottom<=innerHeight+1&&document.querySelector("#r12-2").getBoundingClientRect().top>=document.querySelector("nav").getBoundingClientRect().bottom-1'),true)
 if(!process.env.BOOK_TEST_ROOT)fs.writeFileSync(p.join(output,'查题测试.json'),JSON.stringify(tests,null,2)+'\n')
 console.log('目录',tests.chapters,'章',tests.sections,'节，查题输入及下拉选择各',tests.checked,'次，条件',tests.withNotes,'条。关键词、清空、题号直达、回看与返回通过。',tests.sizes)
}
main().catch(e=>{console.error(e);process.exitCode=1}).finally(stop)
