/* 物理图解宽屏、竖屏共用分镜与计算数据。实物动画帧由 Blender 直接生成。
   读数点和曲线均来自数值文件，无图像扭曲。图形坐标系 1000 × 562.5。 */
async function labSeries(item,d,marks,poses,images,vertical){
 const key=item.key,port=vertical,C=document.createElement('canvas')
 const W=port?1000:1600,H=port?1450:900,unit=port?1.08:1.2
 C.width=Math.round(W*unit);C.height=Math.round(H*unit)
 const g=C.getContext('2d',{alpha:false});g.scale(unit,unit)
 const ink='#143742',red='#a63814',blue='#12598b',teal='#09665b',green='#113c42',grid='#c2d7d5',mist='#eef4f1',tint='#e4eef4',warm='#f8e8d5',white='#ffffff'
 const min=port?59:39,pics={}
 let metrics=[],issues=[],boxes=[],chapter='',time=0,smallest=1000
 async function load(k,s){let im=new Image();im.src=s;await im.decode();pics[k]=im}
 for(let [k,s] of Object.entries(images))await load(k,s)
 const box=(x,y,w,h,c=white,r=0,b=0,t=2)=>{
  g.beginPath();g.roundRect(x,y,w,h,r);g.fillStyle=c;g.fill();if(b){g.strokeStyle=b;g.lineWidth=t;g.stroke()}
 }
 const font=(size,b=570)=>{g.font=b+' '+size+'px "PingFang SC","Helvetica Neue",system-ui';g.textBaseline='middle'}
 const txt=(s,x,y,col=ink,size=40,align='center',limit=W,b=570)=>{
  s=String(s);size=Math.max(min,size);font(size,b)
  let dims=g.measureText(s),w=dims.width
  let X=x-(align==='center'?w/2:align==='right'?w:0),Y=y-.46*size
  let mat=g.getTransform(),left=X+mat.e/unit,top=Y+mat.f/unit
  const a={s,l:left,r:left+w,t:top,b:top+.92*size}
  if(w>limit+1||a.l<-1||a.r>W+1||a.b>H+1||a.t<-1)issues.push(['超宽',time,chapter,s,Math.round(w),Math.round(limit)])
  for(let old of boxes)if(old.l<a.r-4&&old.r>a.l+4&&old.t<a.b-4&&old.b>a.t+4)issues.push(['文字重叠',time,chapter,s,old.s])
  boxes.push(a);smallest=Math.min(smallest,size)
  g.textAlign=align;g.fillStyle=col;g.fillText(s,x,y)
 }
 const stroke=(pts,col=ink,w=4,dash=[])=>{
  g.beginPath();g.moveTo(...pts[0]);for(let pt of pts.slice(1))g.lineTo(...pt)
  g.lineWidth=w;g.strokeStyle=col;g.lineJoin='round';g.lineCap='round';g.setLineDash(dash);g.stroke();g.setLineDash([])
 }
 const line=(a,b,c,e,col=ink,w=4,dash=[])=>stroke([[a,b],[c,e]],col,w,dash)
 const arrow=(a,b,x,y,col=red,w=8)=>{
  let t=Math.atan2(y-b,x-a),u=Math.cos(t),v=Math.sin(t),h=22
  line(a,b,x-12*u,y-12*v,col,w)
  g.beginPath();g.moveTo(x,y);g.lineTo(x-h*u+12*v,y-h*v-12*u);g.lineTo(x-h*u-12*v,y-h*v+12*u);g.closePath();g.fillStyle=col;g.fill()
 }
 const dot=(x,y,col=red,r=13,square=false)=>{
  g.beginPath();if(square)g.rect(x-r,y-r,r*2,r*2);else g.arc(x,y,r,0,2*Math.PI);g.fillStyle=col;g.fill();g.lineWidth=4;g.strokeStyle=white;g.stroke()
 }
 const label=(s,x,y,col=ink,sz=44)=>{
  const size=Math.max(sz,min);font(size,640)
  const w=g.measureText(s).width+36,h=size+24
  if(x-w/2<0||x+w/2>1001||y-h/2<0||y+h/2>564)issues.push(['标签越界',time,s,x,y,w])
  box(x-w/2,y-h/2,w,h,white,12,col,3)
  txt(s,x,y+1,col,size,'center',w-12,640)
 }
 const pt=(v)=>[v[0]*1.25,v[1]*1.25]
 const at=(name,k=key)=>pt(marks[k][name])
 const tag=(s,point,x,y,c=ink,size=44)=>{
  stroke([point,[x,y]],white,12);stroke([point,[x,y]],c,5);dot(...point,c,12);label(s,x,y,c,size)
 }
 const photo=k=>g.drawImage(pics[k||key],0,0,1000,562.5)
 const f=(v,n=2)=>v.toFixed(n),neat=(v,n=2)=>String(+v.toFixed(n))
 const pct=(t,a,b)=>Math.max(0,Math.min(1,(t-a)/(b-a)))
 const sample=(arr,j)=>{let a=Math.floor(j),b=Math.min(arr.length-1,a+1);return arr[a]+(arr[b]-arr[a])*(j-a)}
 function foot(title){
  const col='#fffef8';box(0,port?1150:754,W,port?300:146,green)
  if(port){
   font(Math.max(min,57),620)
   let s=title,cut=-1
   if(g.measureText(s).width>942){
    const br=[...s].map((_,i)=>i).filter(i=>i>0&&i<s.length-1&&!/[，。、？°：]/.test(s[i])&&g.measureText(s.slice(0,i)).width<945&&g.measureText(s.slice(i)).width<945)
    br.sort((i,j)=>Math.abs(s.length/2-i)-Math.abs(s.length/2-j)+6*((s[j-1]=='，')-(s[i-1]=='，')))
    cut=br[0]
    if(!cut)throw Error('字幕过长 '+s)
   }
   if(cut>0){txt(s.slice(0,cut),500,1219,col,57,'center',948,620);txt(s.slice(cut),500,1297,col,57,'center',948,620)}
   else txt(s,500,1255,col,57,'center',948,620)
   txt('MATLAB 计算 · 非实测',500,1396,'#d8eee5',54)
  }else{
   txt(title,800,799,col,46,'center',1510,620)
   txt('Blender 装置示意　·　MATLAB 模型计算　·　非实测',800,865,'#d8eee5',39)
  }
 }
 function start(s){
  box(0,0,W,H,mist);box(0,0,W,port?166:119,green)
  if(port){
   txt(item.title,500,45,white,61,'center',970,640)
   txt('§'+item.sec+'　'+s.part,500,122,'#d0ebe2',54,'center',953,570)
  }else{
   txt('§'+item.sec+'　'+item.title,46,60,white,56,'left',920,650)
   txt(s.part,1548,60,'#d0ebe2',48,'right',530,600)
  }
  g.save();g.translate(port?0:25,port?183:155)
  box(0,0,1000,562.5,white)
 }
 function finish(rows,s){
  g.restore()
  if(rows.length!==3)throw Error('需要三项读数')
  for(let [i,[name,val,col=ink]] of rows.entries()){
   if(port){
    let y=776+i*119
    box(19,y,962,110,white,12)
    txt(name,48,y+55,ink,54,'left',412,560)
    txt(val,951,y+55,col,59,'right',534,680)
   }else{
    let y=154+i*195
    box(1053,y,516,174,white,15)
    txt(name,1311,y+48,ink,40,'center',496,560)
    txt(val,1311,y+119,col,55,'center',495,680)
   }
  }
  foot(s.burn)
 }
 function axis(xmin,xmax,ymin,ymax,xticks,yticks,xname,yname){
  let l=port?154:137,r=933,t=100,b=400
  const X=x=>l+(x-xmin)/(xmax-xmin)*(r-l),Y=y=>b-(y-ymin)/(ymax-ymin)*(b-t)
  txt(yname,48,45,ink,42,'left',910)
  for(let v of yticks){
   line(l,Y(v),r,Y(v),grid,2.5,[9,8]);txt(v,l-(port?24:21),Y(v),ink,40,'right',port?126:112)
  }
  for(let v of xticks){line(X(v),b,X(v),b+9);txt(v,X(v),b+(port?57:49),ink,40,'center',151)}
  line(l,t,l,b);line(l,b,r,b)
  txt(xname,538,526,ink,44)
  return {X,Y,l,t,r,b}
 }
 function bars(names,vals,max,col,unit,hi=-1){
  txt(unit,503,61,ink,44,'center',942,620)
  for(let [i,n] of names.entries()){
   let y=128+i*(376/names.length)
   txt(n,port?254:237,y+44,ink,42,'right',port?247:227)
   box(278,y+12,648,67,mist,5,grid,1)
   if(vals[i])box(278,y+12,648*vals[i]/max,67,hi<0||i===hi?col:'#9ab7b5',5)
  }
 }
 function rowFor(t){return item.frames.findLast(s=>s.t<=t)}
 function frame(t,format='image/jpeg'){
  time=t;issues=[];boxes=[];smallest=1000
  const s=rowFor(t);chapter=s.part
  start(s)
  const rows=render(t)
  finish(rows,s)
  if(issues.length)throw Error(JSON.stringify([key,port,...issues.slice(0,3)]))
  if(format==='check')return [smallest,boxes.length,Math.min(...boxes.map(a=>Math.min(a.l,W-a.r,a.t,H-a.b)))]
  return C.toDataURL(format,.964).split(',')[1]
 }
 /* 新装置 */
 function render(t){
  if(key==='shield')return screenDemo(t)
  if(key==='exchanger')return exchangerDemo(t)
  if(key==='diffusion')return diffusionDemo(t)
  if(key==='layout')return layoutDemo(t)
  if(key==='windplate')return wind(t)
  if(key==='tubebank')return bank(t)
  if(key==='condense')return drop(t)
  if(key==='spectrometer')return spect(t)
  if(key==='wall')return wall(t)
  if(key==='fin')return fin(t)
  if(key==='bath')return bath(t)
  throw Error(key)
 }


 function wind(t){
  if(t<20){
   const i=t<10?0:t<15?1:2
   photo()
   for(let j=0;j<3;j++)tag('ABC'[j],at('p'+j),[314,539,833][j],79,t>=5&&i===j?red:ink,54)
   arrow(181,243,325,253,blue,10)
   label('4 m/s',119,110,blue)
   tag('30 °C',at('surface'),524,501,red)
   if(t<5)return [['来流空气','10 °C',blue],['板温','30 °C',red],['距板均为','1 mm',teal]]
   return [['距前缘',neat(d.x[i]*1000)+' mm'],['空气速度',f(d.flow[i][20])+' m/s',blue],['空气温度',f(d.airT[i][20])+' °C',red]]
  }
  if(t<34){
   let temp=t>=27,dt=t-(temp?27:20),z=dt<2?dt*.5:dt<4.5?1:1+6*pct(dt,4.5,6.7)
   let j=z/.05
   const values=temp?d.airT[1]:d.flow[1],color=temp?red:blue
   let {X,Y,l,r,b}=axis(temp?10:0,temp?30:4,0,7,temp?[10,20,30]:[0,2,4],[0,3,7],temp?'空气温度 / °C':'空气速度 / (m/s)','距板高度 / mm')
   let point=sample(values,j)
   stroke(values.slice(0,141).map((x,i)=>[X(x),Y(i*.05)]),color,7)
   line(l,Y(z),r,Y(z),teal,4,[11,9])
   line(X(point),Y(z),X(point),b,teal,3,[10,10])
   dot(X(point),Y(z),color,15)
   return [['截面 B','150 mm'],['距板高度',f(z,1)+' mm',teal],[temp?'空气温度':'空气速度',f(point)+(temp?' °C':' m/s'),color]]
  }
  let {X,Y,l,r,b}=axis(0,300,0,6,[0,75,150,300],[0,3,6],'距前缘 / mm','99% 边界层厚度 / mm')
  const n=28+(118-28)*pct(t,35.2,39.7),x=sample(d.survey,n)*1000
  line(X(x),100,X(x),b,ink,3,[10,9])
  d.growth.forEach((a,j)=>{
   stroke(a.map((v,h)=>[X(d.survey[h]*1000),Y(v*1000)]),j?blue:red,6,j?[14,10]:[])
   dot(X(x),Y(sample(a,n)*1000),j?blue:red,13,j)
  })
  return [['距前缘',neat(x,0)+' mm'],['热层实线',f(sample(d.growth[0],n)*1000)+' mm',red],['速度层虚线',f(sample(d.growth[1],n)*1000)+' mm',blue]]
 }
 function bank(t){
  const i=t<11?0:t<17?1:2,k=['inlinebank','widebank','tubebank'][i],marksAt=n=>at(n,k)
  if(t<29){
   photo(k)
   const gap=(a,b,col,factor)=>{
    let e=[a[0]+(b[0]-a[0])*factor,a[1]+(b[1]-a[1])*factor]
    stroke([a,e],white,15);stroke([a,e],col,8);dot(...a,col,8);dot(...e,col,8)
   }
   arrow(42,279,marksAt('entry')[0]-12,279,blue,9)
   arrow(marksAt('exit')[0]+7,279,957,279,blue,9)
   let q=pct(t,t<11?5:t<17?11:17,t<11?7:t<17?12.6:18.8)
   if(t>=5)gap(marksAt('cross1'),marksAt('cross-1'),teal,q)
   if(i){
    for(let j of [1,-1])gap(marksAt('diaga'+j),marksAt('diagb'+j),red,pct(t,i===1?12.6:18.8,i===1?14.5:21))
   }
   if(i===0){
    label('顺排',120,63)
    label('3 m/s',126,180,blue)
    if(t>=5)label('直缝',500,481,teal)
   }else{
    label('叉排',120,63)
    label('直缝',153,457,teal)
    label('斜缝 × 2',791,462,red)
    stroke([[217,427],[371,397],[481,281]],teal,4,[10,8])
    stroke([[708,422],[611,382],[564,322]],red,4,[10,8])
   }
   if(t<5)return [['来流','3 m/s',blue],['管外径','20 mm'],['横向节距','40 mm',teal]]
   if(i===0)return [['纵向节距','30 mm'],['直缝净宽','20 mm',teal],['最窄处',f(d.maxU[0])+' m/s',blue]]
   if(t<23)return [['纵向节距',neat(d.S2[i]*1000)+' mm'],['直缝净宽',neat(d.gap*1000)+' mm',teal],['双斜缝合宽',f(2*d.slant[i]*1000)+' mm',red]]
   return [['有效净宽',f(d.free[i]*1000)+' mm',red],['来流','3 m/s',blue],['最窄处',f(d.maxU[i])+' m/s',blue]]
  }
  let free=d.free[2]*1000,slant=d.slant[2]*1000
  if(t<34){
   txt('一个横向节距的流量相同',500,68,ink,50)
   box(74,128,852,81,tint,8)
   txt('3 × 40 = u × 16.57',500,170,blue,59)
   txt('u = 3 × 40 ÷ 16.57',500,297,ink,57)
   line(130,362,870,362,grid,3)
   txt('u ≈ '+f(d.maxU[2])+' m/s',500,453,red,70)
   return [['来流截宽','40 mm',teal],['最小截宽',f(free)+' mm',red],['速度倍率',f(d.maxU[2]/d.U)+' 倍',blue]]
  }
  txt('两条斜缝都在通风',500,66,ink,52)
  const x0=260,x1=740,y=286
  for(let x of [x0,x1]){box(x-147,163,294,209,tint,12,blue,3);arrow(x,133,x,406,blue,10)}
  txt('8.28 mm',x0,475,ink,53);txt('8.28 mm',x1,475,ink,53)
  return [['单条',f(slant)+' mm',ink],['两条合计',f(free)+' mm',teal],['正确速度',f(d.maxU[2])+' m/s',blue]]
 }
 function drop(t){
  if(t<20||t>=34&&t<39){
   let i=t<10?0:t<15?1:2,j=d.ix[i]-1
   photo()
   tag('冷壁',at('metal'),142,205,blue)
   if(t<5){
    label('蒸气',786,91,red,51)
    arrow(463,172,352,172,red,10)
    arrow(505,214,505,353,teal,10)
    label('水膜下流',724,274,teal)
    tag('接水皿',at('pan'),823,483,teal)
    return [['饱和蒸气','100 °C',red],['等温冷壁','98 °C',blue],['板高','20 mm',teal]]
   }
   for(let p=0;p<3;p++){
    let a=at('film'+p),c=p===i?red:ink
    stroke([at('cold'+p),a],c,5);tag('ABC'[p],a,671,[100,220,347][p],c,52)
   }
   if(t>=34){tag('接水皿',at('pan'),820,483,teal);return [['底端流量',f(d.minute[199],3)+' g/min',teal],['整板面积','8 cm²'],['潜热功率',f(d.release[199])+' W',red]]}
   label('距顶 '+neat(d.x[j]*1000,1)+' mm',229,481,teal)
   return [['膜厚',f(d.delta[j]*1e6)+' μm',teal],['热流密度',f(d.q[j]/1000)+' kW/m²',red],['累计流量',f(d.minute[j],3)+' g/min',blue]]
  }
  if(t<34){
   let mass=t>=27,z=pct(t,mass?27.6:20.6,mass?32.2:25.2),n=24+175*z,x=sample(d.x,n)*1000
   let values=mass?d.minute:d.q.map(y=>y/1000),v=sample(values,n)
   let {X,Y,l,r,b}=axis(0,20,0,mass?1.2:75,[0,10,20],mass?[0,.6,1.2]:[0,40,75],'距顶 / mm',mass?'累计流量 / (g/min)':'当地热流密度 / (kW/m²)')
   let col=mass?blue:red
   stroke(values.slice(24).map((v,j)=>[X(d.x[j+24]*1000),Y(v)]),col,7)
   line(X(x),Y(v),X(x),b,ink,3,[9,9]);line(l,Y(v),X(x),Y(v),ink,3,[9,9]);dot(X(x),Y(v),col,16)
   return [['距顶',f(x,1)+' mm'],['膜厚',f(sample(d.delta,n)*1e6)+' μm',teal],[mass?'累计流量':'热流密度',f(v,mass?3:2)+(mass?' g/min':' kW/m²'),col]]
  }
  const q=d.q[199]/1e3,A=d.W*d.H
  txt('底端是局部值',500,82,ink,58)
  txt(f(q,3)+' × 4/3 ≈ '+f(q*4/3),500,210,teal,64)
  line(110,300,890,300,grid,3)
  txt('整板功率用平均值乘面积',500,366,ink,51)
  txt('51.54 × 0.0008 kW',500,471,red,57)
  return [['底端',f(q)+' kW/m²'],['全板平均',f(q*4/3)+' kW/m²',teal],['总功率',f(q*4/3*A*1000)+' W',red]]
 }
 function spect(t){
  if(t<5||t>=38){
   photo()
   tag('小孔',at('target'),454,459,red)
   tag('光谱仪',at('device'),830,85,blue)
   arrow(...at('target'),...at('detector'),red,6)
   if(t<5){tag('黑体炉',at('emitter'),151,74,teal);return [['初始温度','300 K',red],['固定波段','8–13 μm',teal],['观察量','半球发射',blue]]}
   label('300 K',196,79,red)
   return [['两面各','1 cm²'],['相距','0.50 m',blue],['带内接收',f(d.band[0]/Math.PI*1e-8/.25*1e6)+' μW',red]]
  }
  if(t<26){
   let j=t<12?0:t<19?1:2,top=[35,260,1100][j]
   const {X,Y,l,r,b}=axis(0,25,0,top,[0,8,13,25],[0,top],'波长 / μm','谱密度 / [W/(m²·μm)]')
   let last=8+5*pct(t,5+7*j,9+7*j),pts=d.lam.slice(0,250).map((v,i)=>[X(v),Y(d.emission[j][i])])
   g.save();g.beginPath();g.rect(X(8),100,X(last)-X(8),b-100);g.clip()
   g.beginPath();g.moveTo(l,b);for(let q of pts)g.lineTo(...q);g.lineTo(r,b);g.closePath();g.fillStyle='#f6bf86';g.fill();g.restore()
   for(let x of [8,13])line(X(x),100,X(x),b,red,3,[9,7])
   stroke(pts,teal,7);dot(X(d.peak[j]),Y(d.plotPeak[j]),teal,15)
   return [['峰位',f(d.peak[j])+' μm',teal],['8–13 μm',f(d.band[j])+' W/m²',red],['占全谱',f(100*d.bandFraction[j])+'%',blue]]
  }
  let ratio=t>=32,vals=ratio?d.bandFraction.map(x=>x*100):d.band
  bars(['300 K','450 K','600 K'],vals,ratio?40:1800,ratio?blue:red,ratio?'带内占比 / %':'带内辐射力 / (W/m²)')
  return vals.map((v,i)=>[d.T[i]+' K',f(v)+(ratio?'%':' W/m²'),ratio?blue:red])
 }

// MORE

 function wall(t){
  const idx=['air-1','wall-1','wall1','air1'],temps=d.temps[1]
  if(t<4||t>=20&&t<25||t>=48&&t<52){
   photo()
   if(t<4){
    label('室内 24 °C',204,73,red)
    label('室外 4 °C',808,73,blue)
    arrow(306,402,658,402,red,9);label('热流方向',480,507,red)
    return [['测温点','4 处'],['空气温差','20 K',red],['两壁温差','待求',blue]]
   }
   if(t>=48){
    tag('风杯',at('wind'),789,76,blue)
    label('24 °C',173,156,red)
    return [['墙面积','8 m²'],['室外 h','20 → 40',blue],['单位','W/(m²·K)']]
   }
   for(let j=0;j<4;j++)tag('①②③④'[j],at(idx[j]),[132,364,640,865][j],97,j<2?red:blue,56)
   arrow(315,426,656,426,red)
   return [['① 到 ②',neat(d.drops[1][0])+' K',red],['② 到 ③',neat(d.drops[1][1])+' K',teal],['③ 到 ④',neat(d.drops[1][2])+' K',blue]]
  }
  if(t<20){
   const n=Math.round(Math.min(80,Math.max(0,Math.min((t-10)*24,48),48+(t-18)*24))),j=t<12?0:2
   photo('motion'+n)
   if(n===0||n===48){
    let color=j===2?blue:red
    tag(j?'③ 外壁':'① 空气',pt(poses[n][idx[j]]),j?310:230,100,color)
    tag(j?'④ 空气':'② 内壁',pt(poses[n][idx[j+1]]),j?761:628,100,color)
   }
   return [[j?'③ 外壁':'① 室内空气',neat(temps[j])+' °C',j?blue:red],[j?'④ 室外空气':'② 内壁',neat(temps[j+1])+' °C',j?blue:red],['对流温降',neat(temps[j]-temps[j+1])+' K',teal]]
  }
  if(t>=52&&t<59){
   const after=d.temps[2],before=d.temps[1]
   txt('只改变室外换热系数',500,63,ink,55)
   txt('原稳态',265,168,teal,54);txt('新稳态',735,168,red,54)
   box(66,232,868,111,tint,10)
   txt('外墙面  '+neat(before[2])+' °C',266,288,blue,53)
   txt(f(after[2])+' °C',736,288,red,60)
   arrow(458,287,553,287,ink)
   txt('整墙  '+neat(d.power[1])+' W',247,443,ink,52)
   arrow(458,441,553,441,ink)
   txt(f(d.power[2],1)+' W',736,443,red,60)
   return [['室外 h','40 W/(m²·K)',blue],['热流密度',f(d.q[2])+' W/m²',red],['功率增加',f(d.power[2]-d.power[1],1)+' W',teal]]
  }
  let trial=t>=59,solved=t>=65
  const j=t<32?0:t<40?1:t<48?2:1,limits=[[1,2],[1,3],[0,3]][j],[a,b]=limits
  let X=port?[113,371,629,887]:[90,355,641,906],v=trial?[null,16,solved?6:null,4]:temps,rs=[d.rIn,d.rWall,1/d.h[1]]
  let diff=v[a]-v[b],sum=rs.slice(a,b).reduce((s,x)=>s+x,0),q=diff/sum
  txt('面积热阻 / (m²·K/W)',500,62,ink,47)
  for(let n=0;n<3;n++){
   let active=n>=a&&n<b,c=active?[red,teal,blue][n]:'#516d73'
   line(X[n]+12,302,X[n+1]-12,302,c,active?9:4,active?[]:[10,12])
   txt(['室内','墙内','室外'][n],(X[n]+X[n+1])/2,233,c,45)
   txt(f(rs[n]),(X[n]+X[n+1])/2,375,c,54)
  }
  for(let [n,x] of X.entries()){
   let active=(n===a||n===b),c=active?n===a?red:blue:teal
   dot(x,302,c,15,n===1||n===2)
   txt(['①气温','②内壁','③外壁','④气温'][n],x,145,ink,49,'center',207)
   if(active||trial&&n===2)txt(v[n]===null?'?':neat(v[n])+' °C',x,483,c,52,'center',204)
  }
  if(trial&&solved)return [['热流密度','40 W/m²',teal],['外侧温降','2 K',blue],['外壁温度','6 °C',red]]
  return [['已知温差',neat(diff)+' K',red],['面积热阻',f(sum)],['热流密度',trial?'待求':neat(q)+' W/m²',teal]]
 }
 function fin(t){
  let ambient=d.Ta,base=d.Tb
  if(t<6){
   photo('bare')
   label('基板 75 °C',503,463,red)
   label('空气 25 °C',275,100,blue)
   return [['基板面积','0.01 m²'],['温差','50 K',red],['裸板散热',neat(d.power[0])+' W',teal]]
  }
  if(t<14){
   if(t<8)photo('motion'+Math.round((t-6)*24))
   else {
    photo();tag('肋根',at('root'),793,498,red)
    tag('肋端',at('tip'),846,101,teal)
    arrow(240,297,240,172,red,8)
    arrow(231,215,137,200,blue,7)
   }
   return [['状态',t<8?'示意装配':'稳态传热'],['直肋','10 片',teal],['肋根温度',base+' °C',red]]
  }
  if(t<20){
   photo('onefin')
   tag('肋端',at('tip','onefin'),289,104,teal)
   tag('侧面',at('area','onefin'),722,244,red)
   label('高 50 mm',269,462,ink)
   return [['截面宽厚','50 × 2 mm'],['截面周长','104 mm',teal],['单肋侧面','0.0052 m²',red]]
  }
  if(t<28){
   let j=200*pct(t,20,26),x=sample(d.mm,j),v=sample(d.curve,j)
   let {X,Y,l,r,b}=axis(0,50,60,75,[0,25,50],[60,65,70,75],'距肋根 / mm','温度 / °C')
   stroke(d.curve.map((q,n)=>[X(d.mm[n]),Y(q)]),red,7)
   line(X(x),Y(v),X(x),b,teal,3,[9,7]);dot(X(x),Y(v),red,16)
   return [['距肋根',f(x,1)+' mm'],['肋温',f(v)+' °C',red],['空气',ambient+' °C',blue]]
  }
  if(t<34){
   let ideal=d.h*(base-ambient)*d.P*d.L
   bars(['全肋等温','实际温降'],[ideal,d.heat],ideal,teal,'单片肋的侧面散热 / W',1)
   return [['理想上限',f(ideal)+' W'],['计入温降',f(d.heat)+' W',teal],['肋效率',f(d.eta*100)+'%',red]]
  }
  if(t<55){
   let i=t>=42?2:3
   photo(i===2?'five':'fin')
   label(d.count[i]+' 片肋',237,70,teal)
   if(t>=42&&t<48)return [['原来','10 片'],['改为','5 片',teal],['总功率','减半吗？',red]]
   const exposed=d.power[i]-d.side[i]
   return [['裸底贡献',neat(exposed)+' W'],['肋片贡献',f(d.side[i])+' W',teal],['总散热',f(d.power[i])+' W',red]]
  }
  bars(['裸板','1 片','5 片','10 片'],d.power,110,teal,'整块基板散热 / W')
  txt('28.71 W',681,269,ink,52)
  return [['裸板','20 W'],['5 片肋',f(d.power[2])+' W',teal],['10 片肋',f(d.power[3])+' W',red]]
 }
 function crossing(arr,temp){
  let n=arr.findIndex(v=>v<=temp)
  return d.t[n-1]+(d.t[n]-d.t[n-1])*(temp-arr[n-1])/(arr[n]-arr[n-1])
 }
 function bath(t){
  if(t<9){
   let n=Math.round(Math.min(64,Math.max(0,(t-4)*24)))
   photo('motion'+n)
   if(n===0){
    tag('板心',[449,262],200,99,red)
    tag('表面',[578,226],781,94,blue)
    arrow(140,241,140,393,teal,8)
   }else if(n===64){
    tag('板心',[428,373],196,462,red)
    tag('表面',[609,321],853,140,blue)
    arrow(512,323,512,234,red,8)
    arrow(509,401,509,482,red,8)
   }
   return [['初始板温','100 °C',red],['水浴','20 °C',blue],['板厚','40 mm']]
  }
  const ht=crossing(d.core,70),ct=crossing(d.skin,70)
  let tau=20*pct(t,9,15)+60*pct(t,20,25)+120*pct(t,28,34)+(ht-200)*pct(t,39,45)+(400-ht)*pct(t,49,53)
  let n=Math.max(1,d.t.findIndex(a=>a>=tau-1e-7))
  if(tau>=399.999)n=d.t.length-1
  const j=n-1+(tau-d.t[n-1])/(d.t[n]-d.t[n-1])
  let {X,Y,l,r,b}=axis(0,400,20,100,[0,100,200,300,400],[20,45,70,100],'入水时间 / s','温度 / °C')
  if(t>=28)line(l,Y(70),r,Y(70),teal,4,[12,12])
  let vals=[d.core,d.skin],colors=[red,blue]
  for(let [i,arr] of vals.entries()){
   const pts=arr.slice(0,n).map((v,a)=>[X(d.t[a]),Y(v)])
   pts.push([X(tau),Y(sample(arr,j))])
   stroke(pts,colors[i],7,i===0?[]:[16,11])
   dot(X(tau),Y(sample(arr,j)),colors[i],13,!!i)
   let h=i?ct:ht
   if(t>=28&&tau>=h-.000001){
    line(X(h),Y(70),X(h),b,colors[i],3,[7,7]);dot(X(h),Y(70),colors[i],11,!!i)
   }
  }
  if(t>=45&&t<49)return [['达标温度','70 °C',teal],['表面',f(ct,1)+' s',blue],['板心',f(ht,1)+' s',red]]
  if(t>=53)return [['板心实线',f(sample(d.core,j))+' °C',red],['表面虚线',f(sample(d.skin,j))+' °C',blue],['体积平均',f(sample(d.mean,j))+' °C',teal]]
  return [['入水时间',f(tau,1)+' s',teal],['板心实线',f(sample(d.core,j))+' °C',red],['表面虚线',f(sample(d.skin,j))+' °C',blue]]
 }
 return {frame,load}
}
