// §10.3 在同一根竖线上读两种温度。只读取本机 MATLAB 逐截面的解。
// §12.2 先交换材料，再查该排法 384 个格心的计算结果。热源与设计材料独立。
;(()=>{
 const [,points,data]=apparatus
 const fmt=x=>Number(x).toFixed(2)
 const colors={hot:'#a53816',cold:'#155e92'}
 function sensor(panel){
  const d=data.exchanger,top=panel.querySelector('.apparatus')
  const box=document.createElement('details')
  box.className='web explore sampleLine';box.id='read-hx'
  box.innerHTML='<summary>同一截面的两侧温度</summary>'+
   '<div class="station"><label for="hx-distance">沿热流体方向</label><strong></strong></div>'+
   '<input id="hx-distance" type="range" min="0" step="1" max="100" value="50">'+
   '<div class="thermopair" aria-live="polite" aria-atomic="true"></div>'+
   '<div class="sensorNote">竖线连接同一截面的两侧混合温度。</div>'
  top.after(box)
  const ctrl=box.querySelector('input'),name=box.querySelector('strong'),out=box.querySelector('.thermopair')
  const line=(svg,j,a,b)=>{
   const slim=!!svg.closest('.slim')
   const x=slim?121+614*d.s[j]:104+610*d.s[j]
   const y=t=>slim?738-2.77*(t-20):636-1.91*(t-20)
   // 顺流末端两侧温差很小，此处保留原比例，端点短横线代替重叠的大圆点。
   const size=slim?5.6:3.1,Y1=y(a),Y2=y(b)
   let g=svg.querySelector('.hxCursor')
   if(!g){
    g=document.createElementNS('http://www.w3.org/2000/svg','g')
    g.setAttribute('class','hxCursor');g.setAttribute('aria-hidden','true');svg.append(g)
   }
   g.dataset.index=j
   const w=slim?17:10,thin=Math.min(size,(Y2-Y1)*.58)
   g.innerHTML='<path stroke="#122b31" stroke-width="'+size+'" stroke-dasharray="6 4" opacity=".6" d="M'+x+' '+y(100)+' V'+y(20)+'"/>'+
    '<path stroke="#102c34" stroke-width="'+size+'" d="M'+x+' '+Y1+' V'+Y2+'"/>'+
    [[Y1,colors.hot],[Y2,colors.cold]].map(([v,c])=>'<path stroke="'+c+'" stroke-width="'+thin+'" d="M'+(x-w)+' '+v+' h'+(2*w)+'"/>').join('')
   // 冷侧两支管轴线之间按等周长换热段示意。正交相机下用相同面积比例，
   // 在 Blender 的两对投影锚点间插值。圆点只标明所读截面与流体一侧。
   const pt=points.exchanger,left=pt['turn-1'],right=pt.turn1
   const s=d.s[j],cx=left[0]+s*(right[0]-left[0])
   const cy=left[1]+s*(right[1]-left[1])-(slim?0:12)
   const hy=pt.tube[1]+cy-(left[1]+right[1])/2
   const r=slim?11:8,t=slim?5:4
   g.innerHTML+='<path d="M'+cx+' '+(cy-17)+' V'+(hy+19)+'" stroke="white" stroke-width="'+(t+5)+'"/>'+
    '<path d="M'+cx+' '+(cy-17)+' V'+(hy+19)+'" stroke="#123b40" stroke-width="'+t+'"/>'+
    [[cy,colors.cold],[hy,colors.hot]].map(([v,c])=>'<circle cx="'+cx+'" cy="'+v+'" r="'+r+'" fill="'+c+'" stroke="white" stroke-width="3.2"/>').join('')
  }
  function show(){
   const j=+ctrl.value,r=d.run[+panel.dataset.state],h=r.hot[j],c=r.cold[j]
   name.textContent=(j===0?'热入口端':j===100?'热出口端':'累计面积')+' '+j+'%'
   const split=j===0||j===100,side=j===0?'入口':'出口'
   const vals=[[split?'热'+side:'热侧',fmt(h)+' °C'],[split?'冷'+(r.sign===1?side:(j===0?'出口':'入口')):'冷侧',fmt(c)+' °C'],['当地温差',fmt(h-c)+' K']]
   out.innerHTML=vals.map(([a,b])=>'<div>'+a+'<strong>'+b+'</strong></div>').join('')
   ctrl.setAttribute('aria-valuetext',j+'%，'+vals.map(p=>p.join(' ')).join('，'))
   for(const svg of top.querySelectorAll('svg')){
    if(box.open)line(svg,j,h,c)
    else svg.querySelector('.hxCursor')?.remove()
   }
  }
  box.ontoggle=show;ctrl.oninput=show
  panel.addEventListener('devicechange',e=>{if(e.detail.reset)ctrl.value='50';show()})
  show()
 }
 function place(panel){
  const d=data.layout,ix=d.n.indexOf(8),designs=new Map(d.design.map(e=>[e.name,e]))
  const A=d.design[d.A[ix]-1],B=d.design[d.B[ix]-1],power=d.power.flat()
  const location=['左上','上中','右上','左下','下中','右下']
  const box=document.createElement('details')
  box.id='swap-layout';box.className='web explore placeBoard'
  box.innerHTML='<summary>散热板的材料换位实验</summary>'+
   '<div class="boardIntro">左端恒温 20 °C，其余面绝热。保持两处热源，让峰值不超过 40 °C。</div>'+
   '<div class="swapHint" role="status"></div>'+
   '<div class="boardPair"><div><div class="boardLabel">材料与固定发热功率</div><div class="boardCells"></div></div>'+
   '<div><div class="boardLabel">各块最高温度 / °C</div><div class="boardMax"></div></div></div>'+
   '<div class="swapResult" role="status" aria-atomic="true"></div>'+
   '<div class="swapActions"><button type="button">撤回</button><button type="button">复原</button><span></span></div>'+
   '<div class="boardNote"><span>1 高导热，0 低导热。粗框标峰值。</span><span>每块 <span class="measureword">8 × 8 格</span>，<span class="measureword">MATLAB 模拟。</span></span></div>'
  panel.querySelector('.trylab').after(box)
  const cells=box.querySelector('.boardCells'),meters=box.querySelector('.boardMax'),hint=box.querySelector('.swapHint'),out=box.querySelector('.swapResult')
  const [undo,reset]=box.querySelectorAll('.swapActions button'),count=box.querySelector('.swapActions span')
  let now=A,stack=[],chosen=-1,visited=new Set()
  const keys=[],read=[]
  for(let i=0;i<6;i++){
   let b=document.createElement('button'),val=document.createElement('span')
   b.type='button';b.dataset.cell=i;b.onclick=()=>pick(i)
   cells.append(b);meters.append(val);keys.push(b);read.push(val)
  }
  function selection(){
   keys.forEach((b,i)=>b.setAttribute('aria-pressed',chosen===i?'true':'false'))
   hint.textContent=chosen<0?'依次点一块高导热和一块低导热材料。':'已选'+location[chosen]+'，再点一块'+(now.high.flat()[chosen]?'低':'高')+'导热材料。'
  }
  function redraw(){
   visited.add(now.name);box.dataset.pattern=now.name
   const code=now===A?'<strong class="choiceA">● A</strong> ':now===B?'<strong class="choiceB">■ B</strong> ':''
   const hi=now.high.flat(),peak=now.peak[ix],mean=now.mean[ix]
   for(let i=0;i<6;i++){
    const a=Math.floor(i/3)*8,b=i%3*8
    const maximum=Math.max(...now.temp.slice(a,a+8).flatMap(row=>row.slice(b,b+8)))
    let mat=hi[i]?'高导热':'低导热',source=power[i]?power[i].toFixed(2)+' W':'0 W'
    keys[i].innerHTML=mat+'<span>'+source+'</span>'
    keys[i].className=hi[i]?'goodK':'poorK'
    keys[i].setAttribute('aria-label',location[i]+'，'+mat+'，发热 '+source+'，最高温 '+fmt(maximum)+' °C')
    read[i].textContent=fmt(maximum);read[i].className=Math.abs(maximum-peak)<1e-7?'hotCell':''
   }
   out.innerHTML='<div>'+code+'<strong>'+now.name+'</strong>　'+(peak>40?'超温':'合格')+'</div>'+
    '<span>平均 '+fmt(mean)+' °C</span><span>峰值 '+fmt(peak)+' °C</span>'
   count.textContent='已试 '+visited.size+' / '+designs.size+' 种'
   undo.disabled=!stack.length&&chosen<0
   selection()
  }
  function pick(i){
   if(chosen===i){chosen=-1;selection();undo.disabled=!stack.length;return}
   if(chosen<0||now.high.flat()[chosen]===now.high.flat()[i]){
    chosen=i;selection();undo.disabled=false;return
   }
   let m=now.high.flat();[m[chosen],m[i]]=[m[i],m[chosen]]
   const next=designs.get(m.slice(0,3).join('')+'/'+m.slice(3).join(''))
   if(!next)throw Error('缺少散热板排法')
   stack.push(now);now=next;chosen=-1;redraw()
  }
  undo.onclick=()=>{if(chosen<0&&stack.length)now=stack.pop();chosen=-1;redraw()}
  reset.onclick=()=>{now=A;chosen=-1;stack=[];visited.clear();redraw()}
  redraw()
 }
 const hx=document.getElementById('lab-exchanger'),plate=document.getElementById('lab-layout')
 if(hx)sensor(hx)
 if(plate)place(plate)
 function move(){
  if(!['#read-hx','#swap-layout'].includes(location.hash))return
  const el=document.getElementById(location.hash.slice(1))
  if(!el)return
  el.open=true
  requestAnimationFrame(()=>{el.scrollIntoView({block:el.id==='read-hx'?'center':'start',behavior:'instant'})})
 }
 window.addEventListener('hashchange',move);window.addEventListener('load',move)
})()

