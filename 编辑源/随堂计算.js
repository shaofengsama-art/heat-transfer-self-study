// 与正文同符号，温度差以 K 计，绝对温度以 K 计。无需联网与外部库。
const HeatTools=(()=>{
 const {PI,sin,cos,exp,min,max,abs,expm1}=Math
 const sigma=5.670374419e-8,c2=6.62607015e-34*299792458/1.380649e-23*1e6
 const valid=(ok,text)=>{if(!ok)throw new RangeError(text)}
 function root(low,high,fn){
  for(let i=0;i<72;i++){
   const t=(low+high)/2
   if(fn(t)>0)high=t;else low=t
  }
  return (low+high)/2
 }
 // x=c₂/(λT)。小 x 积分用展开，大 x 累加指数尾项，避免直接对超大数求指数。
 function black(u){
  valid(Number.isFinite(u)&&u>=0,'波长与温度的乘积应为非负有限数。')
  if(!u)return 0
  const x=c2/u,f=15/PI**4
  if(x>=746)return 0
  if(x<.25){
   const y=x*x
   return 1-f*x**3*(1/3-x/8+y*(1/60+y*(-1/5040+y*(1/272160+y*(-1/13305600+y/622702080)))))
  }
  let total=0
  for(let k=1;k<400;k++){
   const z=k*x,v=exp(-z)*(6+z*(6+z*(3+z)))/k**4
   total+=v
   if(v<1e-17*total)break
  }
  return min(1,f*total)
 }
 function band({t,lo,hi}){
  valid(t>0,'黑体温度用 K，须大于零。')
  valid(lo>=0&&hi>lo,'波长从短到长填写，起点可取零。')
  const f1=black(lo*t),f2=black(hi*t),x=c2/(hi*t),dx=lo>0?x*((hi-lo)/lo):Infinity
  let part=f2-f1
  // 极窄波段直接积被积函数，避免两次累计值非常接近时相减丢失有效位。
  if(dx<1&&Number.isFinite(x)&&x<710){
   let v=0
   for(let i=0;i<=128;i++){
    const z=x+dx*i/128
    v+=(i===0||i===128?1:i%2?4:2)*(z===0?0:z**3/expm1(z))
   }
   part=v*dx/(3*128)*15/PI**4
  }
  return {f1,f2,part,power:part*sigma*t**4}
 }
 // 两大漫灰板，单片等温无源屏允许两面发射率不同。被保护板可定温或以对流散热。
 function screen({hot,cold,e1,e2,left,right,free,h}){
  valid(cold>0&&hot>cold,'用 K 输入。热板须高于冷板或空气温度。')
  valid([e1,e2,left,right].every(e=>e>0&&e<=1),'发射率应大于 0 且不超过 1。')
  valid(!free||h>0,'空气侧换热系数须为正。')
  const a=1/e1+1/left-1,b=1/right+1/e2-1,orig=1/e1+1/e2-1
  const flux=(r,t)=>sigma*(hot-t)*(hot+t)*(hot*hot+t*t)/r
  const wall=r=>free?root(cold,hot,t=>h*(t-cold)-flux(r,t)):cold
  const bare=wall(orig),shielded=wall(a+b)
  const q0=flux(orig,bare),q=flux(a+b,shielded)
  valid(q0>0&&Number.isFinite(q0),'热流过小或过大，请检查单位。')
  const ts=((b*hot**4+a*shielded**4)/(a+b))**.25
  return {bare,shielded,drop:bare-shielded,q0,q,ts,cut:1-q/q0}
 }
 // 两侧均单相或一侧完全等温。以 kW 与 kW/K 配套。
 function heat({mode,m,phase,th,tc,oh,oc,ch,cc,ua,target}){
  valid(tc>=-273.15&&th>tc,'热侧入口应高于冷侧入口，温度不得低于绝对零度。')
  valid([0,1,2].includes(mode)&&[0,1,2].includes(phase),'请核对工况。')
  const d=th-tc
  if(phase===1)ch=Infinity
  if(phase===2)cc=Infinity
  if(mode===1){
   if(phase===1)oh=th
   if(phase===2)oc=tc
   valid((phase===1||oh<th&&oh>tc)&&(phase===2||oc>tc&&oc<th),'单相出口温度须在两个入口温度之间。')
   if(!phase)ch=cc*(oc-tc)/(th-oh)
  }
  valid(ch>0&&cc>0,'参与显热交换的热容量流率须为正。')
  const cm=min(ch,cc),cr=cm/max(ch,cc),limit=HX.top(m,cr)
  let e,n
  if(mode===0){
   valid(ua>0,'总热导 kA 须为正。')
   n=ua/cm;e=HX.eff(m,n,cr)
  }else{
   e=mode===1?max(th-oh,oc-tc)/d:target
   valid(e>0&&e<limit,'该流路要求效能大于 0 且低于 '+limit.toPrecision(6)+'。请核对端温或降低目标。')
   n=HX.inv(m,e,cr);ua=cm*n
  }
  const q=e*cm*d
  valid(e>0&&e<limit&&n>0&&Number.isFinite(ua),'过于接近效能上限或零负荷，请核对单位和输入。')
  oh=th-q/ch;oc=tc+q/cc
  const a=m===5?d:th-oc,b=m===5?oh-oc:oh-tc
  const lm=HX.lm(a,b)
  let f=(m===0||m===5||!cr)?1:q/ua/lm
  if(m===4&&cr)f=HX.f((oc-tc)/d,(th-oh)/(oc-tc))
  valid(abs(ua*f*lm-q)<2e-7*q,'过于接近温差极限，请核对单位或降低目标。')
  return {oh,oc,q,ua,cm,cr,e,limit,n,a,b,lm,f,mean:f*lm}
 }
 function J(j,z){
  let term=j?z/2:1,sum=term
  for(let k=1;k<=28;k++){term*=-z*z/(4*k*(k+j));sum+=term}
  return sum
 }
 function first(g,B){
  const beta=root(0,[PI/2,2.404825557695773,PI][g],x=>[
    x*sin(x)-B*cos(x),x*J(1,x)-B*J(0,x),(1-B)*sin(x)-x*cos(x)
  ][g])
  const z=beta,x=sin(z),y=cos(z),j0=J(0,z),j1=J(1,z)
  const coef=[4*x/(2*z+sin(2*z)),2*j1/(z*(j0*j0+j1*j1)),4*(x-z*y)/(2*z-sin(2*z))][g]
  return {beta,coef,surf:[y,j0,x/z][g],avg:[x/z,2*j1/z,3*(x-z*y)/z**3][g]}
 }
 function transient({g,h,k,L,L2,a,time,initial,air}){
  valid(initial>=-273.15&&air>=-273.15,'温度不得低于绝对零度。')
  valid(h>0&&a>0&&k>0&&L>0&&(g!==3||L2>0),'换热系数、热扩散率、导热系数和长度须为正。')
  valid(time>=0,'经过时间不能为负。')
  function component(geom,len){
   const bi=h*len/k,fo=a*time/(len*len),lc=len/(geom+1)
   const row={bi,fo,lc,bic:h*lc/k}
   valid([bi,fo,lc,row.bic].every(Number.isFinite)&&bi>0,'数值超出计算范围，请用国际单位。')
   if(time===0||initial===air)return {...row,method:0,uc:1,us:1,um:1}
   if(bi<=.1+1e-14){
    const t0=k*lc/(a*h),u=exp(-time/t0)
    return {...row,method:1,t0,uc:u,um:u,us:u}
   }
   if(fo<=.2+1e-14)return {...row,method:3}
   const {beta,coef,surf,avg}=first(geom,bi),u=coef*exp(-beta*beta*fo)
   if(u>1||surf<0)return {...row,method:3}
   return {...row,method:2,beta,coef,uc:u,us:u*surf,um:u*avg}
  }
  const parts=g===3?[component(1,L),component(0,L2)]:[component(g,L)]
  if(parts.some(d=>d.method===3))return {parts}
  const prod=key=>parts.reduce((v,p)=>v*p[key],1),temp=u=>air+(initial-air)*u
  return {parts,center:temp(prod('uc')),mean:temp(prod('um')),surface:temp(prod('us')),ratio:prod('uc')}
 }
 return {band,black,screen,heat,first,transient}
})()
