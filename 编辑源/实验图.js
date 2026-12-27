// 三维装置由 Blender 建模，温度、功率和剖面取自 heatLab.m、transportLab.m 和 equipmentLab.m 的离线结果。
;(()=>{
const [images,marks,cases]=apparatus
const ink='#173942',red='#a53816',blue='#155e92',teal='#08665f',gray='#47636d',paper='#fff',rule='#c1d4d2'
const f=(x,d=2)=>Number(x).toFixed(d),neat=(x,d=2)=>Number(f(x,d))+''
const parts={
 shield:[3,'屏两面的发射率',['无屏','1.00','0.50','0.10','0.05']],
 exchanger:[1,'入口温度、流量不变',['顺流','逆流','积垢逆流','积垢顺流']],
 diffusion:[2,'距液面高度',['0 mm','2.5 mm','5 mm','7.5 mm','10 mm']],
 layout:[0,'排法与每块网格',['A · 8 × 8','B · 8 × 8','A · 1 格','B · 1 格']],
 windplate:[1,'距板前缘',['A · 75 mm','B · 150 mm','C · 300 mm']],
 tubebank:[2,'保持横距，选排法与纵距',['顺排 30 mm','叉排 30 mm','叉排 20 mm']],
 condense:[2,'距壁顶',['A · 2.5 mm','B · 10 mm','C · 20 mm']],
 spectrometer:[0,'黑体温度',['300 K','450 K','600 K']],
 annular:[2,'测温半径 / mm',['10','15','20','25','30']],
 touch:[1,'两块样品的初温',['15 °C','20 °C','33 °C','40 °C']],
 oven:[1,'记录时刻',['0 min','1 min','2 min']],
 cup:[1,'两分钟内平均向外散失的功率',['0 W','15 W','30 W']],
 vacuum:[1,'罩内条件',['300 K 空气','高真空','330 K 空气']],
 square:[1,'测温位置',['左移 5 cm','中心','上移 5 cm']],
 bath:[1,'浸入时间',[0,20,80,200,400].map(x=>x+' s')],
 wall:[1,'室外表面传热系数 h₂　W/(m²·K)',['10','20','40']],
 wire:[1,'包层厚度',['裸线','2 mm','7.843 mm','10 mm']],
 fin:[3,'肋片数',['裸板','1 片','5 片','10 片']],
 rod:[3,'通电前后',['发热前','45 s','90 s','新稳态']]
}

function boardTint(v){
 const pal=[[29,92,142],[56,150,175],[147,202,191],[243,218,142],[231,127,67],[158,45,22]]
 let z=Math.max(0,Math.min((v-20)/5,5)),i=Math.min(4,Math.floor(z))
 return 'rgb('+pal[i].map((a,j)=>Math.round(a*(1+i-z)+pal[i+1][j]*(z-i))).join(',')+')'
}
function tempBoard(z,coarse,x,y,w){
 const v=coarse?z.base:z.temp,step=w/v[0].length
 let svg='',hi=-1,hx=0,hy=0
 for(let [j,row]of v.entries())for(let [i,t]of row.entries()){
  const u=x+i*step,b=y+j*step
  svg+='<rect x="'+u+'" y="'+b+'" width="'+(step+.48)+'" height="'+(step+.48)+'" fill="'+boardTint(t)+'"/>'
  if(t>hi){hi=t;hx=u+step/2;hy=b+step/2}
 }
 for(let a of [1,2])svg+='<path d="M'+(x+a*w/3)+' '+y+'v'+2*w/3+'" stroke="white" stroke-width="2" stroke-dasharray="6 5"/>'
 svg+='<path d="M'+x+' '+(y+w/3)+'h'+w+'" stroke="white" stroke-width="2" stroke-dasharray="6 5"/>'
 svg+='<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+2*w/3+'" fill="none" stroke="'+ink+'" stroke-width="2"/><path d="M'+(x-6)+' '+y+'v'+2*w/3+'" stroke="'+blue+'" stroke-width="10"/>'
 for(let c of ['white','#142733'])svg+='<circle cx="'+hx+'" cy="'+hy+'" r="'+w/36+'" stroke="'+c+'" stroke-width="'+(c==='white'?w/42:w/95)+'" fill="none"/>'
 return svg
}
/* 移动端单独画测点，不缩小 800 单位的桌面标注。所有工况值都从同一模型读。 */
function slimPanel(key,k,i,d,desc){
 let pts=marks[k],height=450,ink0=ink,svg='',tags='',cards=[]
 function line(x,y,u,v,c=ink,w=6){svg+='<path d="M'+x+' '+y+'L'+u+' '+v+'" stroke="'+c+'" stroke-width="'+w+'" stroke-linecap="round"/>'}
 function arrow(x,y,u,v,c=red){line(x,y,u,v,c,8);let a=Math.atan2(v-y,u-x);for(let s of [-.5,.5])line(u,v,u-23*Math.cos(a+s),v-23*Math.sin(a+s),c,8)}
 function pin(p,x,y,t,c=ink0,width=0){
 let w=width||Math.max(74,t.length*45+24)
 if(p){let [u,v]=typeof p==='string'?pts[p]:p
 line(u,v,x,y,'white',12);line(u,v,x,y,c,5)
 svg+='<circle cx="'+u+'" cy="'+v+'" r="12" fill="'+c+'" stroke="white" stroke-width="5"/>'}
 tags+='<rect x="'+(x-w/2)+'" y="'+(y-34)+'" width="'+w+'" height="68" rx="11" fill="#fffefa" stroke="'+c+'" stroke-width="3"/><text x="'+x+'" y="'+(y+15)+'" font-size="47.2" fill="'+c+'" font-weight="640">'+t+'</text>'
 }
 function card(a,b,c=ink0){cards.push('<span>'+a+'<strong style="color:'+c+'">'+b+'</strong></span>')}
 if(key==='shield'){
  const n=[-1,0,1,3,4][i],q=i?d.q[n]:d.q0
  pin('temp-1',119,360,'500 K',red,181);pin('temp1',660,373,'300 K',blue,181)
  pin(null,402,65,i?'屏':'真空',teal)
  if(i){arrow(196,190,345,208);arrow(450,215,545,226)}
  else arrow(...pts['gap-1'],...pts.gap1)
  card('工况',i?'发射率 '+f(d.em[n]):'无屏')
  if(i)card('无屏净功率',f(d.area*d.q0)+' W',ink)
  if(i)card('屏温',f(d.Ts[n],1)+' K',teal)
  card('净热流密度',f(q)+' W/m²',red);card('净功率',f(q*d.area)+' W',red)
 }else if(key==='exchanger'){
  let r=d.run[i],p=r.sign>0,c=p?-1:1
  arrow(...pts['h-1'],...pts.h1,red)
  arrow(...pts['c'+c],...pts['turn'+c],blue);arrow(...pts['turn'+c],...pts['turn'+(-c)],blue);arrow(...pts['turn'+(-c)],...pts['c'+(-c)],blue)
  const ci='冷入 20 °C',co='冷出 '+f(r.coldOut)+' °C'
  pin(null,175,48,p?ci:co,blue,329);pin(null,625,48,p?co:ci,blue,329)
  pin('h-1',169,365,'热入 100 °C',red,304);pin('h1',625,381,'热出 '+f(r.hotOut)+' °C',red,329)
  height=848
  const X=v=>121+614*v,Y=v=>738-2.77*(v-20)
  const t=(x,y,s,col=ink)=>{svg+='<text x="'+x+'" y="'+y+'" font-size="47.2" font-weight="590" fill="'+col+'">'+s+'</text>'}
  t(190,460,(p?'顺流':'逆流')+' 温度 / °C');t(454,460,'热 →',red);t(667,460,p?'冷 →':'冷 ←',blue)
  for(let v of [20,60,100]){line(121,Y(v),735,Y(v),rule,3);t(58,Y(v)+13,v)}
  for(let [arr,col]of [[r.hot,red],[r.cold,blue]])svg+='<path d="M'+d.s.map((v,j)=>X(v)+' '+Y(arr[j])).join('L')+'" stroke="'+col+'" stroke-width="7" fill="none" stroke-dasharray="'+(col===red?'':'15 11')+'"/>'
  line(121,Y(100),121,Y(20),ink,3);line(121,Y(20),735,Y(20),ink,3)
  t(121,816,'0%');t(416,816,'沿热侧累计面积');t(718,816,'100%')
  card('传热功率',f(r.power)+' kW',teal);card('总热导',neat(r.UA)+' kW/K')
 }else if(key==='diffusion'){
  let n=i*25,p=[pts.p0[0],pts.p0[1]+(pts.p2[1]-pts.p0[1])*n/100]
  arrow(...pts.in,...pts.out,blue);arrow(278,257,278,124,teal)
  pin(p,640,p[1],'截面',ink)
  pin(null,149,150,'A ↑',teal,118)
  pin('supply',119,240,'补液',teal);pin('base',555,391,'供热',red)
  card('高度',neat(n/10)+' mm');card('A 摩尔分数',f(d.y[n],5),teal)
  card('A 总通量',f(d.N*1000,3)+' mmol/(m²·s)',teal)
  card('B 扩散',f(d.JB[n]*1000,3).replace('-','−')+' mmol/(m²·s)',blue);card('B 整体搬运','+'+f(d.Badv[n]*1000,3)+' mmol/(m²·s)',red)
 }else if(key==='layout'){
  let z=d.design[(i%2?d.B:d.A)[0]-1],j=i>=2?0:3
  pin('sink',123,51,'20 °C',blue,172)
  pin(null,...pts.c1,'0.6 W',red,143);pin(null,...pts.c5,'0.4 W',red,143)
  height=934
  svg+=tempBoard(z,i>=2,103,461,564)
  for(let j=0;j<=64;j++)svg+='<rect x="698" y="'+(476+j*5.2)+'" width="34" height="6" fill="'+boardTint(45-j*25/64)+'"/>'
  svg+='<text x="719" y="458" font-size="47.2" fill="'+red+'">45</text><text x="719" y="863" font-size="47.2" fill="'+blue+'">20</text><text x="381" y="909" font-size="47.2" fill="'+ink+'">温度 / °C　黑圈为峰值</text>'
  card(i%2?'■ B 平均':'● A 平均',f(z.mean[j])+' °C',i%2?teal:red);card(i%2?'■ B 峰值':'● A 峰值',f(z.peak[j])+' °C',i%2?teal:red)
 }else if(key==='touch'){
  pin('face0',148,391,'金属',blue);pin('face1',631,391,'木材',teal)
  pin(null,400,49,'模拟皮肤 33 °C',ink,370)
  card('金属接触处',f(d.interface[i][0])+' °C',blue);card('木材接触处',f(d.interface[i][1])+' °C',teal)
 }else if(key==='bath'){
  let t=[0,20,80,200,400][i],n=d.t.indexOf(t)
  pin('center',140,396,'板心',red);pin('surface',659,82,'表面',blue);pin([307,184],156,66,'水温 20 °C',teal,265)
  if(t>0){arrow(414,249,414,191);arrow(419,315,419,370)}
  card('入水时间',t+' s');card('板心',f(d.core[n])+' °C',red);card('表面',f(d.skin[n])+' °C',blue)
 }else if(key==='condense'){
  let n=d.ix[i]-1
  pin('metal',133,95,'冷壁',blue);pin('pan',673,380,'接水皿',teal)
  for(let j=0;j<3;j++)pin('film'+j,537,[67,196,302][j],'ABC'[j],j===i?red:ink)
  arrow(412,148,291,148,red);arrow(420,227,420,285,teal)
  card('膜厚',f(d.delta[n]*1e6)+' μm',teal);card('热流密度',f(d.q[n]/1000)+' kW/m²',red);card('凝液',f(d.minute[n],3)+' g/min',blue)
 }else if(key==='windplate'){
  for(let j=0;j<3;j++)pin('p'+j,[309,458,675][j],61,'ABC'[j],j===i?red:ink)
  pin('surface',394,385,'平板 30 °C',red,302);arrow(130,211,285,211,blue)
  card('距前缘',neat(d.x[i]*1000)+' mm');card('速度',f(d.flow[i][20])+' m/s',blue);card('温度',f(d.airT[i][20])+' °C',red)
 }else if(key==='spectrometer'){
  pin('target',397,392,'小孔',red);pin('device',682,68,'光谱仪');pin('emitter',118,65,d.T[i]+' K',teal,198)
  arrow(...pts.target,...pts.detector,red)
  // 手机也给光谱曲线。阴影按 0.1 μm 采样点作图，读数来自谱积分。
  height=964
  const bottom=751,U=[35,250,1100][i],X=t=>137+24.7*t,Y=v=>bottom-181*v/U
  const coords=d.lam.map((t,j)=>[t,d.emission[i][j]]).filter(([t])=>t<=25)
  const trace=arr=>arr.map(([t,v])=>'L'+X(t)+' '+Y(v)).join('')
  const text=(x,y,t,c=ink)=>{tags+='<text x="'+x+'" y="'+y+'" font-size="47.2" fill="'+c+'" font-weight="570">'+t+'</text>'}
  svg+='<rect x="0" y="450" width="800" height="514" fill="white"/>'
  text(400,515,'光谱辐射力 / [W/(m²·μm)]')
  line(137,Y(U),X(25),Y(U),rule,3)
  text(68,Y(U)+15,U)
  svg+='<path d="M'+X(8)+' '+bottom+trace(coords.filter(([t])=>t>=8&&t<=13))+'L'+X(13)+' '+bottom+'Z" fill="#ffdea1"/>'
  for(const w of [8,13])svg+='<path d="M'+X(w)+' '+bottom+'V'+Y(d.emission[i][w*10-1])+'" stroke="'+red+'" stroke-width="5" stroke-dasharray="9 5"/>'
  line(137,Y(U),137,bottom,ink,4);line(137,bottom,X(25),bottom,ink,4)
  svg+='<path d="M137 '+bottom+trace(coords)+'" fill="none" stroke="'+teal+'" stroke-width="7"/>'
  svg+='<circle cx="'+X(d.peak[i])+'" cy="'+Y(d.plotPeak[i])+'" r="11" fill="'+teal+'" stroke="white" stroke-width="4"/>'
  for(const t of [0,4,8,13,20,25])text(X(t),bottom+53,t,[8,13].includes(t)?red:ink)
  text(427,868,'波长 / μm')
  text(400,935,'纵轴刻度会变，请比较读数',teal)
  card('谱峰',neat(d.peak[i])+' μm',teal);card('8–13 μm',f(d.band[i])+' W/m²',red);card('份额',f(d.bandFraction[i]*100)+'%')
 }else if(key==='wall'){
  let names=['室内','内壁','外壁','室外']
  for(let [j,p] of ['air-1','wall-1','wall1','air1'].entries()){
   pin(p,[92,297,501,701][j],59,names[j],j<2?red:blue)
   card(names[j],neat(d.temps[i][j])+' °C',j<2?red:blue)
  }arrow(309,305,461,311,red)
  card('热流密度',neat(d.q[i])+' W/m²',teal);card('整墙功率',neat(d.power[i],1)+' W',red)
 }else if(key==='fin'){
  pin('base',117,391,'基板',red)
  if(i){pin('tip',676,58,'肋端',teal);card('肋端温度',f(d.curve.at(-1),1)+' °C',teal)}
  card('肋片数',d.count[i]);card('散热功率',f(d.power[i])+' W',red)
 }else if(key==='wire'){
  for(let [j,ix] of [0,2,5].entries()){
   let name=['裸线','薄层','厚层'][j],col=i===[0,1,3][j]?red:ink
   pin('mark'+j,[153,393,651][j],58,name,col)
   card(name,f(d.q[ix])+' W/m',col)
  }
  if(i===2)card('图外对照 · 7.843 mm',f(d.q[4])+' W/m',red)
 }else if(key==='cup'){
  pin('water',159,54,'杯内水',teal);pin('meter',621,66,'电源 90 W',red,271)
  card('漏热',d.loss[i]+' W');card('升温',d.rise[i]+' K',red);card('终温',d.final[i]+' °C',teal)
 }else if(key==='vacuum'){
  pin('plate',176,57,'热板',red);pin('motor',654,91,'气泵',blue)
  card('对流',neat(d.conv[i],1)+' W',blue);card('净辐射',f(d.rad,1)+' W',red);card('补热',f(d.required[i],1)+' W')
 }else if(key==='oven'){
  for(let j=0;j<3;j++){let col=[red,teal,blue][j];pin('p'+j,[153,403,645][j],65,j+' cm',col,164);card('深度 '+j+' cm',d.T[i][j]+' °C',col)}
  card('前 1 cm',String(d.grad[i][0]/100).replace('-','−')+' K/cm',blue)
  card(i===2?'中点 · 前一分钟':'中点 · 后一分钟','+'+neat(d.rate[Math.min(i,1)][1]*60)+' K/min',red)
 }else if(key==='square'){
  let a=pts.lefttop,b=pts.rightbottom,xy=[a[0]+(b[0]-a[0])*d.cx[i],b[1]-(b[1]-a[1])*d.cy[i]]
  // 按同一温度网格绘制移动端面板。
  for(let j=0;j<50;j++){for(let l=0;l<50;l++){
   let v=d.field[j][l],p=(v-20)/50
   svg+='<rect x="'+(a[0]+(b[0]-a[0])*l/50)+'" y="'+(b[1]-(b[1]-a[1])*(j+1)/50)+'" width="6.2" height="6.3" fill="rgb('+Math.round(46+190*p)+','+Math.round(121+36*p)+','+Math.round(177-126*p)+')"/>'}}
  pin('heater',175,57,'70 °C',red,157);pin(xy,672,178,'测点',teal);pin('bottom',638,395,'20 °C',blue,163)
  card('横向位置',neat(20*d.cx[i])+' cm');card('距底边',neat(20*d.cy[i])+' cm');card('温度',f(d.T[i])+' °C',teal)
 }else if(key==='annular'){
  for(let j=0;j<5;j++)if(j!==i)svg+='<circle cx="'+pts['rad'+j][0]+'" cy="'+pts['rad'+j][1]+'" r="7" fill="'+ink+'"/>'
  pin('shaft',158,64,'热水管',red);pin('rad'+i,680,390,'测点',teal);card('半径',neat(d.rmm[i])+' mm');card('肋温',f(d.T[i])+' °C',teal)
 }else if(key==='rod'){
  let t=i===3?d.T:d.steps[i]
  for(let j=0;j<5;j++)pin('node'+j,[97,249,400,551,703][j],j%2===0?88:368,String(j),j===2?teal:ink)
  card('左端',neat(t[0])+' °C',red);card('中点',neat(t[2])+' °C',teal);card('右端',neat(t[4])+' °C',blue)
  if(i===0||i===3){card('左端送入',neat(i?d.leftIn:60)+' W',red);card('右端流出',neat(i?d.rightOut:60)+' W',blue)}
 }else if(key==='tubebank'){
  arrow(27,224,164,224,blue);arrow(637,224,761,224,blue)
  for(let s of [-1,1]){if(i)line(...pts['diaga'+s],...pts['diagb'+s],red,9)}
  line(...pts.cross1,...pts['cross-1'],teal,8)
  line(115,304,115,357,teal,9);pin(null,115,403,'直缝',teal)
  if(i){line(658,304,694,334,red,9);line(658,364,694,334,red,9);pin(null,679,406,'两斜缝',red)}
  pin(null,400,38,['顺排','疏叉排','紧叉排'][i])
  card('直缝','20 mm',teal);if(i)card('斜缝合宽',neat(d.slant[i]*2000)+' mm',red)
  card('最窄处',f(d.maxU[i])+' m/s',red)
 }
 return '<div class="slim"><svg xmlns="http://www.w3.org/2000/svg" role="img" aria-label="'+desc+'" viewBox="0 0 800 '+height+'"><image href="'+images[k]+'" width="800" height="450"/>'+svg+tags+'</svg></div><div class="readouts">'+cards.join('')+'</div>'
}

function prepare(panel){
 let key=panel.dataset.lab,[start,prompt,buttons]=parts[key],data=cases[key],holder=panel.querySelector('.apparatus'),response=panel.querySelector('.reason'),menu=panel.querySelector('.changes')
 let bts=[]
 function draw(i){
 let k=key==='shield'&&!i?'noscreen':key==='layout'&&i%2?'layoutb':key==='fin'?['bare','onefin','five','fin'][i]:key==='tubebank'?['inlinebank','widebank','tubebank'][i]:key,points=marks[k],H=622,src='',top='',message='',desc=''
 const add=(x)=>{src+=x},over=(x)=>{top+=x}
 const rect=(x,y,w,h,bg,stroke='none',r=0,sw=1.5)=>add('<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+r+'" fill="'+bg+'" stroke="'+stroke+'" stroke-width="'+sw+'"/>')
 const txt=(x,y,text,size=27,color=ink,weight=560,anchor='middle')=>over('<text x="'+x+'" y="'+y+'" font-size="'+Math.max(20,size)+'" fill="'+color+'" font-weight="'+weight+'" style="text-anchor:'+anchor+'">'+text+'</text>')
 const path=(d,col=ink,w=3,dash='')=>add('<path d="'+d+'" stroke="'+col+'" stroke-width="'+w+'" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="'+dash+'"/>')
 const line=(x,y,a,b,col,w,dash)=>path('M'+x+' '+y+'L'+a+' '+b,col,w,dash)
 const dot=(x,y,c=ink,r=7,bg=paper)=>add('<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'" stroke="'+bg+'" stroke-width="3.5"/>')
 const arrow=(x,y,a,b,c=red,w=5,h=15)=>{
 let alpha=Math.atan2(b-y,a-x),u=Math.cos(alpha),v=Math.sin(alpha)
 line(x,y,a-h*.63*u,b-h*.63*v,c,w)
 add('<path d="M'+a+','+b+' l'+(-h*u+.60*h*v)+','+(-h*v-.60*h*u)+' l'+(-1.20*h*v)+','+(1.20*h*u)+' Z" fill="'+c+'"/>')}
 const photo=(x=0,y=0,w=800)=>{add('<image x="'+x+'" y="'+y+'" width="'+w+'" height="'+w*9/16+'" href="'+images[k]+'"/>')
 points=Object.fromEntries(Object.entries(points).map(([k,[a,b]])=>[k,[x+a*w/800,y+b*w/800]]))}
 const tag=(x,y,w,t,c=ink,s=27,fill=paper)=>{
 rect(x-w/2,y-24,w,47,fill,c,8,2);txt(x,y+10,t,s,c,640)}
 const lead=(from,via,c=ink,r=8)=>{
 let [x,y]=typeof from==='string'?points[from]:from,d='M'+x+' '+y+via.map(p=>'L'+p.join(' ')).join('')
 path(d,paper,7);path(d,c,3);dot(x,y,c,r)}
 const split=y=>{rect(0,y,800,H-y,'#ffffff');line(20,y,780,y,rule,2)}
 const measure=(x,y,amount,name,color)=>{txt(x,y,name,25,gray,530);txt(x,y+45,amount,35,color,680)}
 if(key==='bath'){
  H=638
  const t=[0,20,80,200,400][i],j=data.t.indexOf(t),tc=data.core[j],ts=data.skin[j],tm=data.mean[j],temp=data.field[j]
  photo(0,-3)
  lead('center',[[267,363],[217,363]],red,9)
  tag(136,363,248,'板心　'+f(tc)+' °C',red,26)
  lead('surface',[[524,167],[573,108],[622,108]],blue)
  tag(646,108,277,'上表面　'+f(ts)+' °C',blue,26)
  lead([307,181],[[206,181],[154,158]],teal,7)
  tag(118,145,202,'水温 20 °C',teal)
  tag(114,40,200,'入水 '+t+' s',ink,29)
  txt(581,40,'热板总厚 40 mm',27,ink,630)
  if(t>0){arrow(410,251,410,190,red,6);arrow(416,314,416,373,red,6)}
  split(443)
  // 横板切片，沿厚度放大，零点在中面，温标固定，不随时刻重设。
  txt(332,475,'板厚方向放大',24,ink,630)
  const x0=187,y0=490,w=290,h=105
  const ramp=[[25,100,156],[71,159,181],[236,208,130],[227,124,52],[165,41,21]]
  function rgb(T){let u=Math.max(0,Math.min(4,(T-20)/20)),j=Math.min(3,Math.floor(u)),v=u-j;return 'rgb('+ramp[j].map((a,b)=>Math.round(a*(1-v)+ramp[j+1][b]*v)).join(',')+')'}
  for(let n=0;n<81;n++){const v=temp[Math.abs(n-40)];rect(x0,y0+n*h/81,w,h/81+1,rgb(v))}
  rect(x0,y0,w,h,'none',ink,0,2)
  line(x0,y0+h/2,x0+w,y0+h/2,paper,2.3,'9 7')
  ;[['上表面',0],['中面',.5],['下表面',1]].forEach(([label,pos])=>{
   let y=y0+pos*h;txt(164,y+9,label,25,pos===.5?red:blue,620,'end');line(x0-15,y,x0,y,ink,2.5);dot(x0,y,pos===.5?red:blue,6)})
  // 两个温标端点对应水温与初温。
  for(let n=0;n<94;n++){rect(534+2.35*n,548,3.2,17,rgb(20+80*n/93))}
  txt(644,477,'整板平均温度',25,gray)
  txt(644,521,f(tm)+' °C',36,ink,680)
  txt(534,600,'20',24,blue,600);txt(644,600,'温标 / °C',23,gray);txt(754,600,'100',24,red,600)
  if(t>0)txt(331,626,'热从上下两面流出',23,ink)
  else txt(331,626,'初始各处同温',23,ink)
  desc='在 '+t+' 秒，板心 '+f(tc)+' 摄氏度，表面 '+f(ts)+' 摄氏度，体积平均 '+f(tm)+' 摄氏度。'
  message=t===0?'起点两支探头都是 <strong>100.00 °C</strong>。水比板冷，直接与水接触的表面会先出现明显温降。':
   '<strong>'+t+' s 后，板心比表面高 '+f(tc-ts)+' K。</strong> '+(i===1?'表面已降温 '+f(100-ts)+' K，中心只降了约 '+f(100-tc)+' K。对照下方剖面，上下两面已经比中间凉。':i===2?'表面先把热传给水，中心的热要经过固体才能到表面。':i===3?'若用表面温度判断中心是否已低于 70 °C，会提前结束冷却。':'两支探头都还高于 20 °C。再等足够久，温差才会趋近于零。')
 }
 else if(key==='wall'){
  H=599;photo(0,31)
  let t=data.temps[i],q=data.q[i],h=data.h[i],d=data.drops[i]
  let locs=[['air-1','室内空气',100,red],['wall-1','内墙面',296,red],['wall1','外墙面',505,blue],['air1','室外空气',699,blue]]
  locs.forEach(([mark,label,x,c],n)=>{
   let [a,b]=points[mark];lead(mark,n===3?[[597,162],[x,108],[x,94]]:[[x,b-73],[x,89]],c)
   rect(x-92,12,184,91,'#fff',c,8,2);txt(x,43,(n+1)+' '+label,26,c,600);txt(x,86,neat(t[n])+' °C',30,c,700)})
  arrow(259,333,510,333,red,8,24)
  tag(385,390,346,'热流密度　'+neat(q)+' W/m²',red,27)
  lead('wind',[[704,251],[704,276]],gray,5);tag(697,295,152,'风速仪',gray,24)
  split(473)
  txt(22,512,'三段温降',27,ink,650,'start')
  txt(778,512,'室外 h₂ = '+h+' W/(m²·K)',25,gray,550,'end')
  ;['室内对流','穿墙导热','室外对流'].forEach((c,j)=>{
   let x=[136,400,664][j];rect(x-126,531,252,50,['#fae4d2','#f2ece0','#e0eff8'][j],rule,4);txt(x,565,c+' '+neat(d[j])+' K',26,ink,600)})
  desc='室内空气、内墙面、外墙面、室外空气依次为 '+t.map(z=>neat(z)).join('、')+' 摄氏度。'
  message='<strong>整墙散热功率 '+neat(q*8)+' W。</strong> '+(i===1?'墙面探头读到 19 °C 和 6.5 °C。只算墙内导热，用两壁温差 12.5 K。跨过整条热路才用 20 K。':i===2?'对比 h₂ = 20，外墙面从 6.5 °C 降到 '+neat(t[2])+' °C。室外空气带热更快，外表面更接近 4 °C。':'外侧换热较弱，室外对流这一段要用更大的温差才能带走热量。')
 }


 else if(key==='wire'){
  H=563;photo(11,4,778)
  let radii=[2,4,12],indices=[0,2,5],groups=['裸线','薄层 2 mm','厚层 10 mm']
  groups.forEach((t,j)=>{
   let x=[141,400,659][j],col=[0,1,3][j]===i?red:ink
   lead('top'+j,[[x,103],[x,77]],col,7);tag(x,47,229,t,col,28)
   lead('core'+j,[[x,399]],red,6)})
  rect(55,394,690,47,paper,rule,7)
  if(i!==2)txt(400,427,'三根芯线半径都是 2 mm，表面都保持 80 °C',26,red,610)
  split(453)
  indices.forEach((j,l)=>{let x=[142,400,658][l]
   measure(x,489,f(data.q[j])+' W/m','外半径 '+radii[l]+' mm',[0,1,3][l]===i?red:ink)})
  let n=[0,2,4,5][i]
  if(i===2){
   rect(108,385,584,62,'#fff8e9',red,8,2)
   txt(400,425,'图外对照　厚 7.843 mm 时约 11.31 W/m',25,red,630)
  }
  desc='三根芯线的单位长度散热量依次为 '+indices.map(j=>f(data.q[j])).join('、')+' 瓦每米。'
  message='<strong>'+buttons[i]+'　'+f(data.q[n])+' W/m。</strong> '+[
   '这是比较基准。只看包层导热，容易忘记外表面积也变了。',
   '包层增加导热热阻，外表面积也变为原来的 2 倍。后者的作用更大，散热比裸线高约 18%。',
   '这是图中薄层与厚层之间的另一种厚度。此时外半径约 9.843 mm，散热才回到裸线水平。',
   '外半径 12 mm 已越过等散热点。和裸线相比，散热少了约 '+f(100*(1-data.q[5]/data.q[0]),1)+'%。'][i]
 }
 else if(key==='fin'){
  H=600;photo()
  let n=data.count[i],q=data.power[i],tip=data.curve.at(-1)
  tag(130,44,222,n?n+' 片铝肋':'裸露基板',ink,30)
  tag(425,44,237,'空气 25 °C',blue,27)
  lead('base',[[131,359],[119,388]],red)
  tag(148,410,222,'基板 75 °C',red,28)
  if(n){
   let [a,b]=points.tip,[u,v]=points.root,[x,y]=points.area
   lead('tip',[[a,b-49],[671,87],[671,66]],teal)
   tag(670,44,234,'肋端 '+f(tip,1)+' °C',teal,26)
   arrow(u-22,v-16,u-22,b+12,red,6,19)
   arrow(x+7,y,x+75,y-14,blue,5,14)
   arrow(x+7,y+52,x+75,y+38,blue,5,14)
   lead('root',[[u,v+27],[649,399]],red)
   tag(649,414,190,'肋根 75 °C',red,26)
   txt(408,418,'向上导热，侧面散热',24,ink,610)
  }else{
   for(let j=0;j<5;j++)arrow(160+j*114,214+j*19,160+j*114,124+j*19,red,5,17)
   txt(530,415,'只计基板上表面',26,ink)
  }
  split(451)
  let x=26,len=747,qRoot=q-data.side[i],baseLen=len*qRoot/data.power.at(-1),finLen=len*data.side[i]/data.power.at(-1)
  txt(27,492,'总散热功率',27,ink,590,'start');txt(774,493,f(q)+' W',35,ink,710,'end')
  rect(x,510,len,28,'#e8eeed',rule,3);rect(x,510,baseLen,28,red);rect(x+baseLen,510,finLen,28,teal)
  txt(26,576,'裸露基板 '+f(qRoot)+' W',26,red,620,'start');txt(775,576,'全部肋片 '+f(data.side[i])+' W',26,teal,620,'end')
  desc=n+' 片时，基板和肋片合计向空气散出 '+f(q)+' 瓦。'
  message=n?'<strong>散热量是裸板的 '+f(q/20)+' 倍。</strong> 每片肋散热 8.91 W，扣除肋根占地原有的 0.20 W，净增 8.71 W。':'<strong>裸板散热 20.00 W。</strong> 加肋会扩大和空气接触的面积，也会盖住一小部分原来的基板。'
 }
 else if(key==='rod'){
  H=600;photo(0,19)
  let values=i===3?data.T:data.steps[i],labels=['内部不发热','发热后 45 s','发热后 90 s','持续发热至稳态']
  tag(400,52,296,labels[i],ink,28)
  const xs=[112,256,400,544,688]
  for(let j=0;j<5;j++){
   let x=xs[j],c=j===4?blue:j===0?red:j===2?teal:ink,[a,b]=points['node'+j]
   lead('node'+j,[[a,309],[x,363],[x,389]],c)
   rect(x-63,375,126,84,paper,c,7,2)
   txt(x,405,'节点 '+j,24,c,570);txt(x,445,neat(values[j],2)+' °C',26,c,680)}
  tag(106,86,188,'左端 80 °C',red,26);tag(695,86,187,'右端 20 °C',blue,26)
  
  const left=points.node0[0],right=points.node4[0]
  line(left,151,right,151,ink,2.4)
  for(let j=0;j<5;j++){let x=points['node'+j][0];line(x,144,x,160,ink,2.4);txt(x,131,j*3+(j===4?" cm":""),25,ink)}
  split(472)
  if(i===0||i===3){
   measure(127,509,i?'36 W':'60 W','左端送入',red)
   txt(261,553,'+',32,ink,640)
   measure(396,509,i?'48 W':'0 W','棒内发热',teal)
   txt(531,553,'=',32,ink,640)
   measure(671,509,i?'84 W':'60 W','右端流出',blue)
  }else{
   txt(400,518,'热源开启后还在升温，不能套用稳态收支。',28,ink,620)
   txt(400,565,'中点温升　'+f(values[2]-50)+' K',31,teal,660)
  }
  desc='五个测点依次为 '+values.map(z=>neat(z)).join('、')+' 摄氏度。'
  message=['<strong>中点恰好 50 °C。</strong> 均匀、无源的一维稳态棒，等长的每一段都降温 15 K。',
   '<strong>内点第一步都升了 0.75 K。</strong> 起初等间距温降相同，邻点净导热为零。新加的热先提高本格温度。',
   '<strong>中点比发热前高 1.50 K。</strong> 靠两端的内点升得少一些，因为它们的外邻仍被固定在原温度。',
   '<strong>中点从 50 °C 升至 56 °C。</strong>'][i]
 }
 else if(key==='oven'){
  H=593;photo(0,0)
  let v=data.T[i]
  ;[0,1,2].forEach(n=>{
   let x=199+202*n,c=[red,teal,blue][n]
   lead('p'+n,[[x,167],[x,116]],c,9)
   rect(x-90,27,180,92,paper,c,8,2)
   txt(x,59,n===0?'受热面':'深 '+n+' cm',26,c,600)
   txt(x,103,v[n]+' °C',34,c,690)
  })
  lead('heater',[[86,270],[75,220]],red,6);tag(80,192,144,'加热器',red)
  tag(405,400,294,'第 '+i+' 分钟的读数',ink)
  split(449)
  let j=Math.min(i,1)
  txt(202,487,'固定时刻，比较前 1 cm',25,ink,600)
  txt(202,532,neat(data.grad[i][0]/100).replace('-','−')+' K/cm',33,red,710)
  txt(202,572,'由表面向内量',24,gray)
  line(398,468,398,579,rule,2)
  txt(598,487,'固定深度 1 cm，隔 1 分钟',25,ink,600)
  txt(598,532,'+'+neat(data.rate[j][1]*60)+' K/min',33,teal,710)
  txt(598,572,'第 '+j+' 至 '+(j+1)+' 分钟',24,gray)
  desc='第 '+i+' 分钟，深度从零到两厘米依次为 '+v.join('、')+' 摄氏度。'
  message='<strong>向右读温度降低，原地等却升高。</strong> 同一时刻从 '+v[0]+' 到 '+v[1]+' °C，用距离作分母。中间探头从 '+data.T[j][1]+' 到 '+data.T[j+1][1]+' °C，用时间作分母。'
 }
 else if(key==='cup'){
  H=602;photo(0,13)
  let p=data.loss[i],T=data.final[i],Q=data.stored[i]
  lead('sensor',[[135,193],[131,110]],teal)
  tag(134,83,244,'末温 '+T+' °C',teal,30)
  lead('heater',[[244,377],[221,400]],red)
  tag(180,410,201,'电热管',red)
  lead('water',[[185,143],[259,112],[310,96]],blue,6)
  tag(358,75,180,'水 0.2 kg',blue)
  tag(620,78,278,'加热 120 s',ink,30)
  tag(620,169,227,'电源输入',ink,28)
  lead([points.meter[0]+22,points.meter[1]-28],[[620,234],[620,189]],ink,5)
  txt(points.meter[0],points.meter[1]+10,'90 W',28,ink,740)
  if(p>0)arrow(148,266,42,266,red,5)
  tag(96,321,171,'漏热 '+p+' W',red,24)
  split(473)
  measure(128,510,'10.8 kJ','输入电功',ink);txt(264,554,'−',35,ink)
  measure(402,510,f(p*120/1000,1)+' kJ','向外散热',red);txt(540,554,'=',35,ink)
  measure(672,510,f(Q/1000,1)+' kJ','杯水储能增量',teal)
  desc='取平均漏热 '+p+' 瓦，两分钟后从 20 摄氏度升至 '+T+' 摄氏度。'
  message='<strong>杯和水一起升温 '+data.rise[i]+' K。</strong> '+(p?'净输入功率 '+(90-p)+' W。两分钟共存 '+Q+' J，除以杯和水的总热容 900 J/K。':'绝热时，电源输入的 10800 J 都留下了。算温升时还得计入杯子本身的热容。')
 }
 else if(key==='vacuum'){
  H=624;photo(0,24)
  let T=data.Tair[i],qh=data.conv[i],q=data.required[i],rad=data.rad
  tag(173,41,303,i===1?'高真空':'空气 '+T+' K',blue,29)
  tag(580,41,379,'周围表面保持 300 K',ink,27)
  lead('motor',[[659,169],[673,144]],gray,6)
  tag(671,120,169,'真空泵',gray)
  tag(285,229,160,'320 K',red,32)
  tag(99,145,164,'净辐射',red,27)
  let d='M204 194';for(let j=0;j<4;j++)d+='q-11 -18 -22 0 t-22 0'
  path(d,red,4);arrow(31,194,10,194,red,4)
  if(qh>0)arrow(201,283,49,283,blue,5)
  if(qh<0)arrow(49,283,201,283,blue,5)
  if(qh===0)line(49,283,198,283,gray,2,'4 8')
  tag(105,332,188,qh===0?'对流忽略':'对流',blue,25)
  tag(451,419,353,'恒温板　供电 '+f(q,1)+' W',ink,26)
  split(481)
  measure(135,526,neat(qh,1).replace('-','−')+' W','对流向外',blue);txt(266,572,'+',34)
  measure(402,526,f(rad,1)+' W','净辐射向外',red);txt(538,572,'=',34)
  measure(669,526,f(q,1)+' W','所需电功率',ink)
  desc=(i===1?'高真空中':'空气 '+T+' 开尔文时')+'维持板面 320 K 需要 '+f(q,1)+' 瓦。'
  message=['<strong>两条路同时带走热量。</strong> 空气和周围表面都比板冷，电源需补回两项散热。',
  '<strong>抽气后还要补约 54.1 W。</strong> 气体导热和对流可忽略，板和周围表面仍能隔着真空交换辐射。',
  '<strong>热空气向板送入 30 W。</strong> 净辐射仍向外带走约 54.1 W，电源补充差额 24.1 W。'][i]
 }
 else if(key==='square'){
  H=632;photo(0,21)
  let [x0,y0]=points.lefttop,[x1,y1]=points.rightbottom,w=x1-x0,h=y1-y0
  const map=(a,b)=>[x0+w*a,y1-h*b]
  const ramp=[[40,98,158],[53,151,183],[113,192,178],[254,222,141],[225,129,65],[174,57,22]]
  function col(T){const s=Math.min(5,Math.max(0,(T-20)/10)),a=Math.min(4,Math.floor(s));return 'rgb('+ramp[a].map((p,j)=>Math.round(p+(s-a)*(ramp[a+1][j]-p))).join(',')+')'}
  // 取 MATLAB 求解得到的 51 × 51 个采样节点，矩形色块按相邻四点均值上色。
  for(let j=0;j<50;j++)for(let l=0;l<50;l++){
   let v=(data.field[j][l]+data.field[j+1][l]+data.field[j][l+1]+data.field[j+1][l+1])/4
   const [x,y]=map(l/50,(j+1)/50)
   rect(x,y,w/50+.7,h/50+.7,col(v))
  }
  rect(x0,y0,w,h,'none',ink,0,2)
  tag(400,38,321,'顶边中点 70 °C',red,28)
  let lower=points.bottom
  lead('bottom',[[400,430]],blue,6)
  tag(400,444,254,'底边 20 °C',blue,26)
  lead('cool',[[184,196],[135,172]],blue,6)
  tag(118,154,202,'左边 20 °C',blue,26)
  lead([550,218],[[635,186],[671,169]],blue,6)
  tag(684,149,205,'右边 20 °C',blue,26)
  // 等温线由解析式定位，和数值色图互检，温度升高时等温线收向顶边。
  for(let v of [30,40,50,60]){
   let d=''
   for(let j=1;j<250;j++){let a=j/250,b=Math.asinh((v-20)*Math.sinh(Math.PI)/(50*Math.sin(Math.PI*a)))/Math.PI
    if(b<=1)d+=(d?'L':'M')+map(a,b).join(' ')}
   path(d,paper,1.95,'6 4')
  }
  let x=data.cx[i],y=data.cy[i],T=data.T[i],pt=map(x,y)
  lead(pt,[[557,320],[647,320]],ink,10)
  tag(681,321,194,f(T)+' °C',ink,30)
  txt(111,275,'温度 / °C',26,ink,600)
  for(let z=0;z<100;z++)rect(30+1.6*z,301,2.6,22,col(20+.5*z))
  txt(33,358,'20',24,blue);txt(188,358,'70',24,red)
  split(476)
  txt(400,521,'测点距左边 '+neat(20*x)+' cm，距底边 '+neat(20*y)+' cm',28,ink,620)
  txt(400,561,'虚线为 30、40、50、60 °C 等温线',26,gray)
  txt(400,600,'由下往上，越来越靠近顶边加热区',25,gray)
  desc='读得温度 '+f(T)+' 摄氏度。等温线向顶部中心聚拢。'
  message=['<strong>左移 5 cm，温度降到 '+f(T)+' °C。</strong> 离左侧冷边更近，热更容易从侧面传出去。',
   '<strong>中心只有 '+f(T)+' °C。</strong> 若忽略左右两边，按上下两点连直线会算出 45 °C，高估约 15 K。',
   '<strong>从中心向上 5 cm，升到 '+f(T)+' °C。</strong> 离加热区更近，经过的等温线越密，局部温度变化越快。'][i]
 }

 else if(key==='touch'){
  H=578;photo()
  let cold=data.sample[i],v=data.interface[i],airLabel='两试块初温 33 °C'
  for(let j of [0,1]){
   let cx=[209,587][j],p=points['face'+j],c=j?teal:blue
   lead('hot'+j,[[j?708:92,164],[j?708:92,114]],red,6)
   tag(j?646:154,93,273,'模拟皮肤 33 °C',red,26)
   lead('face'+j,[[cx,336],[cx,382]],c,8)
   tag(cx,400,299,'接触处 '+f(v[j])+' °C',c,29)
   if(cold!==33){let a=j?658:130,b=j?261:252;arrow(a,cold<33?b-35:b+35,a,cold<33?b+35:b-35,red,5)}
  }
  tag(391,37,280,'两种样品初温相同',ink,26)
  split(447)
  measure(200,486,cold+' °C','左侧金属初温',blue);measure(602,486,cold+' °C','右侧木料初温',teal)
  desc='两样品都为 '+cold+' 摄氏度，金属接触处 '+f(v[0])+' 摄氏度，木材接触处 '+f(v[1])+' 摄氏度。'
  message=i===2?'<strong>三种材料全都处在 33 °C。</strong> 没有温差，就没有净热流。导热能力强，不能凭空使物体降温。':
  i===3?'<strong>热流方向反过来了。</strong> 两种样品都比模拟皮肤热，金属一侧接触温度更高。':'<strong>两处接触温度相差 '+f(v[1]-v[0])+' K。</strong> 金属更能把热从接触处带走，模拟皮肤接触金属的一面温度更低。'
 }

 else if(key==='annular'){
  H=600;photo(0,0)
  lead('shaft',[[215,111],[139,102]],red,8)
  tag(145,80,241,'管壁 80 °C',red,27)
  tag(649,63,242,'空气 20 °C',blue,28)
  lead('outer',[[99,218],[99,269]],gray)
  tag(108,293,196,'外缘绝热',gray,26)
  lead('face',[[172,380],[164,389]],ink,6);tag(168,411,284,'环肋厚度 1 mm',ink,26)
  arrow(501,207,612,185,red,6,16);txt(667,152,'径向导热',26,red,660)
  arrow(248,232,248,155,blue,5);arrow(498,353,498,421,blue,5)
  tag(402,415,157,'两面散热',blue,25)
  for(let j=0;j<5;j++){let [x,y]=points['rad'+j];dot(x,y,j===i?red:ink,j===i?10:6)}
  let [x,y]=points['rad'+i]
  lead([x,y],[[633,y],[698,371]],red,10);tag(679,390,207,f(data.T[i])+' °C',red,30)
  split(456)
  txt(29,494,'从管轴量半径',26,ink,580,'start');txt(773,494,'半径 10 至 30 mm 分四段',25,gray,540,'end')
  for(let j=0;j<5;j++){
   let x=90+155*j
   if(j===i)rect(x-69,508,138,83,'#fff2df',red,6)
   txt(x,538,neat(data.rmm[j],0)+' mm',25,ink,550)
   txt(x,577,f(data.T[j])+'°C',27,j===i?red:teal,660)
  }
  desc='四个等长区间。根部 80 摄氏度，当前半径 '+neat(data.rmm[i])+' 毫米处 '+f(data.T[i])+' 摄氏度。'
  message='<strong>半径 '+neat(data.rmm[i])+' mm 处约 '+f(data.T[i])+' °C。</strong> '+['根部由管壁补热。这里的半径从管轴起量，肋长则从管外壁量起。','第一段降温最多。除了截面较小，这里还要送出维持整个外侧肋面散热的功率。','到半径 20 mm 处，肋片已走过一半长度，但温降远超过总温降的一半。','越靠近外缘，剩余的散热面积越小，沿半径还要传送的热也越少。','绝热外缘不从窄端面放热，最外环的上、下两面仍向空气放热。'][i]
 }

 else if(key==='windplate'){
  H=718;photo(0,-10)
  tag(129,47,226,'空气 10 °C',blue,28)
  tag(228,139,149,'4 m/s',blue)
  for(let p of [178,202])arrow(151,p,281,p+5,blue,5,17)
  for(let j=0;j<3;j++){
   let [x,y]=points['p'+j],px=[326,479,677][j],col=i==j?red:ink
   lead([x,y],[[x-20,y-22],[x-20,117],[px,85]],col,i===j?10:6)
   tag(px,62,j==0?135:155,'ABC'[j]+' '+[75,150,300][j]+' mm',col,24,i===j?'#ffefd8':paper)
  }
  lead('origin',[[161,332],[123,332]],ink,6);tag(97,350,167,'前缘 x = 0',ink,24)
  lead('surface',[[351,322],[355,333]],red,6);tag(370,352,212,'等温板 30 °C',red,26)
  tag(671,355,226,'探头高 1 mm',teal,25)
  split(392)
  const idx=20,u=data.flow[i][idx],temp=data.airT[i][idx]
  for(let j=0;j<2;j++){
   let x0=80+398*j,base=643,ww=264,bh=157,arr=j?data.airT[i]:data.flow[i],c=j?red:blue
   let X=v=>x0+ww*(j?(v-10)/20:v/4),Y=v=>base-bh*v/7
   txt(x0+156,427,(j?'温度 '+f(temp)+' °C':'速度 '+f(u)+' m/s'),29,c,650)
   for(let y of [1,4,7]){
    line(x0,Y(y),x0+ww,Y(y),y===1?teal:rule,y===1?2.5:1.4,y===1?'6 6':'')
    txt(x0-21,Y(y)+7,y,21,ink)
   }
   line(x0,base-bh-4,x0,base,ink,2);line(x0,base,x0+ww+5,base,ink,2)
   for(let x of j?[10,20,30]:[0,2,4])txt(X(x),base+27,x,23,ink)
   path(arr.slice(0,141).map((v,n)=>(n?'L':'M')+X(v)+' '+Y(n*.05)).join(' '),c,4)
   dot(X(arr[idx]),Y(1),c,8)
   txt(x0+132,704,j?'空气温度 / °C':'水平速度 / (m/s)',23,ink)
  }
  txt(14,456,'距板 / mm',21,gray,530,'start');txt(413,456,'距板 / mm',21,gray,530,'start')
  desc='前缘后 '+data.x[i]*1000+' 毫米处，离壁 1 毫米，速度 '+f(u)+' 米每秒、温度 '+f(temp)+' 摄氏度。'
  message='<strong>'+['A','B','C'][i]+' 点 '+f(u)+' m/s，'+f(temp)+' °C。</strong> '+['最靠近前缘，受壁面减速和加热的影响较浅。','同样离板 1 mm，B 点空气比 A 点流得更慢，温度更高。','从 A 到 C，沿程距离增至四倍，速度层与热层的 99% 厚度均变为两倍。'][i]
 }
 else if(key==='tubebank'){
  H=668;photo()
  let col=i===2?blue:teal
  tag(136,36,240,['顺排','叉排','叉排'][i]+' · 纵距 '+[30,30,20][i]+' mm',ink,23)
  tag(662,36,242,'管外径 20 mm',ink,25)
  tag(99,95,172,'来流 3 m/s',blue,25)
  arrow(24,223,points.entry[0]-17,223,blue,5,18)
  arrow(points.exit[0]+4,223,772,223,blue,5,18)
  const size=(u,v,c,dash='')=>{let p=points[u],q=points[v];line(...p,...q,paper,10);line(...p,...q,c,5,dash);for(let a of [p,q])dot(...a,c,4)}
  size('cross-1','cross1',teal)
  if(i)for(let s of [-1,1])size('diaga'+s,'diagb'+s,red,'6 3')
  tag(689,306,173,'沿管轴看',gray,23)
  let dx=points.t00[0]-44, y0=points.t01[1], y1=points.t00[1]
  for(let y of [y0,y1])line(dx,y,dx+44,y,gray,2,'3 4')
  line(dx,y0,dx,y1,gray,2);for(let y of [y0,y1])line(dx-5,y,dx+5,y,gray,3)
  txt(dx-12, y0-16,'40 mm',22,ink,630)

  lead('rdiam1',[[656,107],[658,58]],ink,4)
  line(117,336,173,336,teal,6);txt(143,376,'直缝',24,teal)
  if(i){line(641,371,691,371,red,6,'6 4');txt(667,406,'两条斜缝',23,red)}
  split(444)
  const row=(y,lab,len,c,winner)=>{
   txt(18,y,lab,24,c,580,'start')
   if(len){
    rect(208,y-22,len*10.3,27,c,'none',3)
    txt(570,y,neat(len)+' mm',24,c,650,'start')
    if(winner)txt(761,y,'最窄',22,ink,660)
   }else txt(315,y,'顺排不比较斜缝',23,gray)
  }
  row(487,'直缝总宽',20,teal,i!=2)
  row(542,'两斜缝合宽',i===0?0:2*data.slant[i]*1000,red,i===2)
  rect(15,566,770,90,'#eef5f3','none',7)
  txt(36,602,'每横向节距 40 mm',25,ink,560,'start')
  txt(36,636,'取较小的通宽换算',24,gray,520,'start')
  txt(774,621,'最窄处 '+neat(data.maxU[i])+' m/s',31,col,660,'end')
  desc=['顺排','稀疏叉排','紧密叉排'][i]+'，每横向节距通宽 '+neat(data.free[i]*1000)+' 毫米，间隙速度 '+neat(data.maxU[i])+' 米每秒。'
  message='<strong>横向一个节距的流量不变，3 × 40 ÷ '+neat(1000*data.free[i])+' ≈ '+f(data.maxU[i])+' m/s。</strong> '+['同列两管之间留 20 mm。','错开后斜缝合宽大于直缝，直缝仍控制流速。','两条斜缝共同过流，只量一条会把速度算成两倍。'][i]
 }
 else if(key==='condense'){
  H=639;photo()
  const j=data.ix[i]-1,p=points['film'+i],x=data.x[j]*1000
  tag(635,43,299,'饱和蒸气 100 °C',red,27)
  lead('metal',[[249,203],[159,178]],blue,6);tag(118,159,209,'冷壁 98 °C',blue,25)
  tag(149,47,231,'水冷铜壁剖面',ink,25)
  lead('inlet',[[101,244],[101,279]],teal,6);tag(104,301,189,'冷水入口',teal,23)
  arrow(355,139,285,139,red,5,18);line(364,139,535,139,red,2,'5 5');txt(642,147,'热流向冷壁',24,red)
  arrow(399,163,399,272,teal,5,15)
  txt(520,224,'液膜向下流',25,teal)
  for(let m=0;m<3;m++){
   let [a,b]=points['film'+m],c=m==i?red:ink
   line(...points['cold'+m],a,b,c,3)
   dot(a,b,c,m==i?9:5);let u=463,v=[87,186,293][m]
   line(a+7,b,u-19,v-7,c,2.2,'5 5')
   txt(u,v,'ABC'[m],23,c,650)
  }
  tag(646,290,275,'距顶部 '+neat(x)+' mm',red,26)
  lead('pan',[[575,366],[602,366]],teal,6);tag(675,371,171,'接水皿',teal,24)
  split(447)
  txt(35,486,'位置 '+('ABC'[i]),24,ink,540,'start')
  txt(769,486,'同一时刻，沿竖壁向下比较',24,gray,520,'end')
  measure(123,536,f(data.delta[j]*1e6)+' μm','膜厚',teal)
  measure(393,536,f(data.q[j]/1e3),'局部热流密度',red)
  measure(668,536,f(data.minute[j],3),'流过横线的凝液',blue)
  txt(393,617,'kW/m²',23,red);txt(668,617,'g/min',23,blue)
  desc='距顶 '+neat(x)+' 毫米处膜厚 '+f(data.delta[j]*1e6)+' 微米，局部热流密度 '+f(data.q[j]/1000)+' 千瓦每平方米。'
  message='<strong>'+['上游刚开始铺膜，导热路程短。','从 A 到 B，膜厚增至约 1.41 倍。','接水皿每分钟收到约 1.096 g 凝液。'][i]+'</strong> '+['这里每平方米传热较多，但上方只有 2.5 mm 在给它供液。','局部热流密度减小，流过 B 的凝液也包含上游来液。','A 至 C 液膜增厚，局部热流密度由 '+f(data.q[24]/1000)+' 降到 '+f(data.q[199]/1000)+' kW/m²。整壁功率 '+f(data.release[199])+' W。'][i]
 }
 else if(key==='spectrometer'){
  H=703;photo(12,-51,776)
  lead('emitter',[[149,81],[137,58]],teal,7);tag(142,35,254,'黑体炉 '+data.T[i]+' K',teal,27)
  lead('device',[[664,122],[676,66]],ink);tag(667,44,197,'光谱仪',ink,27)
  arrow(...points.target,...points.detector,red,5,14)
  lead('target',[[361,235],[402,255]],red,6);tag(403,272,189,'腔体小孔',red,25)
  split(361)
  const base=613,U=[35,250,1100][i],X=l=>83+17.8*l,Y=q=>base-178*q/U,col=teal
  const pts=data.lam.map((l,j)=>[l,data.emission[i][j]]).filter(v=>v[0]<=25)
  const pathpts=arr=>arr.map(([a,b])=>'L'+X(a)+' '+Y(b)).join('')
  txt(28,402,'光谱辐射力 / [W/(m²·μm)]',24,ink,570,'start')
  for(let y of [0,U]){
   line(83,Y(y),528,Y(y),rule,1.8);txt(72,Y(y)+7,y,21,ink,530,'end')
  }
  add('<path d="M'+X(8)+' '+base+pathpts(pts.filter(q=>q[0]>=8&&q[0]<=13))+'L'+X(13)+' '+base+'Z" fill="#ffdfa3"/>')
  for(let l of [8,13]){let n=l*10-1;line(X(l),base,X(l),Y(pts[n][1]),red,2.5,'5 4')}
  path('M83 '+base+pathpts(pts),teal,4)
  dot(X(data.peak[i]),Y(data.plotPeak[i]),teal,6)
  for(let l of [0,4,8,13,20,25])txt(X(l),643,l,23,[8,13].includes(l)?red:ink,590)
  line(83,Y(U),83,base,ink,2);line(83,base,528,base,ink,2)
  txt(300,686,'波长 / μm',24)
  txt(667,407,'谱峰位置',24,col);txt(667,449,neat(data.peak[i])+' μm',29,col,640)
  rect(554,477,229,183,'#fff0d7','none',9)
  txt(668,513,'8–13 μm',26,red);txt(668,560,f(data.band[i]),33,red,660)
  txt(668,597,'W/m²',24,red);txt(668,637,'占 '+f(data.bandFraction[i]*100)+'%',26,ink)
  txt(668,691,'纵轴随温度变，比较读数',21,gray,570)
  desc=data.T[i]+' K 黑体，波长谱峰 '+f(data.peak[i])+' 微米，8 至 13 微米占 '+f(100*data.bandFraction[i])+'%。'
  message='<strong>全谱 '+f(data.total[i])+' W/m²，阴影波段 '+f(data.band[i])+' W/m²。</strong> '+['谱峰在带内，全谱还包括图外的长波。','谱峰移到阴影左边，带内份额几乎不变。','带内辐射力是 300 K 时的约 12 倍，占比却从 32.22% 降至 24.04%。'][i]
 }
 else if(key==='shield'){
  H=641;photo()
  let n=[-1,0,1,3,4][i],q=i?data.q[n]:data.q0
  lead('temp-1',[[90,197],[90,148]],red);tag(92,133,155,'500 K',red,29)
  lead('temp1',[[679,245],[710,218]],blue);tag(704,202,155,'300 K',blue,29)
  if(i){
   tag(402,141,202,'屏 '+f(data.Ts[n],1)+' K',teal,26)
   arrow(...points['gap-1'],349,208,red,6,18);arrow(449,219,...points.gap1,red,6,17)
   tag(405,282,208,'两面 ε = '+f(data.em[n]),teal,25)
  }else{
   arrow(...points['gap-1'],...points.gap1,red,6,18);tag(388,134,174,'无屏真空',teal,26)
  }
  tag(418,388,251,'净辐射方向 →',red,26)
  split(448)
  for(let [j,amount,name,col] of [[0,data.q0,'无屏',ink],[1,q,i?'有屏':'当前',teal]]){
   let y=515+j*69;txt(101,y+10,name,26,col,650,'end');rect(124,y-17,395,34,'#eef3f3',rule,4)
   rect(124,y-17,395*amount/data.q0,34,col,'none',4)
   txt(765,y+10,f(amount)+' W/m²',28,col,650,'end')
  }
  txt(400,482,'净热流密度',23,ink)
  desc='两黑板间'+(i?'插入两面发射率为 '+f(data.em[n])+' 的屏':'无屏')+'，净热流密度 '+f(q)+' W/m²。'
  message='<strong>净功率 '+f(q*data.area)+' W</strong>，'+(i?'为无屏时的 '+neat(100*q/data.q0)+'%。屏两侧的净功率相同。':'等于净热流密度乘 0.25 m²。')
 }
 else if(key==='exchanger'){
  H=734
  let r=data.run[i],p=r.sign>0,c=p?-1:1
  photo(0,-12)
  arrow(...points['h-1'],...points.h1,red,6,18)
  arrow(...points['c'+c],...points['turn'+c],blue,5,15);arrow(...points['turn'+c],...points['turn'+(-c)],blue,5,15);arrow(...points['turn'+(-c)],...points['c'+(-c)],blue,5,15)
  for(let s of [-1,1]){
   let v=s===c?'冷入 20 °C':'冷出 '+f(r.coldOut)+' °C'
   tag(points['c'+s][0],39,231,v,blue,25)
   let x=s<0?147:654,y=s<0?358:372
   lead('h'+s,[[s<0?57:744,y-17]],red,6)
   tag(x,y,238,s<0?'热入 100 °C':'热出 '+f(r.hotOut)+' °C',red,25)
  }
  txt(400,50,(i>=2?'积垢':'洁净')+(p?'顺流':'逆流'),27,ink,660)
  split(408)
  txt(30,450,'温度 / °C',25,ink,620,'start');txt(395,450,'热侧实线 →',25,red,590);txt(655,450,p?'冷侧虚线 →':'冷侧虚线 ←',25,blue,590)
  const X=x=>104+610*x,Y=v=>636-1.91*(v-20)
  for(let j of [20,60,100]){line(X(0),Y(j),X(1),Y(j),rule,2,'6 6');txt(85,Y(j)+9,j,24,ink,550,'end')}
  line(X(0),Y(100),X(0),Y(20),ink,2);line(X(0),Y(20),X(1),Y(20),ink,2)
  for(let [arr,col,dash]of [[r.hot,red,''],[r.cold,blue,'13 8']]){
   path('M'+arr.map((v,j)=>X(data.s[j])+' '+Y(v)).join('L'),col,4.8,dash)
   for(let j of [0,100])dot(X(data.s[j]),Y(arr[j]),col,5.5)
  }
  for(let x of [0,.5,1])txt(X(x),676,x*100+'%',24)
  txt(400,716,'沿热流体流向的累计面积比例',25)
  desc=(p?'顺流':'逆流')+'，热入口在左，冷入口在'+(p?'左':'右')+'。热出口 '+f(r.hotOut)+' °C，冷出口 '+f(r.coldOut)+' °C。'
  message='<strong>总热导 '+neat(r.UA)+' kW/K，传热 '+f(r.power)+' kW。</strong> '+(p?'右端温差仅 '+f(r.hotOut-r.coldOut)+' K。':'左端差 '+f(data.hotIn-r.coldOut)+' K，右端差 '+f(r.hotOut-data.coldIn)+' K。')
 }
 else if(key==='diffusion'){
  H=682;photo()
  let n=i*25,pt=[points.p0[0],points.p0[1]+(points.p2[1]-points.p0[1])*n/100]
  arrow(...points.in,...points.out,blue,5,13);txt(661,47,'载气扫过管口',25,blue,580)
  arrow(272,259,272,122,teal,6,16)
  lead('supply',[[93,319],[93,288]],teal);tag(98,265,143,'补液',teal,25)
  lead('base',[[454,389]],red);tag(500,389,145,'供热',red,25)
  line(306,pt[1],408,pt[1],ink,3,'5 4');dot(...pt,ink,6.4)
  tag(153,181,177,'A 向上 ↑',teal,25)
  for(let j of [0,1,2]){
   let p=points['rim'+j],y=p[1]+9
   txt(518,y,['液面','中点','膜顶'][j],25,ink,560,'start')
   txt(781,y,'A 占 '+f(data.y[50*j]*100)+'%',26,teal,640,'end')
  }
  tag(602,342,316,'距液面 '+neat(n/10)+' mm',ink,25)
  split(445)
  txt(400,483,'选定截面的 B 通量 / [mmol/(m²·s)]',25,ink,620)
  let u=f(1000*data.Badv[n],3)
  arrow(126,516,126,601,blue,6,15);arrow(395,601,395,516,red,6,15)
  txt(233,548,'扩散',25,blue);txt(233,596,'−'+u,30,blue,630)
  txt(491,548,'整体搬运',25,red);txt(491,596,'+'+u,30,red,630)
  txt(680,548,'总通量',25,teal);txt(680,596,'0',30,teal,650)
  txt(400,655,'A 的总通量始终为 '+f(data.N*1000,3)+' mmol/(m²·s)',25,teal,650)
  desc='在 '+neat(n/10)+' mm 处，A 的摩尔分数 '+f(data.y[n],5)+'。B 的扩散和整体搬运等值反向。'
  message='<strong>A 的摩尔分数 '+f(data.y[n],5)+'。</strong> B 在扩散，但两股通量相加为零。'
 }
 else if(key==='layout'){
  H=763
  const z=data.design[(i%2?data.B:data.A)[0]-1],j=i>=2?0:3
  photo(69,-5,651)
  lead('sink',[[100,136]],blue,7);tag(104,116,155,'20 °C',blue,26)
  tag(...points.c1,123,'0.6 W',red,24)
  tag(...points.c5,123,'0.4 W',red,24)
  tag(653,46,193, '方案 '+(i%2?'B':'A'),i%2?teal:red)
  if(i%2)rect(584,39,14,14,teal);else dot(584,46,red,9)
  txt(679,324,i>=2?'每块 1 格':'每块 8 × 8 格',23)
  split(365)
  for(let [x,e,n]of [[57,data.design[data.A[0]-1],'A'],[442,data.design[data.B[0]-1],'B']]){
   for(let [r,row] of e.high.entries())for(let [c,v]of row.entries())rect(x+c*23,372+r*23,22,22,v?'#B3653D':'#f3f3ec','#38434d',0,1)
   if(n==='A')dot(x+84,396,red,9);else rect(x+77,389,14,14,teal)
   txt(x+196,404,n+'  峰值 '+f(e.peak[j])+' °C',25,n==='A'?red:teal,620)
   add(tempBoard(e,i>=2,x,436,306))
   txt(x+153,678,'平均 '+f(e.mean[j])+' °C',26,ink,620)
  }
  txt(124,728,'温度 / °C',24,ink);txt(222,728,'20',24,blue)
  for(let j=0;j<80;j++)rect(252+j*3.12,707,4,23,boardTint(20+j/79*25))
  txt(532,728,'45',24,red);txt(671,728,'黑圈标峰值',24,ink)
  desc='方案 '+(i%2?'B':'A')+' 峰值温度 '+f(z.peak[j])+' °C，平均 '+f(z.mean[j])+' °C。'
  message='<strong style="color:'+(i%2?teal:red)+'">'+(i%2?'B 峰值较低，合格。':'A 平均温度较低，但热点超温。')+'</strong> '+(i%2?'右下热源接入高导热通道。':'右下热源仍在低导热块里。')
 }
 /* TRANSPORT */
 if(!desc)throw Error('未定义装置 '+key)
 holder.innerHTML='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 '+H+'" role="img" aria-label="'+desc+'">'+src+top+'</svg>'+slimPanel(key,k,i,data,desc)
 response.innerHTML=message
 window.fitQuantities(response)
 for(let [j,b] of bts.entries())if(j<buttons.length)b.setAttribute('aria-pressed',i===j)
 panel.dataset.state=i
 }
 menu.innerHTML='<span class="adj">'+prompt+'</span>'
 for(let [j,s] of [...buttons,'复原'].entries()){
  const b=document.createElement('button')
  b.type='button';b.textContent=s;menu.append(b);bts.push(b)
  b.onclick=()=>{const reset=j>=buttons.length;draw(reset?start:j);panel.dispatchEvent(new CustomEvent('devicechange',{detail:{reset}}))}
 }
 draw(start)
}
document.querySelectorAll('[data-lab]').forEach(prepare)
})()


// 时间索引只跳转到指定帧，便于先独立观察。不会自动播放或请求外部资源。
;(()=>{
 const clips=Array.from(document.querySelectorAll('.clip'))
 const jump=()=>{
  const box=document.getElementById(location.hash.slice(1))
  if(!box||!box.matches('.clip'))return
  box.open=true;requestAnimationFrame(()=>box.scrollIntoView({block:'start'}))
 }
 for(let box of clips){
  let v=box.querySelector('video'),t=box.querySelector('.transcript'),k=box.closest('.labunit').dataset.lab
  v.muted=true
  const layout=matchMedia('(max-width:829px)'),widePoster=v.getAttribute('poster')
  let lastResume=null
  function chooseMedia(){
   const phone=layout.matches,src=phone?v.dataset.phone:v.dataset.wide
   v.classList.toggle('portrait',phone)
   if(v.getAttribute('src')===src)return
   const pos=v.currentTime||0,playing=!v.paused
   if(lastResume)v.removeEventListener('loadedmetadata',lastResume)
   v.pause();v.poster=phone?v.dataset.poster:widePoster
   v.setAttribute('src',src)
   if(pos>0||playing){
    lastResume=()=>{v.currentTime=pos;if(playing&&box.open)v.play().catch(()=>{})}
    v.addEventListener('loadedmetadata',lastResume,{once:true});v.load()
   }
  }
  chooseMedia()
  layout.addEventListener('change',chooseMedia)
  // 将播放条放在画面下方，读者暂停时能完整读到结论和单位。不能初始化时保留系统控件。
  const frame=document.createElement('div'),bar=document.createElement('div')
  frame.className='filmFrame';bar.className='playbar'
  bar.innerHTML='<button type="button" class="toggle">播放</button><input type="range" min="0" step="0.1" value="0" aria-label="短片进度（秒）"><span class="clock"></span><button type="button" class="talk" aria-pressed="false">开启讲解</button><button type="button" class="full">全屏</button><label class="volume" hidden>讲解音量<input type="range" aria-label="讲解音量" min="0" max="100" step="1" value="100"></label>'
  v.before(frame);frame.append(v,bar)
  const play=bar.querySelector('.toggle'),slide=bar.querySelector('input'),watch=bar.querySelector('.clock'),full=bar.querySelector('.full')
  const voice=bar.querySelector('.talk'),volume=bar.querySelector('.volume'),gain=volume.querySelector('input')
  // iOS 等环境可能禁止网页设置单个媒体音量，仍可用静音切换和设备音量键。
  let adjustable=false
  try{v.volume=.8;adjustable=Math.abs(v.volume-.8)<.001}catch{}
  function audioStatus(){
   const enabled=!v.muted
   voice.textContent=enabled?'关闭讲解':'开启讲解'
   voice.setAttribute('aria-pressed',String(enabled))
   volume.hidden=!enabled||!adjustable
   gain.value=Math.round(v.volume*100)
   gain.setAttribute('aria-valuetext',gain.value+'%')
  }
  voice.onclick=()=>{
   if(v.muted&&v.volume===0&&adjustable)v.volume=.8
   v.muted=!v.muted;audioStatus()
  }
  gain.oninput=()=>{if(adjustable)v.volume=+gain.value/100;audioStatus()}
  v.addEventListener('volumechange',audioStatus)
  v.addEventListener('loadedmetadata',audioStatus)
  audioStatus()
  const len=+box.querySelector('summary').textContent.match(/(\d+) 秒/)[1]
  const hms=z=>Math.floor(z/60)+':'+String(Math.floor(z)%60).padStart(2,'0')
  slide.max=len
  const sync=()=>{
   const label=v.ended?'重播':v.paused?'播放':'暂停'
   if(play.textContent!==label)play.textContent=label
   slide.value=Math.min(len,v.currentTime)
   watch.textContent=hms(v.currentTime)+' / '+hms(len)
   slide.setAttribute('aria-valuetext',watch.textContent)
  }
  const fallback=()=>{bar.hidden=true;v.controls=true}
  const toggle=()=>{if(v.controls)return;if(v.paused)v.play().catch(e=>{if(e.name!=='AbortError')fallback()});else v.pause()}
  const seek=time=>{
   v.pause()
   // 拖动时立即更新计时和读屏文字。实际解码完成后再按媒体时间对齐。
   const applyTime=()=>{v.currentTime=time;sync()}
   if(v.readyState)applyTime()
   else{v.addEventListener('loadedmetadata',applyTime,{once:true});v.load()}
  }
  play.onclick=toggle;v.onclick=toggle
  slide.oninput=()=>seek(+slide.value)
  for(let event of ['play','pause','ended','timeupdate','loadedmetadata','seeked','emptied'])v.addEventListener(event,sync)
  if(frame.requestFullscreen&&document.fullscreenEnabled){
   full.onclick=()=>{let q=document.fullscreenElement?document.exitFullscreen():frame.requestFullscreen();if(q?.catch)q.catch(fallback)}
   frame.addEventListener('fullscreenchange',()=>{full.textContent=document.fullscreenElement===frame?'退出':'全屏'})
  }else if(v.webkitEnterFullscreen){
   full.onclick=()=>{try{v.webkitEnterFullscreen()}catch(_){fallback()}}
  }else{full.hidden=true;bar.classList.add('noFull')}
  sync();v.controls=false
  let cues=labCaptions[k],buttons=Array.from(box.querySelectorAll('[data-seconds]'))
  const update=()=>{
   let row=cues[0],active=buttons[0]
   for(let q of cues)if(v.currentTime+.001>=q[0])row=q
   for(let b of buttons)if(v.currentTime+.001>=Number(b.dataset.seconds))active=b
   if(t.textContent!==row[1])t.textContent=row[1]
   window.fitQuantities(t)
   buttons.forEach(b=>b.setAttribute('aria-pressed',String(active===b)))
  }
  for(let event of ['timeupdate','seeked','loadedmetadata'])v.addEventListener(event,update)
  update()
  box.addEventListener('toggle',()=>{if(!box.open)v.pause()})
  v.addEventListener('play',()=>{for(let el of clips)if(el!==box)el.querySelector('video').pause()})
  for(let b of box.querySelectorAll('[data-seconds]')){
   b.onclick=()=>{
    seek(+b.dataset.seconds)
   }
  }
 }
 addEventListener('hashchange',jump)
 if(location.hash.startsWith('#play-'))jump()
 document.querySelectorAll('.labvideo').forEach(a=>a.addEventListener('click',()=>{document.getElementById(a.hash.slice(1)).open=true}))
 const open=panel=>{
  let dlg=document.createElement('dialog');dlg.className='labzoom'
  const name=panel.querySelector('.labpaper').dataset.title
  dlg.setAttribute('aria-label',name)
  dlg.innerHTML='<div><strong>'+name+'</strong><button type="button">关闭大图</button></div><div class="zoomcontent"></div><p class="zoomnote">可左右滑动查看细节。工况与打开时一致。</p>'
  dlg.querySelector('.zoomcontent').append(panel.querySelector('svg').cloneNode(true))
  dlg.querySelector('button').onclick=()=>dlg.close()
  dlg.addEventListener('close',()=>dlg.remove(),{once:true})
  document.body.append(dlg);dlg.showModal()
 }
 for(let panel of document.querySelectorAll('.labunit')){
  let button=document.createElement('button');button.className='web enlarge';button.type='button';button.textContent='放大图解'
  button.onclick=()=>open(panel);panel.querySelector('.labbase').insertBefore(button,panel.querySelector('.labbase a'))
  panel.querySelector('.apparatus').onclick=()=>open(panel)
 }
})()
