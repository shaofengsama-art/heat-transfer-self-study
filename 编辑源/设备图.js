else if(name==='dirtyfin'){
 H=249;cap='从左到右依次是内侧膜和垢、管壁、外侧膜和垢。下方三段的长度按整段热阻分配，管壁虽厚，热阻很小。'
 read=()=>{
 T(68,31,'管内');T(224,31,'金属壁');T(390,31,'肋外')
 R(127,51,17,85,'#ddc49a');R(144,51,72,85,'#d6e7df')
 for(let y of [51,94,136]){L(216,y,314,y,'#c79655','',16);L(216,y,313,y,c,'',7)}
 for(let y of [60,103])L(223,y,223,y+25,'#c79655','',14)
 arrow(20,93,115,93,hot,'',12,4);arrow(330,93,438,93,blue,'',12,4)
 let x=22
 for(let [r,col] of [[.0044,hot],[.0006,c],[.02525,blue]]){let k=416*r/.03025;R(x,171,k,19,col,'none');x+=k}
 T(230,228,'外侧约占 83%，先看气侧',blue)
 return ''
 }}
else if(name==='bafflegaps'){
 H=258;cap='沿实线箭头走，流体交替向下和向上穿过管排。圆圈是侧视示意的低速区。两板靠近，横流截面变小。'
 read=()=>{
 R(23,61,415,148,'#f0f6f5')
 for(let a of [100,228,356])L(a,61,a,157,c,'',7)
 for(let a of [164,292])L(a,110,a,209,c,'',7)
 for(let x of [130,258,386])arrow(x,177,x,85,blue,'',10,3)
 for(let x of [64,196,324])arrow(x,85,x,177,blue,'',10,3)
 for(let x of [64,192,320])P('M'+x+' 177 q34 34 66 0',blue,3)
 for(let x of [130,258])P('M'+x+' 85 q32 -34 66 0',blue,3)
 arrow(28,85,63,85,blue);arrow(386,85,433,85,blue)
 for(let x of [112,240,368])O(x,75,9,'#f4c4a6')
 T(120,33,'壳侧入口');T(340,33,'低速回流区',hot);L(358,42,368,65,hot)
 T(230,242,'折流板交替开口')
 return ''
 }}
else if(name==='structurepick'){
 H=296;cap='每条横向路线先给出一项制约和一个候选。若同时满足几项，逐一核对材料、压降、温限和清洗方法。'
 read=()=>{
 for(let [i,[q,a]] of [['颗粒、通刷','直管束'],['洁净液体','可拆板式'],['气侧需扩面','板翅式'],['小热源高热流','微通道']].entries()){
 const y=39+71*i
 R(5,y-29,206,57,'#f1f2ea','none');T(108,y+9,q)
 arrow(218,y,264,y,c,'',10)
 R(272,y-29,183,57,'#e0eeeb','none');T(363,y+9,a,c)}
 return ''
 }}
else if(name==='crosschannels'){
 H=270;cap='俯视两层流道。橙色箭头朝右，蓝色朝上，两层间有隔板。右图虚线表示同一股流体能在相邻路径间交换。'
 read=()=>{
 for(let x of [13,247]){
 T(x+100,32,x===13?'两侧不混合':'蓝侧混合')
 R(x,52,200,200,'#f7f6ed')
 for(let k of [1,2,3]){
  arrow(x+10,52+50*k,x+190,52+50*k,hot,'',11,3.5)
  arrow(x+50*k,243,x+50*k,62,blue,'',11,3.5)}
 for(let k of [75,125]){
  L(x+3,52+k,x+197,52+k,'#bd9d86','',2)
  if(x===13)L(x+k,55,x+k,249,'#8fb9bf','',2)
  else{arrow(x+k-25,52+k,x+k+25,52+k,blue,'6 3',9,3)}}
 }
 return ''
 }}
