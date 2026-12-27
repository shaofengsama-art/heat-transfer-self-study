// 各表保留一份数据。窄屏按记录重排，查值表按列对拼合。
;(()=>{
 // 仅在电子版建议断行，目录、检索结果与正文的标题文字仍共用原来的数据。
 const parts=new Map((/*TERM_UNITS*/[]).map(v=>[v.replaceAll('/',''),v.split('/')]))
 const arrangeTitle=h=>{
   const label=h.textContent, m=label.match(/^((?:第\d+章\s+|(?:图 )?[0-9.·]+　)?)(.+)$/u)
   if(!m||!parts.has(m[2])||h.querySelector('.wordgroup'))return
   const words=parts.get(m[2])
   const first=h.querySelector(':scope > span:first-child')
   const prefix=first&&m[1].startsWith(first.textContent)?[first,document.createTextNode(m[1].slice(first.textContent.length))]:[document.createTextNode(m[1])]
   const nodes=[]
   for(let word of words){
     const part=document.createElement('i')
     part.className='wordgroup';part.textContent=word
     if(nodes.length)nodes.push(document.createElement('wbr'))
     nodes.push(part)
   }
   h.replaceChildren(...prefix,...nodes)
   h.classList.add('reflowtitle')
 }
 for(let h of document.querySelectorAll('article >h2, section[id^="ch"] >h2, h3[id^="s"],.labtop strong,.figtitle,.entry>a,section[id^="ch"] .row a,.labitem > span,.course summary>span:nth-child(2),.courseItems>a,#catalog .chapterToggle>div,#catalog a'))arrangeTitle(h)
 window.arrangeTitle=arrangeTitle
 for(const frame of document.querySelectorAll('.tableframe')){
  const table=frame.querySelector('table')
  if(!table||!table.tHead||!table.tBodies.length)continue
  const cols=[...table.tHead.rows[0].cells],rows=[...table.tBodies[0].rows],count=cols.length
  const duplicate=count>2&&!(count%2)&&cols.every((c,j)=>c.textContent===cols[j%2].textContent)
  if(!duplicate&&count<4&&!table.querySelector('math')&&rows.every(r=>[...r.cells].every(c=>c.textContent.length<12&&!c.querySelector('mfrac,msqrt')))&&cols.every(c=>c.textContent.length<10))continue
  const box=document.createElement('div')
  box.className='transposed'
  if(duplicate){
   const t=document.createElement('table')
   if(table.caption)t.append(table.caption.cloneNode(true))
   const h=t.createTHead().insertRow(),body=t.createTBody()
   for(let c of cols.slice(0,2))h.append(c.cloneNode(true))
   for(let j=0;j<count;j+=2)for(let row of rows){if(!row.cells[j].textContent.trim()||row.cells[j].textContent=='—')continue
    let r=body.insertRow()
    r.append(row.cells[j].cloneNode(true),row.cells[j+1].cloneNode(true))}
   box.append(t)
  }else{
   if(table.caption){
    const label=document.createElement('div');label.className='tabname';label.innerHTML=table.caption.innerHTML;box.append(label)
   }
   for(const row of rows){
    let dl=document.createElement('dl')
    for(const [j,c] of [...row.cells].entries()){
     let line=document.createElement('div')
     line.className='dataLine'+(c.textContent.length>24||cols[j].textContent.length>16||c.querySelector('math,mfrac,msqrt')?' wide':'')
     const dt=document.createElement('dt'),dd=document.createElement('dd')
     dt.innerHTML=cols[j].innerHTML;dd.innerHTML=c.innerHTML
     line.append(dt,dd);dl.append(line)
    }
    box.append(dl)
   }
  }
  frame.classList.add('stacked');frame.append(box)
 }
 // 移动端尽量直接看全图。若标注不能再放大，保留图中文字尺寸，允许在图内平移。
 // 小屏优先保留整幅图。只移动坐标标题与个别标签，测点、刻度和曲线不移动。
 const init=new WeakMap()
 const noteOffsets={
   limit:{'≤ 2.5 K/W':[21,0]},wall:{'实体墙':[0,6]},finarray:{'0.0090 m²':[0,8]},
   separation:{'剪切为正':[0,8],'剪切为零':[0,8],'剪切为负':[0,8]},
   meshrod:{'中点所在的格子':[0,6]},spacetime:{'空间位置 →':[0,8],'新':[0,-5],'旧':[0,-5]},
   mixcup:{'1 kg/s':[0,1],'3 kg/s':[0,1],'冷区　20 °C':[0,-2],'热区　60 °C':[0,-2]},
   film:{'冷':[0,-5],'壁':[0,3]},flow:{'热流体　→':[0,-2],'冷流体　←':[0,1],'冷流体　→':[0,1]},
   geometry:{'相对距离':[0,10]},lag:{'浸入时间 / s':[0,10]},
   delays:{'时间 / s':[0,10]},iter:{'迭代轮数':[0,10]},
   refine:{'区间数 N':[0,8]},
   layergrowth:{'离板高度 / mm':[13,-7],'距前缘 x / mm':[0,6]},
   platefraction:{'从前缘起的长度比例 s/L':[0,8]},rohsenow:{'壁面过热度 ΔT / K':[0,9]},
   stefan:{'固体熔化 · 在移动界面两侧量热流':[0,-10]},solarplate:{'散射 80':[18,2]},
   fitcheck:{'Pr':[-18,0],'Re':[24,6]},phase:{'45 W/cm²':[0,8],'4.5 W/cm²':[0,8]},
   wallslope:{'离壁距离 / mm':[0,10]},rodflow:{'距左端的位置 / cm':[0,9]},
   beerpath:{'光程 / m':[0,9]},amplify:{'时间步数':[0,9]},
   fanrise:{'运行时间 / min':[0,8]},peak:{'x / mm':[0,8]},
   checkenergy:{'已放 / kJ':[0,-9],'剩余 / kJ':[0,-9],'时间':[0,-9]}
 }
 // 320 像素短行保留测点原位。只移动轴名、图例和正文标注。
 const compactOffsets={
   critical:{'r / mm':[0,9]}, finbalance:{'横截面':[0,-12]},
   threshold:{'T / °C':[0,-8],'入水时间 / s':[-28,15]},
   profiles:{'中心':[0,9],'表面':[0,9],'X = x/L':[0,9],'20 s':[0,-7],'200 s':[0,8]},
   hydraulic:{'Nu = 4.43':[0,8],'Nu = 5.74':[0,8]},
   cavity:{'热壁 40 °C　　冷壁 20 °C　　重力 ↓':[0,-9],'总热流还须计入辐射':[0,7]},
   microbank:{'0.101 mW':[0,8],'10.05 mW':[0,8],'各支路平均流速 0.20 m/s　　均匀分流':[0,10]},
   synergy:{'90°':[0,-1],'60°':[0,-1],'120°':[0,-1],'0 K/s':[0,6],'+100 K/s':[0,6],'−100 K/s':[0,6],'对流项 U · ∇T　　局部示意':[0,12]},
   boil:{'A 起沸':[-10,3]},
   meltfront:{'距热壁 x / mm':[0,10]},
   reflection:{'镜面反射':[-15,-7],'漫反射':[-15,-7]},
   bandarea:{'波长 λ / μm':[0,8],'8–13 μm':[0,-5]}
 }
 // 窄屏只移动标注。刻度线、曲线和测点保留模型坐标。
 const rowsAtEdge={
  slope:{24:-8,226:8,126:4,66:-4},area:{235:5},conduct:{105:-9},convect:{242:6},
  wall:{21:-5,211:5},wind:{239:6},limit:{20:-6},fanrise:{19:-7,264:5},
  bc:{51:-8},geometry:{22:-5,265:6},
  finbalance:{192:6},peak:{271:6},truncation:{268:8},weights:{39:-5,65:5,122:-5,148:5,205:-5,231:5},
  delays:{229:7},semi:{242:6,269:14},cutcylinder:{277:8},meshrod:{35:-5,223:8},
  rodout:{26:-7,242:9},axisring:{236:9},iter:{258:5},spacetime:{52:-6,132:-6},
  wallslope:{22:-8,45:-4,71:4,116:-4,142:4,187:-4,213:4},
  microbank:{250:13},mixcup:{23:-5,92:-4,120:4},
  layergrowth:{14:-6,249:7,142:7},prprofiles:{120:-6},platefraction:{263:8},fitcheck:{21:-6},
  pipeentry:{277:8},pipebc:{258:6},bankgaps:{244:5,270:13},naturalprofile:{239:8},
  slip:{230:8},film:{238:6},filmstrip:{23:-5,270:9},filmcalc:{254:6},
  inundation:{69:-5,176:-4,204:4},boilphases:{22:-7},rohsenow:{276:5},
  vaporfilm:{252:8},dryout:{22:-7,60:-3,88:4,261:6},capillary:{22:-7},icegrowth:{23:-6},
  meltfront:{21:-7,61:-6,117:6},solidview:{107:6},irread:{26:-7},roof:{151:6},
  crossline:{23:-6},trianglecavity:{261:6},shellpasses:{24:-6,288:7},
  passarea:{274:5},hxpairs:{23:-11,54:-6,319:7},flow:{137:-3,168:3},pipebypass:{247:8},
  wetbulb:{25:-6},regression:{26:-9,272:-3,302:2,331:7}
 }
 const detailShift=(key,t,x,y)=>{
  let dx=0,dy=rowsAtEdge[key]?.[Math.round(y)]||0
  switch(key){
   case "gradient":if(t==="沿线温度不变")dx=-16;break
   case "fit":if(t==="预测 135")dx=8;if(x===33&&y===227)dy=7;break
   case "naturalprofile":if(t==="40 °C")dx=14;break
   case "boilcontrol":if(t==="①"){dx=9;dy=3}break
   case "plane":if(t==="36.00")dx=x<230?-4:4;break
   case "hxpairs":if(t==="0"&&y===262)dx=5;break
   case "cool":case "lag":if(t==="0"&&x<70)dx=4;break
   case 'slope':if(y===51)dy=2;break
   case 'exchange':if(t==='板 320 K')dy=-8;break
   case 'wall':if(t==='实体墙')dy+=5;break
   case 'critical':if(x===39)dx=-6;break
   case 'source':if(x===39&&y>150)dx=-6;break
   case 'storeheat':if(t==='储能 3000 J')dy=7;if(t==='0'&&x===39)dy=6;if(t==="100")dy=-6;if(y===22)dy=-6;break
   case 'threshold':if(y===241&&x===53)dx=4;break
   case 'truncation':if(x===35)dx=-8;break
   case 'chart':case 'chartheat':if(y===262)dy+=13;if(t==='Fo')dy=13;break
   case 'rodflow':if(y===21)dy=-13;if(x===37)dy=(y-124)*.12;break
   case 'iter':if(t==='中点 / °C')dx=10;else if(x===29)dx=-4;break
   case 'wallslope':if(x===32){if(t==='48')dy=7;dx=-5}break
   case 'mixcup':if(x===100)dx=9;break
   case 'flowbc':if(t==='给速度、入口温度')dx=8;break
   case 'layergrowth':if(x===29&&t==='0')dy=7;break
   case 'pipebc':if(t.startsWith('出口 '))dx=9;break
   case 'jetarea':if(t==='C'&&x===102)dy=3;break
   case 'boil':if(t==='A 起沸'){dx=9;dy=16};break
   case 'rohsenow':if(x===154)dx=-7;break
   case 'bandarea':if(t.includes('300 K'))dy=-6;break
   case 'solarplate':if(t==='散射 80')dx=11;break
   case 'reactionpair':if(t==='中面 0')dx=10;break
  }
  return [dx,dy]
 }
 const fit=el=>{
  const svg=el.querySelector('svg'),pane=el.querySelector('.visual')
  if(!svg||!pane.clientWidth)return
  if(!init.has(svg)){
   const tx=[...svg.querySelectorAll('text')]
   init.set(svg,{tx,pos:tx.map(t=>[+t.getAttribute('x'),+t.getAttribute('y')]),w:svg.viewBox.baseVal.width,h:svg.viewBox.baseVal.height})
  }
  const {tx,pos,w,h}=init.get(svg),key=el.dataset.fig
  svg.style.removeProperty('min-width');svg.style.removeProperty('font-size')
  let min=Math.min(552,pane.clientWidth),size=Math.max(17,Math.ceil(1806*w/min)/100)
  const room=size>17?(min<383?27:16):0
  svg.setAttribute('viewBox',[0,-room,w,h+2*room].join(' '))
  for(let [i,t] of tx.entries()){
    let [x,y]=pos[i],label=t.textContent
    if(room){
     let [dx,dy]=noteOffsets[key]?.[label]||[0,0]
     if(['chart','chartpos','chartheat'].includes(key)&&x===35)dx=-7
     if(key==='layergrowth'&&label==='0'&&x===29)dy=5
     if(key==='wall'&&y===21)dx=x<70?5:x>400?-5:0
     if(min<383){
      const [u,v]=compactOffsets[key]?.[label]||[0,0];dx+=u;dy+=v
      if(['chart','chartheat','chartpos'].includes(key)){
       if(x===35)dx=-15
       if(y===257){dy=5;if(key!=='chartpos')dx=x===62?-10:Math.abs(x-129.5)<.01?10:0}
       if(y===288)dy=8
      }
     }
     x+=dx;y+=dy
     if(min<383){const [a,b]=detailShift(key,label,x,y);x+=a;y+=b}
    }
    // 刻度线始终完整。极窄屏两幅线算图的纵轴隔一格印数，放大后恢复标全。
    let fewer=min<383&&['chart','chartheat'].includes(key)&&pos[i][0]===35&&Math.round(10*Number(label))%2===1
    if(fewer)t.setAttribute('display','none');else t.removeAttribute('display')
    t.setAttribute('x',x);t.setAttribute('y',y)
  }
  while(size>17){
   svg.style.fontSize=size+'px'
   const boxes=tx.map(t=>t.getBBox()).filter(b=>b.width>0)
   const trim=(key==='chart'||key==='chartheat')?2.1:1
   if(!boxes.some((r,i)=>r.x<0||r.x+r.width>w||r.y<-room||r.y+r.height>h+room||boxes.slice(i+1).some(b=>b.x<r.x+r.width+1&&b.x+b.width>r.x-1&&b.y<r.y+r.height-trim&&b.y+b.height>r.y+trim)))break
   const floorSize=Math.ceil(1802*w/min)/100
   size=size>floorSize?floorSize:Math.max(17,Math.round((size-.25)*100)/100)
  }
  svg.style.fontSize=size+'px'
  const want=Math.ceil(18.02*w/size)
  svg.style.minWidth=want+'px'
  const bar=el.querySelector('.figtools')
  if(bar)bar.querySelector('span').textContent=want>min?'左右滑动':''
 }
 window.fitGraph=fit
 const seen=new ResizeObserver(rows=>rows.forEach(row=>{if(row.contentRect.width>0)fit(row.target.closest('figure'))}))
 for(let el of document.querySelectorAll('figure[data-fig]')){
  const pane=el.querySelector('.visual');if(!pane)continue
  let tools=document.createElement('div');tools.className='figtools web';tools.innerHTML='<a class="figfull" role="button" tabindex="0">放大图</a><span></span>'
  pane.after(tools)
  const open=()=>{
   let dlg=document.createElement('dialog');dlg.className='labzoom'
   const name=el.querySelector('.figtitle').textContent
   dlg.setAttribute('aria-label',name)
   dlg.innerHTML='<div><strong>'+name+'</strong><button type="button">关闭大图</button></div><div class="zoomcontent graph"></div><p class="zoomnote"></p>'
   const svg=pane.querySelector('svg').cloneNode(true);svg.style.removeProperty('min-width');svg.style.removeProperty('font-size')
   const base=init.get(pane.querySelector('svg'))
   if(base){
    // 放大后恢复完整刻度。给轴名让出留白，测点和坐标位置保持不变。
    svg.setAttribute('viewBox',[-8,-18,base.w+16,base.h+36].join(' '))
    ;[...svg.querySelectorAll('text')].forEach((t,j)=>{
     const [dx,dy]=noteOffsets[el.dataset.fig]?.[t.textContent]||[0,0]
     t.removeAttribute('display');t.setAttribute('x',base.pos[j][0]+dx);t.setAttribute('y',base.pos[j][1]+dy)
    })
   }
   dlg.querySelector('.zoomcontent').append(svg)
   dlg.querySelector('.zoomnote').textContent=el.querySelector('figcaption').textContent
   dlg.querySelector('button').onclick=()=>dlg.close()
   dlg.addEventListener('close',()=>dlg.remove(),{once:true})
   document.body.append(dlg);dlg.showModal()
  }
  const b=tools.querySelector('a');b.onclick=open;b.onkeydown=e=>{if(['Enter',' '].includes(e.key)){e.preventDefault();open()}}
  pane.onclick=open;seen.observe(pane);if(!el.closest("article")||!window.IntersectionObserver)fit(el)
 }
})()

