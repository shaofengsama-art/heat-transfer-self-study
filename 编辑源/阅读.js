// 目录按真实编号定位，旧标题、同义词和常用英文缩写也可检索。
;(()=>{
 const box=document.getElementById('find'),out=document.getElementById('found')
 if(!box)return
 const norm=s=>s.normalize('NFKC').toLowerCase().replace(/[\s*—·－–'’\-]/gu,'')
 const arr=[...document.querySelectorAll('article h2,article h3[id],section[id^=ch] h2')].map(x=>{
  const own=x.closest('article,section'),id=x.id||own.id,title=x.textContent
  const more=x.matches('h2')?own.querySelector('.tag')?.textContent:''
  const raw=window.findAliases[id]||[],aliases=raw.map(s=>norm(s.replace(/^!/,''))),primary=raw.filter(s=>s.startsWith('!')).map(s=>norm(s.slice(1)))
  return {id,title,label:norm(title),more:norm(more||''),aliases,primary}
 })
 function refresh(box,out){
  out.replaceChildren()
  const word=norm(box.value).replace(/^§/,'')
  if(!word)return
  let n=word.match(/^(?:第)?(\d+)(?:章)?$/)
  const sec=/^\d+\.\d+(?:\.\d+)?$/.test(word)
  const abbr=/^[a-zα-ω]{1,4}$/.test(word)
  let matches=[]
  for(const item of arr){
   let {id,label,more,aliases,primary}=item,score=6
   if(n){if(id==='ch'+(+n[1]))score=0}
   else if(sec){
    if(id==='s'+word)score=0
    else if(id.startsWith('s'+word+'.'))score=1
    else if(aliases.includes(word))score=2
   }else if(primary.includes(word))score=-1
   else if(aliases.includes(word))score=0
   else if(!abbr&&label.replace(/^(第\d+章|\d+\.\d+(?:\.\d+)?)/,'')===word)score=0
   else if(!abbr&&label.endsWith(word)&&/^s\d+\.\d+$/.test(id))score=.5
   else if(!abbr&&label.includes(word))score=1
   else if(!abbr&&more.includes(word))score=2
   else if(!abbr&&aliases.some(a=>a.includes(word)))score=3
   if(score<6)matches.push([score,item])
  }
  matches.sort(([a],[b])=>a-b)
  for(let [_,item] of matches){
   let a=document.createElement('a')
   a.href='#'+item.id;a.textContent=item.title;out.append(a);window.arrangeTitle?.(a)
  }
  if(!matches.length)out.textContent='未找到。可换用节号或学科名。'
 }
 window.searchBook=refresh
 box.oninput=()=>refresh(box,out)
 box.onkeydown=e=>{
  if(e.key==='Enter'&&!e.isComposing){e.preventDefault();out.querySelector('a')?.click()}
 }
 for(let summary of document.querySelectorAll('.course summary')){
  summary.addEventListener('click',()=>{
   const d=summary.closest('details')
   if(!d.open){
    const open=[...document.querySelectorAll('.course[open]')]
    const top=summary.getBoundingClientRect().top
    for(const item of open)item.open=false
    const shift=summary.getBoundingClientRect().top-top
    if(shift)scrollBy(0,shift)
   }
  })
 }
})()

// 预测反馈只留在本次阅读。点击同一选项可重新遮住解说。
;(()=>{
 for(const box of document.querySelectorAll('.predict')){
  const bs=[...box.querySelectorAll('.picks button')],why=box.querySelector('.why'),title=why.querySelector('strong'),ans=title.textContent
  const pick=i=>{
   const reset=bs[i].getAttribute('aria-pressed')==='true'
   bs.forEach((b,j)=>b.setAttribute('aria-pressed',String(!reset&&j===i)))
   title.textContent=reset?ans:(i===Number(box.dataset.right)?'猜对了。':'应选“'+ans.slice(0,-1)+'”。')
   box.classList.toggle('chosen',!reset)
   box.classList.toggle('rethink',!reset&&i!==Number(box.dataset.right))
  }
  bs.forEach((b,i)=>b.addEventListener('click',()=>pick(i)))
 }
})()