else if(['fchart','ntuHalf','ntuEqual'].includes(name)){
 H=317
 const fchart=name==='fchart',cr=name==='ntuHalf'?.5:1
 const colors=[hot,blue,'#74509c','#00715c','#8b5108','#45505b'],dash=['','10 5','3 4','12 4 2 4','15 5','5 3']
 const list=fchart?HX.ratios:HX.flows
 choices=['全部',...list.map(v=>fchart?'R = '+v:v)]
 cap=fchart?'横轴 P，纵轴 F。沿 0.8 警戒线从右向左，六条曲线的 R 依次为 0.2、0.5、1、1.5、2、4。空心点是无限面积极限，不能外推。':'横轴 NTU，纵轴效能，热容量流率比 '+cr+'。在右端从上往下读，依次为逆流、双侧不混合叉流、小侧混合叉流、'+(cr===1?'壳管、顺流。此时两种单侧混合曲线重合。':'大侧混合叉流、壳管、顺流。大小均指热容量流率。')
 read=v=>{
   let idx=choices.indexOf(v)-1,X=x=>75+352*x/(fchart?1:6),Y=y=>249-220*y
   for(let y of [0,.2,.4,.6,.8,1]){
     T(30,Y(y)+10,y)
     L(75,Y(y),427,Y(y),y===0?c:fchart&&y===.8?'#98462a':'#bbccc9',y?'4 5':'',y===.8&&fchart?2.5:1.5)
   }
   for(let x of (fchart?[0,.2,.4,.6,.8,1]:[0,1,2,3,4,5,6])){
     T(X(x),294,x);L(X(x),249,X(x),256)
   }
   L(75,29,75,249)
   let order=list.map((v,i)=>i).filter(i=>i!==idx);if(idx>=0)order.push(idx)
   for(let i of order){
     let live=idx<0||idx===i
     const points=fchart?HX.chart(list[i]):HX.ntu(i,cr)
     const s=points.map(([x,y],j)=>(j?'L':'M')+X(x).toFixed(4)+' '+Y(y).toFixed(4)).join('')
     let col=live?colors[i]:'#c1ceca'
     P(s,col,idx===i?4.5:live?3:1.6,idx===i?'':dash[i])
     if(fchart){let [p,q]=points.at(-1);L(X(p),Y(q),X(HX.pm(list[i])),249,col,'2 3',1.5);O(X(HX.pm(list[i])),249,4.5,'#fffefa')}
   }
   if(idx<0)return fchart?'R = 0.5，P = 0.50 时，F ≈ '+HX.f(.5,.5).toFixed(3)+'。':'NTU = 2 时，逆流效能约 '+HX.eff(0,2,cr).toFixed(3)+'，顺流约 '+HX.eff(5,2,cr).toFixed(3)+'。'
   if(fchart){
     let r=list[idx],p=HX.pm(r),lo=0,hi=p
     for(let i=0;i<52;i++){let m=(lo+hi)/2;if(HX.f(m,r)>.8)lo=m;else hi=m}
     O(X(lo),Y(.8),5,colors[idx])
     return 'R = '+r+'，在 P ≈ '+lo.toFixed(4)+' 时 F = 0.8。P 的极限约为 '+p.toFixed(4)+'。'
   }
   let e=HX.eff(idx,2,cr);O(X(2),Y(e),5,colors[idx])
   return list[idx]+'，NTU = 2 时效能约 '+e.toFixed(4)+'，无限面积上限约 '+HX.top(idx,cr).toFixed(4)+'。'
 }}
else if(name==='hxiterate'){
 H=308;cap='上半段共用。把算得的出口代回去，直到温度与能量残差都合格。下半段分两路，设计后还要按实际规格校核。'
 read=()=>{
 R(41,9,388,51,'#eef3ee','none');T(230,44,'猜出口温度，取物性')
 arrow(230,62,230,85)
 R(41,87,388,54,'#e2efec','none');T(230,123,'算传热系数与两侧热容量')
 for(let x of [133,347]){arrow(x,143,x,175);R(x-99,178,198,122,x===114?'#fcf0e6':'#edf2f7','none')}
 T(133,212,'设计',hot);T(347,212,'校核',blue)
 T(133,252,'定负荷');T(347,252,'定面积')
 T(133,288,'算面积');T(347,288,'算负荷');P('M446 242H454V34H439',c,2,'4 2');arrow(448,34,431,34)
 P('M33 242H15V34H19',c,2,'4 2');arrow(17,34,39,34)
 return ''
 }}