// 只在短行容不下等式时，在最外层的关系号或二元加减号前换行。
// 保留每个 MathML 原子和嵌套分式，改回宽屏后恢复原式。
;(()=>{
 const all=[...document.querySelectorAll('.expression')].filter(e=>e.firstElementChild?.localName==='math')
 const origin=new Map(all.map(el=>[el,el.firstElementChild]))
 const pieces=(math,items)=>{
  const m=math.cloneNode(false),r=math.firstElementChild.cloneNode(false)
  r.append(...items.map(t=>t.cloneNode(true)));m.append(r)
  return m
 }
 function split(el){
  const m=origin.get(el),row=m.firstElementChild
  const n=el.clientWidth-7
  if(!n||n<100||row.getBoundingClientRect().width<=n+2)return
  const a=[...row.children],boxes=a.map(r=>r.getBoundingClientRect())
  let options=[]
  for(let j=1;j<a.length;j++){
   let lead=a[j],prev=a[j-1]
   if(lead.localName!='mo'||!['=','≈','≡','+','−','⇒','→','×'].includes(lead.textContent))continue
   if(prev.localName==='mo'&&['=','≈','+','−','⇒'].includes(prev.textContent))continue
   let l=boxes[j-1].right-boxes[0].left,r=boxes.at(-1).right-boxes[j].left
   if(l<=n&&r<=n)options.push({j,rank:Math.abs(r-l)+(l<r?0:4)+(['=','≈','≡'].includes(lead.textContent)?0:lead.textContent==='×'?40:14)})
  }
  options.sort((a,b)=>a.rank-b.rank)
  if(!options.length)return
  let j=options[0].j
  el.replaceChildren(pieces(m,a.slice(0,j)),pieces(m,a.slice(j)))
  el.classList.add('eqLines')
 }
 function fit(items){
  for(let el of items){
   if(el.classList.contains('eqLines')){el.classList.remove('eqLines');el.replaceChildren(origin.get(el))}
  }
  // 只处理已排进版面的式子，关着的推导待展开时再算。
  let need=items.filter(e=>e.clientWidth&&e.scrollWidth>e.clientWidth+1)
  for(const e of need)split(e)
 }
 // 可见节才测子节点，避免初始化和切屏时反复强制布局数百张图。
 const articles=[...document.querySelectorAll('main>article')]
 const groups=new Map(articles.map(a=>[a,[]])),always=[]
 for(const e of all)(groups.get(e.closest('article'))||always).push(e)
 const active=new Set(),measured=new WeakMap()
 window.fitArticle=(a,force=false)=>{
  if(!groups.has(a)||!force&&measured.get(a)===a.clientWidth)return
  measured.set(a,a.clientWidth)
  for(const f of a.querySelectorAll('figure[data-fig]'))window.fitGraph(f)
  fit(groups.get(a))
 }
 const refresh=()=>{
  if(!window.IntersectionObserver||document.documentElement.classList.contains('readingAll'))return fit(all)
  fit(always)
  active.forEach(a=>window.fitArticle(a))
 }
 if(window.IntersectionObserver){
  const io=new IntersectionObserver(rows=>{
   for(const {target,isIntersecting} of rows){
    if(isIntersecting){active.add(target);window.fitArticle(target)}
    else active.delete(target)
   }
  },{rootMargin:'70% 0px'})
  for(const a of articles){
   io.observe(a)
   a.addEventListener('contentvisibilityautostatechange',e=>{if(!e.skipped)window.fitArticle(a)})
  }
 }
 window.addEventListener('resize',refresh)
 for(let box of document.querySelectorAll('details.extend'))box.addEventListener('toggle',()=>{if(box.open)fit(all.filter(e=>box.contains(e)))})
 window.layoutFormulas=()=>fit(all)
 document.fonts.ready.then(()=>{refresh();active.forEach(a=>window.fitArticle(a,true))});refresh()
})()
