 // 排片.cjs 注入 labSeries 的作用域，每次只传入当前工况、标注锚点与真实渲染。
 function screenDemo(t){
  if(t>=5&&t<8){
   photo('motion'+Math.round(Math.min(72,(t-5)*24)))
   return [['屏材料','不透明'],['两面发射率','0.10',teal],['热流读数','待稳态']]
  }
  if(t<18||t>=30&&t<36){
   let k=t<6?'noscreen':'shield',b=t>=8,e=t>=30?0:3
   photo(k)
   tag('500 K',at('temp-1',k),139,438,red)
   tag('300 K',at('temp1',k),843,457,blue)
   let a=at('gap-1'),z=at('gap1'),p=at('mid')
   if(b){
    label('屏',500,159,teal)
    arrow(...a,p[0]-26,p[1],red,9);arrow(570,p[1]+10,...z,red,9)
    return [['两面发射率',neat(d.em[e]),teal],['稳态屏温',f(d.Ts[e],1)+' K'],['净传热占比',f(d.ratio[e]*100,0)+'%',red]]
   }
   arrow(...a,...z,red,9);label('净辐射',486,162,red)
   return [['板间','真空'],['范围','0.25 m²'],['净传热',f(d.area*d.q0)+' W',red]]
  }
  if(t<30){
   let u=t<24,scale=u?1:d.area,z=u?' W/m²':' W',a=d.q0*scale,b=d.q[3]*scale
   bars(['无屏','有屏'],[a,b],a,red,u?'净热流密度 / (W/m²)':'同一面积的净功率 / W',1)
   return [['无屏',f(a)+z],['发射率 0.10',f(b)+z,red],['降幅','95%',teal]]
  }
  let v=pct(t,36,41)*4,i=4-v,u=sample(d.em,i),q=sample(d.q,i)
  const {X,Y,b}=axis(0,1,0,1.6,[0,.5,1],[0,.8,1.6],'屏两面的共同发射率','净热流密度 / (kW/m²)')
  stroke(d.em.map((e,k)=>[X(e),Y(d.q[k]/1000)]),teal,7)
  line(X(u),Y(q/1000),X(u),b,red,4,[8,7]);dot(X(u),Y(q/1000),red)
  return [['发射率',f(u,3)],['热流密度',f(q/1000,3)+' kW/m²',red],['屏温',f(d.Ts[0],1)+' K',teal]]
 }
 function exchangerDemo(t){
  let i=t<20?0:t<46?1:2,c=d.run[i],parallel=i===0
  if(t<12||t>=20&&t<26||t>=46&&t<51){
   photo()
   let h0=at('h-1'),h1=at('h1'),c0=at('c-1'),c1=at('c1'),p=at('turn-1'),r=at('turn1')
   arrow(...h0,...h1,red,10)
   let inside=parallel?c0:c1,begin=parallel?p:r,end=parallel?r:p,outside=parallel?c1:c0
   arrow(...inside,...begin,blue,9);arrow(...begin,...end,blue,9);arrow(...end,...outside,blue,9)
   label(parallel?'冷入':'冷出',c0[0],59,blue);label(parallel?'冷出':'冷入',c1[0],59,blue)
   tag('热入',h0,132,446,red);tag('热出',h1,859,473,red)
   if(t<6)return [['热入口','100 °C',red],['冷入口','20 °C',blue],['总热导','2.5 kW/K']]
   return [['热出口',f(c.hotOut)+' °C',red],['冷出口',f(c.coldOut)+' °C',blue],['传热功率',f(c.power)+' kW',teal]]
  }
  if(t<40){
   let x=t<20?pct(t,12,19):t<34?pct(t,26,33):.5
   let {X,Y,b}=axis(0,100,20,100,[0,50,100],[20,60,100],'沿热侧累计面积 / %','温度 / °C')
   stroke(d.s.map((v,k)=>[X(100*v),Y(c.hot[k])]),red,7)
   stroke(d.s.map((v,k)=>[X(100*v),Y(c.cold[k])]),blue,7,[18,12])
   let h=sample(c.hot,100*x),v=sample(c.cold,100*x)
   line(X(100*x),Y(h),X(100*x),b,teal,4,[8,7])
   dot(X(100*x),Y(v),blue,12,true);dot(X(100*x),Y(h),red,11)
   arrow(565,49,689,49,red);txt('热',517,49,red)
   arrow(parallel?807:939,49,parallel?939:807,49,blue);txt('冷',763,49,blue)
   return [['实线热侧',f(h)+' °C',red],['虚线冷侧',f(v)+' °C',blue],['当地温差',f(h-v)+' K',teal]]
  }
  if(t<46){
   bars(['顺流','逆流'],[d.run[0].power,c.power],80,teal,'传热功率 / kW',1)
   return [['总热导','2.5 kW/K'],['顺流',f(d.run[0].power)+' kW'],['逆流',f(c.power)+' kW',teal]]
  }
  bars(['热侧放热','冷侧吸热'],[d.Ch*(d.hotIn-c.hotOut),d.Cc*(c.coldOut-d.coldIn)],80,teal,'积垢后 · 两侧功率 / kW')
  return [['热侧降温',f(d.hotIn-c.hotOut,3)+' K',red],['冷侧升温',f(c.coldOut-d.coldIn,3)+' K',blue],['传热功率',f(c.power)+' kW',teal]]
 }
 function diffusionDemo(t){
  if(t<12){
   photo()
   arrow(...at('in'),...at('out'),blue,8)
   arrow(371,316,371,154,teal,9)
   if(t<6){
    tag('补液',at('supply'),153,303,blue)
    tag('补热',at('base'),653,499,red)
    tag('气膜',at('rim1'),681,221,teal)
    return [['液位','固定'],['温度','固定'],['气膜厚度','10 mm',teal]]
   }
   label('A',248,231,teal)
   tag('膜顶',at('p2'),763,133,blue)
   tag('液面',at('p0'),759,339,teal)
   return [['膜顶占比','10%',blue],['液面占比','30%',teal],['B 总通量','零']]
  }
  if(t<20){
   let h=pct(t,12,19)*10
   const {X,Y,b,l}=axis(0,10,10,30,[0,5,10],[10,20,30],'距液面的高度 / mm','A 摩尔分数 / %')
   stroke(d.z.map((a,j)=>[X(10*a),Y(100*d.y[j])]),teal,8)
   let v=100*sample(d.y,h*10)
   line(X(h),Y(v),X(h),b,blue,4,[10,7]);line(l,Y(v),X(h),Y(v),blue,4,[10,7]);dot(X(h),Y(v),red)
   return [['高度',f(h)+' mm'],['A 摩尔分数',f(v)+'%',teal],['B 摩尔分数',f(100-v)+'%',blue]]
  }
  if(t<42){
   let B=t>=27&&t<34,n=t>=34?pct(t,34,40)*100:50
   let j=1000*sample(B?d.JB:d.JA,n),v=1000*sample(B?d.Badv:d.Aadv,n)
   txt((B?'B':'A')+' 的通量 / [mmol/(m²·s)]',500,51,ink,46)
   line(113,311,900,311,grid,4,[10,9])
   for(let [h,value,color,s] of [[234,j,teal,'扩散'],[763,v,blue,'整体运动']]){
    arrow(h,311,h,311-value*9.6,color,15)
    txt(s,h,504,color,51)
   }
   txt('向上为正',497,222,ink,52)
   return [['高度',f(n/10,1)+' mm'],['扩散项',f(j,3).replace('-','−'),teal],['整体项',f(v,3),blue]]
  }
  bars(['反向','B 停滞'],[d.counter*1000,d.N*1000],22,teal,'A 总通量 / [mmol/(m²·s)]',1)
  return [['等摩尔反向',f(d.counter*1000,3)],['B 停滞',f(d.N*1000,3),teal],['增幅',f(100*(d.N/d.counter-1))+'%',red]]
 }
 function thermalColor(v){
  const pal=[[29,92,142],[56,150,175],[147,202,191],[243,218,142],[231,127,67],[158,45,22]]
  let z=Math.max(0,Math.min((v-20)/5,5)),i=Math.min(4,Math.floor(z))
  return 'rgb('+pal[i].map((a,j)=>Math.round(a*(1+i-z)+pal[i+1][j]*(z-i))).join(',')+')'
 }
 function layoutDemo(t){
  if(t>=18&&t<22){
   photo('motion'+Math.round(Math.min(96,(t-18)*24)))
   return [['上中发热','0.60 W',red],['右下发热','0.40 W',red],['材料用量','不变']]
  }
  const a=d.design[d.A[0]-1],b=d.design[d.B[0]-1],k=t>=22&&t<32?'layoutb':'layout',z=k==='layout'?a:b
  if(t<12||t>=22&&t<26){
   photo(k)
   if(t>0&&t>=6)label(z===a?'A':'B',854,52,z===a?red:teal)
   tag('20 °C',at('sink',k),135,72,blue)
   label('0.6 W',...at('c1',k),red);label('0.4 W',...at('c5',k),red)
   return t<6?[['左端','恒温',blue],['其余表面','绝热'],['总发热','1 W',red]]:[['铜色','高导热'],['浅色','低导热'],['高导热','4 格',teal]]
  }
  if(t<32){
   let x=131,y=29,w=675,h=450
   for(let j=0;j<16;j++)for(let i=0;i<24;i++)box(x+i*w/24,y+j*h/16,w/24+1,h/16+1,thermalColor(z.temp[j][i]))
   line(x-8,y,x-8,y+h,blue,17)
   for(let i=1;i<3;i++)line(x+i*w/3,y,x+i*w/3,y+h,white,5,[10,7])
   line(x,y+h/2,x+w,y+h/2,white,5,[10,7])
   const [r,c]=z.peakCell,u=x+(c-.5)*w/24,v=y+(r-.5)*h/16
   g.beginPath();g.arc(u,v,18,0,2*Math.PI);g.lineWidth=11;g.strokeStyle=white;g.stroke();g.lineWidth=6;g.strokeStyle='#102535';g.stroke()
   for(let j=0;j<101;j++)box(843,80+j*3.42,58,4.5,thermalColor(45-.25*j))
   txt('45',872,44);txt('20',872,463)
   txt('温度 / °C',499,526,ink,51)
   return [['平均',f(z.mean[3])+' °C',teal],['峰值',f(z.peak[3])+' °C',red],['排热功率','1 W',blue]]
  }
  if(t<45){
   let zoom=t>=38,{X,Y,l,r}=zoom?axis(28,33,34,50,[28,30,33],[35,40,45,50],'平均温度 / °C','峰值温度 / °C'):axis(25,65,30,80,[25,45,65],[30,55,80],'平均温度 / °C','峰值温度 / °C')
   if(zoom){line(l,Y(40),r,Y(40),blue,5,[15,12]);txt('局部放大',759,46,blue,49)}
   for(let j=0;j<Math.min(15,Math.floor(pct(t,32,35.8)*15)+1);j++){
    let e=d.design[j],x=e.mean[3],y=e.peak[3]
    if(zoom&&x>33)continue
    if(e!==a&&e!==b)dot(X(x),Y(y),ink,10)
   }
   for(let [e,ch,col] of [[a,'A',red],[b,'B',teal]]){
    const x=X(e.mean[3]),y=Y(e.peak[3]);dot(x,y,col,13,e===b)
    txt(ch,e===a?x+(zoom?26:-10):x+44,y-(e===a?(zoom?36:80):0),col,54)
   }
   return zoom?[['温度上限','40 °C',blue],['A 超温',f(a.peak[3])+' °C',red],['B 合格',f(b.peak[3])+' °C',teal]]:[['排法','15 种'],['平均最低','方案 A',red],['峰值最低','方案 B',teal]]
  }
  const {X,Y}=axis(0,5,34,46,[0,1,2,3,4,5],[34,40,46],'加密次数 · 每次边长折半','两方案的峰值温度 / °C')
  for(let e of [a,b]){
   const path=e.peak.map((v,j)=>[X(j),Y(v)]),col=e===a?red:teal
   stroke(path,col,6,e===a?[]:[14,12])
   for(let p of path)dot(...p,col,10,e===b)
  }
  return [['每块细分','32 × 32'],['A 实线',f(a.peak[5])+' °C',red],['B 虚线',f(b.peak[5])+' °C',teal]]
 }
