// 题目、回看链接和资料页保留在离线文件里。一次只呈现一题。
;(()=>{
 const at=id=>document.getElementById(id)
 const box=at('oqText'),ch=at('oqChapter'),kind=at('oqKind'),num=at('oqNumber'),out=at('oqMatches'),status=at('oqStatus')
 if(!box)return
 const normalize=s=>s.normalize('NFKC').toLowerCase().replace(/[\s　]/g,'').replace(/[−‐—–－﹣]/g,'-').replace(/[。．]/g,'.')
 const cards=new Map([...document.querySelectorAll('#oqShelf .oqCard')].map(el=>{
  const label=el.querySelector('h3').textContent
  const [c,n]=el.id.slice(1).split('-')
  return [el.id,{el,c,n,k:el.id[0],label,words:normalize([label,el.querySelector('a:last-child')?.textContent,...[...el.querySelectorAll('p')].map(s=>s.textContent)].join(' '))}]
 }))
 let current,prev
 function close(){
  if(current)current.el.hidden=true
  current=null;out.replaceChildren();status.textContent=''
 }
 function repopulate(){
  if(ch.value==='12')kind.value='r'
  kind.querySelector('[value=o]').disabled=ch.value==='12'
  let prefix=kind.value+ch.value+'-'
  if(prev===prefix)return
  num.disabled=!ch.value
  num.replaceChildren(new Option('选题号',''))
  prev=prefix
  if(!ch.value)return
  for(let [id,v] of cards)if(id.startsWith(prefix))num.add(new Option(v.label.replace(/^(?:复习)?习?题 /,''),id))
 }
 function display(id,updateInput=false){
  const card=cards.get(id)
  if(!card)return false
  close()
  ch.value=card.c;kind.value=card.k;repopulate();num.value=id
  current=card;current.el.hidden=false
  if(updateInput)box.value=(card.k==='r'?'复习 ':'')+card.el.dataset.no
  return true
 }
 function useSelect(){
  close();box.value='';repopulate();num.value=''
 }
 ch.addEventListener('change',useSelect)
 kind.addEventListener('change',useSelect)
 num.addEventListener('change',()=>{
  if(!display(num.value,true)){box.value='';close()}
 })
 function list(items,offset=0){
  const size=7
  status.textContent='找到 '+items.length+' 题'
  for(let [id,v] of items.slice(offset,offset+size)){
   const a=document.createElement('a')
   a.href='#'+id;a.textContent=v.label
   a.addEventListener('click',ev=>{
    if(ev.button||ev.metaKey||ev.ctrlKey||ev.altKey||ev.shiftKey)return
    ev.preventDefault();display(id,true);location.hash=id
   })
   out.append(a)
  }
  if(items.length>offset+size){
   let more=document.createElement('button')
   more.textContent='再看几题'
   more.onclick=()=>{more.remove();list(items,offset+size)}
   out.append(more)
  }
 }
 function lookup(){
  close();ch.value='';kind.value='o';repopulate()
  const s=normalize(box.value)
  if(!s)return
  const m=s.match(/^(复习题?|r|习题|o)?(?:第)?(\d+)(?:章|[.、-]|之)(复习题?|r|习题|o)?(?:第)?(\d+)题?$/)
  if(m){
   const b=m[1]||m[3],r=b?b.startsWith('复习')||b==='r':s.includes('.')
   if(display((r?'r':'o')+(+m[2])+'-'+(+m[4])))return
   status.textContent='没有这个题号。可按章选择。'
   return
  }
  if(/^\d+[-.]?$/.test(s)){
   const c=String(parseInt(s))
   if(+c>=1&&+c<=12){
    ch.value=c;kind.value=s.includes('.')?'r':'o';repopulate()
    status.textContent='请选择题号，或继续输入。'
   }else status.textContent='请输入第 1 至 12 章的题号。'
   return
  }
  const matches=[...cards].filter(([_,v])=>v.words.includes(s))
  matches.sort((a,b)=>Number(normalize(b[1].label).includes(s))-Number(normalize(a[1].label).includes(s)))
  if(matches.length===1)display(matches[0][0])
  else if(matches.length)list(matches)
  else status.textContent='未找到。试试“砖墙”或“1-9”。'
 }
 box.addEventListener('input',e=>{if(!e.isComposing)lookup()})
 box.addEventListener('compositionend',lookup)
 // 先保存正在看的题号，再前往课程。返回时仍是同一题。
 at('oqShelf').addEventListener('click',e=>{
  const a=e.target.closest('a')
  if(!a||!current||!a.hash.startsWith('#s')||e.button||e.altKey||e.ctrlKey||e.metaKey||e.shiftKey)return
  if(location.hash!=='#'+current.el.id){
   try{history.replaceState(null,'','#'+current.el.id)}catch(_){}
  }
 })
 at('oqForm').onsubmit=e=>{e.preventDefault();lookup();if(current)current.el.scrollIntoView({block:'nearest'})}
 at('oqForm').onreset=ev=>{
  ev.preventDefault();box.value='';lookup();box.focus()
  if(cards.has(location.hash.slice(1)))location.replace('#originals')
 }
 function jump(){
  if(display(location.hash.slice(1),true)){
   let el=current.el
   requestAnimationFrame(()=>requestAnimationFrame(()=>{if(!el.hidden)el.scrollIntoView({block:'nearest'})}))
  }
 }
 window.addEventListener('load',jump)
 window.addEventListener('hashchange',jump)
 repopulate();jump()
})()
