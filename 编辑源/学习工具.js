// 电子阅读用。所有目录、链接和题号都从现有内容读取。原书导读不计入自评。
;(()=>{
 const id=k=>document.getElementById(k),all=(q,base=document)=>[...base.querySelectorAll(q)]
 function el(t,text,cls){
  const e=document.createElement(t)
  if(text!=null)e.textContent=text
  if(cls)e.className=cls
  return e
 }
 const link=(target,text)=>{const a=el('a',text);a.href='#'+target;return a}
 const button=(name,fn)=>{const b=el('button',name);b.type='button';b.onclick=fn;return b}
 const nextFrame=fn=>requestAnimationFrame(()=>requestAnimationFrame(fn))
 function go(target){
  const to=id(target)
  if(!to)return
  if(location.hash!=='#'+target)location.hash=target
  else{pin();to.scrollIntoView({block:'start',behavior:'instant'})}
 }
 const chapters=all('main>section[id^=ch]').filter(e=>/^ch\d+$/.test(e.id))
 const arts=all('main>article'),wide=matchMedia('(min-width:1200px)')
 const dock=id('sideDock'),outline=id('outline'),drawer=id('drawer'),toggle=id('toggleIndex')
 const panel=id('progress'),quick=id('quickSearch'),matches=id('quickMatches')
 const bookKey='afe.heat.v7',railKey=bookKey+'.collapsed'
 let folded=false
 try{folded=localStorage.getItem(railKey)==='yes'}catch{}
 function setRail(){
  const show=wide.matches&&!folded
  document.body.classList.toggle('folded',wide.matches&&folded)
  toggle.setAttribute('aria-expanded',String(show||drawer.open))
  toggle.setAttribute('aria-label',show?'收起目录':'快捷目录')
  toggle.textContent=show?'收起目录':'目录'
  id('hideIndex').textContent=wide.matches?'收起':'关闭'
 }
 function orient(){
  if(drawer.open)drawer.close()
  ;(wide.matches?dock:drawer).append(outline)
  setRail()
  mark(true)
 }
 function toggleSide(){
  folded=!folded
  try{localStorage.setItem(railKey,folded?'yes':'no')}catch{}
  setRail();mark(true)
 }
 toggle.onclick=()=>{
  if(wide.matches){toggleSide();return}
  drawer.showModal();setRail();mark(true)
 }
 drawer.addEventListener('close',setRail)
 id('hideIndex').onclick=()=>{if(wide.matches){toggleSide();toggle.focus()}else drawer.close()}
 for(const dlg of [drawer,panel])dlg.addEventListener('click',e=>{
  const r=dlg.getBoundingClientRect()
  if(e.target===dlg&&(e.clientX<r.left||e.clientX>=r.right||e.clientY<r.top||e.clientY>=r.bottom))dlg.close()
 })
 outline.addEventListener('click',e=>{
  const a=e.target.closest('a')
  if(!a||e.ctrlKey||e.metaKey||e.shiftKey)return
  e.preventDefault()
  if(drawer.open)drawer.close()
  if(quick.value){quick.value='';quick.oninput()}
  go(a.hash.slice(1))
 })
 const groupList=new Map(),catalogMap=new Map()
 const entries=all('main>article,main>section[id^=ch],main>section#diagnosis,main>section#test')
 const chapterTitle=c=>id('ch'+c).querySelector('h2').textContent.replace(/^第\d+章\s*/u,'')
 function expand(c,open=true){
  for(const [key,entry] of groupList){
   const yes=key===c&&open
   entry.list.hidden=!yes
   entry.btn.setAttribute('aria-expanded',String(yes))
  }
 }
 for(const ch of chapters){
  const c=ch.id.slice(2),shell=el('div','','chapterEntry')
  const btn=button('',()=>{expand(c,list.hidden);locate(btn)}),list=el('div')
  list.id='unit'+c;list.hidden=true
  btn.className='chapterToggle';btn.setAttribute('aria-controls',list.id)
  btn.setAttribute('aria-expanded','false');btn.setAttribute('aria-label','第'+c+'章 '+chapterTitle(c))
  btn.append(el('span',c),el('div',chapterTitle(c)))
  const cover=link(ch.id,'本章知识点')
  list.append(cover);catalogMap.set(ch.id,cover)
  for(const art of arts.filter(x=>x.id.startsWith('s'+c+'.'))){
   const a=link(art.id,art.querySelector('h2').textContent)
   list.append(a);catalogMap.set(art.id,a)
  }
  shell.append(btn,list);id('catalog').append(shell);groupList.set(c,{btn,list})
 }
 const rows=arts.map(e=>[e.id,e.querySelector('h2').textContent])
 for(const [i,art] of arts.entries()){
  const nav=el('div','','turnPage web')
  for(const [direction,[key,text]] of [['上一节',rows[i-1]||['menu','全书目录']],['下一节',rows[i+1]||['test','期末与考研模拟卷']]]){
   const a=link(key,'')
   a.append(el('b',key==='menu'?'返回目录':key==='test'?'下一步':direction),document.createTextNode(text))
   nav.append(a)
  }
  art.append(nav)
 }
 function locate(a){
  if(!a||quick.value||!(drawer.open||wide.matches&&!folded))return
  const host=drawer.open?drawer:outline
  const r=a.getBoundingClientRect(),h=host.getBoundingClientRect()
  if(r.top<h.top+133||r.bottom>h.bottom-8)host.scrollTop+=r.top-h.top-Math.max(135,host.clientHeight*.42)
 }
 let last,waiting=false
 function mark(force=false){
  waiting=false
  // 仅测每节的外框。读取屏外子节点的尺寸会强制浏览器排整本书。
  let lo=0,hi=entries.length
  while(lo<hi){
   let mid=(lo+hi)>>1
   if(entries[mid].getBoundingClientRect().top<=Math.min(innerHeight*.31,190))lo=mid+1
   else hi=mid
  }
  let key=entries[lo-1]?.id
  if(!force&&last===key)return
  catalogMap.get(last)?.removeAttribute('aria-current')
  last=key
  const a=catalogMap.get(key)
  if(a){
   a.setAttribute('aria-current','location')
   expand(key.startsWith('ch')?key.slice(2):key.slice(1).split('.')[0])
   locate(a)
  }
 }
 function queue(){if(!waiting){waiting=true;requestAnimationFrame(()=>mark())}}
 wide.addEventListener('change',orient)
 addEventListener('scroll',queue,{passive:true})
 addEventListener('resize',queue)
 orient()
 quick.oninput=()=>{
  id('outlineBody').hidden=!!quick.value.trim()
  window.searchBook(quick,matches)
  ;(drawer.open?drawer:outline).scrollTop=0
 }
 quick.onkeydown=e=>{if(e.key==='Enter'&&!e.isComposing){e.preventDefault();matches.querySelector('a')?.click()}}
 // 锚点内的图、长式与折叠节先就位，再校正定位。浏览器自带的返回、页内搜索仍有效。
 let ticket=0
 for(const event of ['wheel','pointerdown','touchstart','keydown'])addEventListener(event,()=>{ticket++},{passive:true,capture:true})
 function pin(){
  const to=id(location.hash.slice(1)),seq=++ticket
  if(!to||!to.closest('article')&&!to.matches('section[id^=ch],.q,#diagnosis,#test'))return
  if(to.matches('details'))to.open=true
  if(to.matches('#swap-layout,#read-hx,[id^=play-]'))return
  const art=to.closest('article')
  let frames=0
  function adjust(){
   if(seq!==ticket)return
   if(art)window.fitArticle?.(art)
   const y=parseFloat(getComputedStyle(to).scrollMarginTop)||0
   if(frames===0||Math.abs(to.getBoundingClientRect().top-y)>1)to.scrollIntoView({block:'start',behavior:'instant'})
   mark()
   // 上一节退出跳过状态时，图与长式常在后续一至两帧才重排。
   if(++frames<9)requestAnimationFrame(adjust)
  }
  adjust()
 }
 addEventListener('hashchange',pin)
 addEventListener('load',()=>{if(location.hash)pin();else mark()})
 document.addEventListener('click',e=>{
  const a=e.target.closest('a')
  if(a&&a.hash&&a.hash===location.hash&&!e.metaKey&&!e.ctrlKey&&!e.shiftKey)requestAnimationFrame(pin)
 })
 // 只写题号和自评值。换题库后必须重新核对，不能把旧题号直接套在新题上。
 if(!id('relearn'))return // 四节排版样张不读写整本题库的学习记录
 const labels={done:'已独立完成',wrong:'加入错题本',new:'未做'}
 const summary={done:'已完成',wrong:'错题',new:'未做'}
 const groups=new Map([['D','课前自测'],...chapters.map((ch,i)=>[String(i),'第'+i+'章']),['F','期末卷'],['G','考研卷']])
 const chapter=id('pickChapter'),level=id('pickLevel'),filter=id('pickState')
 const bank='/*BANK*/',storageKey=bookKey+'.'+bank
 for(const [c,label] of groups)chapter.add(new Option(label,c))
 const list=all('.q[id^=q]').map(box=>{
  const code=box.id.slice(1),c=/^\d/.test(code)?code.split('.')[0]:code[0]
  const l=box.querySelector('strong').textContent.match(/L[1-5]/)[0]
  const row=el('div','','self web')
  row.setAttribute('role','group');row.setAttribute('aria-label',code+' 自评')
  const prompt=[]
  for(const n of box.childNodes){
   if(n.nodeType===1&&n.classList.contains('reveals'))break
   if(n.nodeName!=='STRONG')prompt.push(n.textContent)
  }
  for(const [value,label] of Object.entries(labels)){
   const b=button(label,()=>grade(code,value));b.dataset.grade=value;row.append(b)
  }
  box.append(row)
  return {box,code,c,l,row,prompt:prompt.join('').trim().replace(/\s+/g,' '),back:box.querySelector('.backlinks a')}
 })
 const lookup=new Map(list.map(q=>[q.code,q]))
 let data=new Map(),storeOK=true,corrupt=false,staged,previous,count=20,session
 const notice=msg=>id('notice').textContent=msg
 function dump(v){return JSON.stringify({kind:'AI for Education / 传热学',schema:1,bank,marks:Object.fromEntries(v)},null,2)}
 function parse(text){
  if(typeof text!=='string'||text.length>100000)throw Error('文件长度异常')
  const p=JSON.parse(text.replace(/^\uFEFF/,''))
  if(!p||Object.keys(p).sort().join(',')!=='bank,kind,marks,schema'||p.kind!=='AI for Education / 传热学'||p.schema!==1||p.bank!==bank||!p.marks||typeof p.marks!=='object'||Array.isArray(p.marks))throw Error('题库版本或格式不符')
  const incoming=new Map(Object.entries(p.marks))
  for(const [code,state] of incoming)if(!lookup.has(code)||!['done','wrong'].includes(state))throw Error('未知题号或自评值')
  return incoming
 }
 try{
  const saved=localStorage.getItem(storageKey)
  if(saved!==null)try{data=parse(saved)}catch{corrupt=true}
  const test=storageKey+'.write'
  localStorage.setItem(test,'test');localStorage.removeItem(test)
 }catch{storeOK=false}
 function storageStatus(){
  const help=corrupt?'旧记录无法读取，已保留。当前只记在本页，请导出备份。':!storeOK?'本机存储受限。关闭或刷新前，请在“进度与错题本”导出 JSON。':'进度保存在当前浏览器。移动文件或清理浏览数据前请导出。'
  id('saveState').textContent=help
  id('saveWarning').hidden=storeOK&&!corrupt
  id('saveWarning').textContent=help
 }
 function store(){
  if(!corrupt)try{
   const v=dump(data)
   localStorage.setItem(storageKey,v)
   storeOK=localStorage.getItem(storageKey)===v
  }catch{storeOK=false}
  storageStatus()
 }
 const state=q=>data.get(q.code)||'new'
 function update(q){
  for(const b of q.row.children)b.setAttribute('aria-pressed',String(b.dataset.grade===state(q)))
  let warn=q.box.querySelector('.memoryOnly')
  if((!storeOK||corrupt)&&state(q)!=='new'){
   if(!warn){warn=el('div','只记在本页，请到进度面板导出。','memoryOnly web');q.box.append(warn)}
  }else warn?.remove()
 }
 function diagnostic(){
  const d=list.filter(q=>q.c==='D')
  const block=id('relearn').querySelector('div'),wrong=d.filter(q=>state(q)==='wrong')
  block.replaceChildren(el('div','已完成 '+d.filter(q=>state(q)==='done').length+' / '+d.length+'　错题 '+wrong.length))
  for(const q of wrong){
   const row=el('div')
   row.append(link(q.box.id,q.code),'　',link(q.back.hash.slice(1),q.back.getAttribute('aria-label')))
   block.append(row)
  }
 }
 function sync(){list.forEach(update);diagnostic();storageStatus();if(panel.open)render()}
 function grade(code,value){
  previous=null;id("undoProgress").hidden=true
  if(value==='new')data.delete(code);else data.set(code,value)
  store();update(lookup.get(code))
  if(code.startsWith('D'))diagnostic()
  if(panel.open)render()
 }
 addEventListener('storage',e=>{
  if(!storeOK||corrupt||e.key!==null&&e.key!==storageKey)return
  try{data=e.newValue===null?new Map():parse(e.newValue)}catch{corrupt=true}
  sync()
 })
 const done=items=>items.filter(q=>state(q)==='done').length
 const ratio=(a,b)=>Math.floor(a*100/b)+'%'
 function base(q){return (chapter.value==='all'||q.c===chapter.value)&&(level.value==='all'||q.l===level.value)}
 function selected(q){return base(q)&&(filter.value==='all'||state(q)===filter.value)}
 const totals=id('chapterTotals')
 function render(){
  const completed=done(list),wrong=list.filter(q=>state(q)==='wrong'),available=wrong.filter(base)
  id('percent').style.width=ratio(completed,list.length)
  id('totals').textContent='独立完成 '+completed+' / '+list.length+'（'+ratio(completed,list.length)+'）　错题 '+wrong.length+'　未做 '+(list.length-data.size)
  id('reviewWrong').disabled=!available.length
  id('reviewWrong').textContent='复刷错题（'+available.length+'）'
  id('reviewWrong').title='按当前范围与难度复刷'
  totals.replaceChildren()
  for(const [c,label] of groups){
   const items=list.filter(q=>q.c===c),n=done(items),bad=items.filter(q=>state(q)==='wrong').length
   const b=button('',()=>{chapter.value=c;level.value=filter.value='all';count=20;chapterOpen(false);render();chapter.focus()})
   b.dataset.group=c;b.append(el('span',label+(bad?'　错 '+bad:'')),el('span',n+'/'+items.length+'　'+ratio(n,items.length)))
   totals.append(b)
  }
  const hits=list.filter(selected),results=id('matchList')
  id('matchTotal').textContent='所选 '+hits.length+' 题'
  results.replaceChildren()
  if(!hits.length)results.append(el('div','没有符合条件的题。'))
  for(const q of hits.slice(0,count)){
   const a=link(q.box.id,'')
   const prompt=Array.from(q.prompt)
   a.append(el('span',q.code+'　'+q.l+'　'+prompt.slice(0,28).join('')+(prompt.length>28?'…':'')),el('span',summary[state(q)]))
   a.dataset.grade=state(q)
   a.onclick=e=>{e.preventDefault();end();closeDesk();go(q.box.id)}
   results.append(a)
  }
  id('loadMore').hidden=count>=hits.length
 }
 function chapterOpen(show){
  totals.hidden=!show
  id('showChapters').setAttribute('aria-expanded',String(show))
 }
 id('showChapters').onclick=()=>chapterOpen(totals.hidden)
 id('loadMore').onclick=()=>{count+=20;render()}
 for(const pick of [chapter,level,filter])pick.onchange=()=>{count=20;render()}
 id('resetFilter').onclick=()=>{chapter.value=level.value=filter.value='all';count=20;render()}
 function review(){
  const entry=session.items[session.index],i=session.index,max=session.items.length
  id('reviewLine')?.remove()
  const line=el('div','','reviewLine web');line.id='reviewLine'
  const move=n=>{session.index+=n;review()}
  line.append(el('strong','错题 '+(i+1)+' / '+max))
  if(i>0)line.append(button('上一题',()=>move(-1)))
  if(i+1<max)line.append(button('下一题',()=>move(1)))
  line.append(button('结束复刷',()=>{end();filter.value='wrong';showDesk()}))
  all('details',entry.box).forEach(d=>d.open=false)
  entry.box.prepend(line)
  go(entry.box.id)
  const b=entry.row.querySelector('button')
  nextFrame(()=>{if(session?.items[session.index]===entry)b.focus({preventScroll:true})})
 }
 function end(){id('reviewLine')?.remove();session=null}
 id('reviewWrong').onclick=()=>{
  const items=list.filter(q=>base(q)&&state(q)==='wrong')
  if(!items.length)return
  session={items,index:0};closeDesk();review()
 }
 function cancel(){id('applyBox').hidden=true;staged=null}
 function showDesk(){cancel();notice('');render();panel.showModal();panel.scrollTop=0}
 function closeDesk(){panel.close()}
 id('showProgress').onclick=showDesk
 id('closeProgress').onclick=closeDesk
 panel.addEventListener('close',cancel)
 id('exportProgress').onclick=()=>{
  const url=URL.createObjectURL(new Blob([dump(data)],{type:'application/json;charset=utf-8'}))
  const save=el('a','进度备份')
  save.href=url;save.download='传热学进度-'+new Date().toISOString().slice(0,10)+'.json'
  panel.append(save);save.click();save.remove()
  setTimeout(()=>URL.revokeObjectURL(url),60000)
  notice('已请求下载。请检查保存的文件。')
 }
 const file=id('progressFile')
 id('importProgress').onclick=()=>{cancel();file.value='';file.click()}
 file.onchange=async()=>{
  const src=file.files?.[0];cancel()
  if(!src)return
  try{
   if(src.size>100000)throw Error('length')
   const imported=parse(await src.text())
   if(!panel.open)return
   staged=imported
   const w=[...imported.values()].filter(v=>v==='wrong').length
   id('applyText').textContent='将用 '+(imported.size-w)+' 道完成、'+w+' 道错题替换当前进度。其余均标为未做。'
   id('applyBox').hidden=false;notice('');id('cancelImport').focus()
  }catch{notice('导入失败。文件损坏、题号或版本不符，原进度未改。')}
 }
 id('confirmImport').onclick=()=>{
  if(!staged)return
  previous=data;data=staged;corrupt=false;cancel()
  store();sync();id('undoProgress').hidden=false
  notice('已导入。可在本页撤销。')
 }
 id('cancelImport').onclick=()=>{cancel();notice('已取消，原进度未改。')}
 id('undoProgress').onclick=()=>{
  if(!previous)return
  data=previous;previous=null;cancel()
  store();sync();id('undoProgress').hidden=true;notice('已恢复导入前的进度。')
 }
 sync()
})()
