/* §4.5 一维周期网格。环上每格 1 cm，热扩散率 10⁻⁵ m²/s。
   显式只读旧层，全隐式联立求解。参照保持相同空间离散，仅把时间积分做精确。 */
;(()=>{
 const N=12, modes=[.25,.50,.60], profiles=['wave','spot']
 const mesh=fn=>Array.from({length:N},(_,i)=>fn(i))
 const wrap=i=>(i+N)%N
 function implicit(u,f){
  // 周期闭合，第一行与最后一行仍相邻。小矩阵按行消去。
  const a=mesh(i=>[...mesh(j=>i===j?1+2*f:(j===wrap(i-1)||j===wrap(i+1))?-f:0),u[i]])
  for(let i=0;i<N;i++)for(let j=i+1;j<N;j++){
   const scale=a[j][i]/a[i][i]
   for(let k=i;k<=N;k++)a[j][k]-=scale*a[i][k]
  }
  const b=mesh(i=>a[i][N])
  for(let j=N-1;j>=0;j--){
   for(let k=j+1;k<N;k++)b[j]-=a[j][k]*b[k]
   b[j]/=a[j][j]
  }
  return b
 }
 function solve(f,profile){
  if(!modes.includes(f)||!profiles.includes(profile))throw RangeError('请选择给定工况')
  const initial=mesh(i=>profile==='wave'?(i%2?-1:1):Number(i===0))
  // 两种初值关于 0 号点偶对称。离散傅里叶展开的正弦系数为零。
  const basis=mesh(k=>mesh(i=>Math.cos(2*Math.PI*k*i/N)))
  const c=mesh(k=>initial.reduce((s,u,i)=>s+u*basis[k][i],0)/N)
  let e=initial.slice(),b=initial.slice(),states=[]
  for(let n=0;n<=Math.round(6/f);n++){
   const amp=c.map((v,k)=>v*Math.exp(-4*n*f*Math.sin(Math.PI*k/N)**2))
   const ref=mesh(i=>amp.reduce((s,x,k)=>s+basis[k][i]*x,0))
   const T=z=>z.map(u=>50+u)
   states.push({n,t:n*10*f,explicit:T(e),implicit:T(b),exact:T(ref)})
   e=mesh(i=>f*e[wrap(i-1)]+(1-2*f)*e[i]+f*e[wrap(i+1)])
   b=implicit(b,f)
  }
  return states
 }
 if(typeof document==='undefined'){module.exports=solve;return}
 const root=document.getElementById('evolution')
 if(!root)return
 const get=q=>root.querySelector(q),slider=get('input'),go=get('[data-a="play"]')
 const t=get('[data-clock]'),info=get('[data-note]'),board=get('svg')
 const colors=['#a33815','#00645b','#273e5f']
 let F=.6,profile='wave',states=[],n=0,timer=0
 const series=['explicit','implicit','exact'],legend=['显式','全隐式','时间精确']
 function paint(){
  let row=states[n],frame=series.map(s=>[...row[s],row[s][0]])
  const scale=Math.max(1,2**Math.ceil(Math.log2(Math.max(...frame.flat().map(v=>Math.abs(v-50))))))
  // 水平格线标在 50 和 50±scale。刻度用外部 HTML 正常字号呈现。
  const h=224,X=i=>12+i*48,Y=v=>h/2-(v-50)*90/scale
  get('[data-high]').textContent=50+scale
  get('[data-low]').textContent=50-scale
  let lines='<rect x="12" y="'+Y(51)+'" width="576" height="'+(Y(49)-Y(51))+'" fill="#e3eee6"/>'
  for(let j of [0,3,6,9,12])lines+='<path d="M'+X(j)+' 22V202" stroke="#b2c5c0" vector-effect="non-scaling-stroke"/>'
  for(let j of [22,112,202])lines+='<path d="M12 '+j+'H588" stroke="'+(j===112?'#62817b':'#a1bab4')+'" vector-effect="non-scaling-stroke"/>'
  frame.forEach((vals,j)=>{
   const path=vals.map((v,i)=>X(i)+','+Y(v).toFixed(5)).join(' ')
   lines+='<polyline data-series="'+series[j]+'" stroke-linejoin="round" points="'+path+'" stroke="'+colors[j]+'" fill="none" stroke-width="'+[3,2.8,2][j]+'" stroke-dasharray="'+['none','10 6','2 5'][j]+'" vector-effect="non-scaling-stroke"/>'
   const a=get('[data-value="'+series[j]+'"]')
   a.textContent=vals[0].toFixed(3)
  })
  board.innerHTML=lines
  board.setAttribute('aria-label','沿环温度，第 '+n+' 步，0 号点'+legend.map((v,k)=>v+frame[k][0].toFixed(3)+' 摄氏度').join('，'))
  slider.value=String(n)
  slider.setAttribute('aria-valuetext','第 '+n+' 步，'+row.t+' 秒')
  t.textContent='第 '+n+' / '+(states.length-1)+' 步　'+row.t+' s'
  get('[data-a="prev"]').disabled=get('[data-a="reset"]').disabled=n===0
  get('[data-a="next"]').disabled=get('[data-a="end"]').disabled=n===states.length-1
  root.dataset.n=String(n)
  root.dataset.scale=String(scale)
  let hint=''
  if(!n)hint=profile==='wave'?'三条线从同一条锯齿出发。下一步，0 号点会比 50 °C 高还是低？':'只有 0 号点升到 51 °C，其余为 50 °C。观察热量怎样向两侧扩散。'
  else if(profile==='wave'){
   if(F===.25)hint='显式一步就把锯齿抹平。比较第 1 步的三个读数，哪条曲线衰减最快？'
   else if(F===.50)hint='显式锯齿每步翻转，振幅始终为 1 K。误差没有放大，却也没像热扩散那样消失。'
   else hint='显式偏差每步乘 −1.4，振幅已达 '+Math.abs(frame[0][0]-50).toFixed(2)+'\u00a0K。全隐式的偏差逐步衰减。'
  }else if(F>.5)hint=n===1?'显式把 0 号点算到了初始最低温以下。继续走几步，观察锯齿是否扩大。':'显式的锯齿正在放大。把 F 改为 0.25，再到 60 s 对照。'
  else if(F===.5)hint='显式本点旧值的权重为零。相邻两组点轮流升降，曲线不够平滑。'
  else hint='热量沿环向两边扩散。对照同一节点的时间精确值，比较两种时间近似。'
  info.textContent=hint
  go.textContent=timer?'暂停':n===states.length-1?'重播':'播放'
 }
 function halt(){
  if(timer)clearInterval(timer)
  timer=0
  go.textContent=n===states.length-1?'重播':'播放'
 }
 function restart(){
  halt();n=0
  states=solve(F,profile);slider.max=states.length-1
  root.querySelectorAll('[data-f]').forEach(btn=>btn.setAttribute('aria-pressed',Number(btn.dataset.f)===F))
  root.querySelectorAll('[data-init]').forEach(btn=>btn.setAttribute('aria-pressed',btn.dataset.init===profile))
  get('[data-dt]').textContent='每步 '+(F*10)+' s'
  paint()
 }
 function move(k){n=Math.max(0,Math.min(k,states.length-1));if(n===states.length-1)halt();paint()}
 root.addEventListener('click',e=>{
  const b=e.target.closest('button');if(!b||b.disabled)return
  if(b.dataset.f||b.dataset.init){
   if(b.dataset.f)F=Number(b.dataset.f)
   else profile=b.dataset.init
   restart();return
  }
  const a=b.dataset.a
  if(a==='play'){
   if(timer){halt();return}
   if(n===states.length-1)n=0
   timer=setInterval(()=>move(n+1),680)
   paint()
  }else{
   halt()
   move({reset:0,next:n+1,prev:n-1,end:states.length-1}[a])
  }
 })
 slider.addEventListener('input',()=>{halt();move(Number(slider.value))})
 document.addEventListener('visibilitychange',()=>{if(document.hidden)halt()})
 window.addEventListener('pagehide',halt)
 if('IntersectionObserver' in window)new IntersectionObserver(es=>{if(!es[0].isIntersecting)halt()}).observe(root)
 restart()
})()
