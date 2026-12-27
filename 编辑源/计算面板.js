// 输入即算。只显示当前工况真正需要的数据，换方法时保留之前的填写。
;(()=>{
 const el=(tag,t,cls)=>{
  const a=document.createElement(tag)
  if(t)a.textContent=t
  if(cls)a.className=cls
  return a
 }
 const pretty=(n,p=5)=>{
  if(!Number.isFinite(n))throw Error('数值超出范围，请检查量级与单位。')
  if(n!==0&&(Math.abs(n)<.001||Math.abs(n)>=1e6))return n.toExponential(4).replace('e+','e').replace('-', '−')
  return String(Number(n.toFixed(p))).replace('-', '−')
 }
 const pct=n=>pretty(n*100,3)+'%'
 function mount(key,title,topic,fields,run){
  const root=document.getElementById('calc-'+key)
  if(!root)return
  const switcher=el('button',title,'calcTitle')
  const panel=el('div',null,'calcPad'),grid=el('div',null,'calcFields'),output=el('div',null,'calcAnswer')
  const inputs={},rows={},names={}
  const reset=el('button','恢复例值'),bar=el('div',null,'toolLine')
  const a=el('a','回看 §'+topic);a.href='#s'+topic
  bar.append(reset,a)
  panel.id='fields-'+key
  switcher.setAttribute('aria-controls',panel.id)
  switcher.type=reset.type='button'
  output.setAttribute('role','status')
  output.setAttribute('aria-atomic','true')
  panel.append(grid,bar,output);root.append(switcher,panel)
  function expand(yes){
   panel.hidden=!yes
   switcher.setAttribute('aria-expanded',String(yes))
  }
  expand(false)
  switcher.onclick=()=>expand(panel.hidden)
  const direct=()=>{if(location.hash==='#'+root.id)expand(true)}
  addEventListener('hashchange',direct);direct()
  document.addEventListener('click',e=>{if(e.target.closest('a')?.hash==='#'+root.id)expand(true)})
  const put=(name,value)=>{names[name].textContent=value}
  const data={}
  function read(k,on=true){
   const node=inputs[k]
   rows[k].hidden=!on;node.disabled=!on
   if(!on)return
   const raw=node.value.normalize('NFKC').replace(/−/g,'-').trim(),v=Number(raw)
   if(!/^[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?$/.test(raw)||!Number.isFinite(v)){
    node.setAttribute('aria-invalid','true')
    data.invalid ||= '请核对「'+names[k].textContent+'」的数值。'
   }
   return data[k]=v
  }
  function item(label,value,unit='',p=5){
   const row=el('div',null,'calcRow')
   row.append(el('span',label),el('strong',(typeof value==='string'?value:pretty(value,p))+(unit?' '+unit:'')))
   output.append(row)
  }
  function note(t){output.append(el('p',t))}
  function check(){if(data.invalid)throw Error(data.invalid)}
  function refresh(){
   for(const name of Object.keys(data))delete data[name]
   for(const input of Object.values(inputs))input.removeAttribute('aria-invalid')
   output.replaceChildren();output.classList.remove('warning')
   try{
    run({put,read,item,note,check,data})
   }catch(e){
    output.classList.add('warning')
    output.replaceChildren(el('div',e.message))
   }
  }
  for(const [k,name,v,options] of fields){
   const row=el('label'),label=el('span',name)
   const input=el(options?'select':'input')
   if(options){
    row.className='choose'
    options.forEach((s,i)=>input.add(new Option(s,i)))
   }else{
    input.type='text';input.autocomplete='off';input.spellcheck=false
    if(!['a','initial','air','th','tc','oh','oc'].includes(k))input.inputMode='decimal'
   }
   input.dataset.param=k
   row.append(label,input);grid.append(row)
   inputs[k]=input;rows[k]=row;names[k]=label
   input.addEventListener(options?'change':'input',refresh)
  }
  reset.onclick=()=>{for(const [k,,value] of fields)inputs[k].value=String(value);refresh()}
  reset.onclick()
 }
 mount('time','估算温度 · 用 Bi 和 Fo 选方法','3.3.4',[
  ['g','几何形状',0,['平板 · 两面换热','长圆柱 · 侧面换热','球体','有限圆柱 · 侧面和两端换热']],
  ['L','半厚 L / m',.02],['L2','轴向半长 / m',.02],['time','时间 τ / s',200],
  ['h','换热系数 h / [W/(m²·K)]',100],['k','导热系数 λ / [W/(m·K)]',2],['a','热扩散率 a / (m²/s)','0.000001'],
  ['initial','初温 / °C',100],['air','流体温度 / °C',20]
 ],({read,put,data:d,check,item,note})=>{
  const g=read('g');put('L',g?'半径 R / m':'半厚 L / m')
  read('L');read('L2',g===3)
  for(const k of ['h','k','a','time','initial','air'])read(k)
  check()
  const r=HeatTools.transient(d)
  for(const [i,s] of r.parts.entries()){
   const name=g===3?(i?'轴向':'径向'):'本题'
   item(name+'判别',['初温或等温','集中参数法','首项近似','改用多项解'][s.method])
   item('Bi ／ Fo',pretty(s.bi)+' ／ '+pretty(s.fo))
   item('V/A 对应的 Bi',s.bic)
   if(s.method===1)item('时间常数',s.t0,'s')
   if(s.method===2)item('首根 ／ 系数',pretty(s.beta)+' ／ '+pretty(s.coef))
  }
  if(r.center===undefined){note('有方向的 Bi > 0.1 且 Fo ≤ 0.2，或首项越过物理界限。此处暂不报温度，见 §3.3.4。');return}
  if(d.initial!==d.air)item('中心剩余温差比',r.ratio,'',6)
  item('中心温度',r.center,'°C',2)
  item(g===3?'端面外缘温度':'表面温度',r.surface,'°C',2)
  item('体积平均温度',r.mean,'°C',2)
  note((g===3?'按 §3.5 分别用半径、半长求温差比，再相乘。':'')+'初温均匀，物性、流体温度和 h 恒定。按半厚或半径检验 Bi ≤ 0.1。首项只作估算，精度要另查。')
 })
 mount('band','计算黑体波段份额与辐射力','8.2.4',[
  ['t','黑体温度 T / K',300],['lo','短波端 / μm',8],['hi','长波端 / μm',13]
 ],({read,data:d,check,item,note})=>{
  for(const k of ['t','lo','hi'])read(k)
  check();const r=HeatTools.band(d)
  item('到短波端的份额',r.f1,'',6);item('到长波端的份额',r.f2,'',6)
  item('两者之差',pct(r.part));item('带内辐射力',r.power,'W/m²',3)
  note('份额乘以全谱辐射力 σT⁴。试把温度加倍，再比较份额和功率。')
 })
 mount('screen','计算遮热屏的热流与降温','9.5.1',[
  ['free','冷板边界',0,['两板温度固定','冷板背面向空气放热']],
  ['hot','热板温度 / K',500],['cold','冷板温度 / K',300],['h','背面 h / [W/(m²·K)]',10],
  ['e1','热板发射率',1],['e2','冷板发射率',1],['left','屏朝热板的发射率',.1],['right','屏朝冷板的发射率',.1]
 ],({read,put,data:d,check,item,note})=>{
  read('free');put('cold',d.free?'空气温度 / K':'冷板温度 / K')
  read('h',!!d.free)
  for(const k of ['hot','cold','e1','e2','left','right'])read(k)
  check();const r=HeatTools.screen(d)
  item('无屏热流密度',r.q0,'W/m²',3);item('加屏热流密度',r.q,'W/m²',3)
  item('热流减少',pct(r.cut));item('屏温',r.ts,'K',2)
  if(d.free){
   item('原冷板温度',r.bare,'K',2);item('加屏后冷板温度',r.shielded,'K',2);item('冷板降温',r.drop,'K',2)
   note('冷板等温，背面仅对流。令正面吸收的净辐射等于背面 h 乘以板与空气的温差。')
  }else note('两板温度已固定，加屏只改变热流。要算冷板降温，请切换冷板边界。')
  note('大平行漫灰板，间隙透明，屏等温且无热源。')
 })
 mount('hx','换热器计算 · 平均温差与效能','10.4.6',[
  ['mode','给定条件',0,['已知总热导，校核出口','已知四个端温，求总热导','已知效能，反算总热导']],
  ['m','流路',0,['逆流','叉流 · 双侧不混合','叉流 · 小热容量流率侧混合','叉流 · 大热容量流率侧混合','一壳两管程','顺流']],
  ['phase','流体状态',0,['两侧单相','热侧全程等温凝结','冷侧全程等温沸腾']],
  ['th','热侧入口 / °C',100],['tc','冷侧入口 / °C',20],['oh','热侧出口 / °C',80],['oc','冷侧出口 / °C',60],
  ['ch','热侧 C / (kW/K)',2],['cc','冷侧 C / (kW/K)',1],['ua','总热导 kA / (kW/K)',2.5],['target','目标效能 ε',.5]
 ],({read,data:d,check,item,note})=>{
  const mode=read('mode'),phase=read('phase')
  read('m');read('th');read('tc')
  read('oh',mode===1&&phase!==1);read('oc',mode===1&&phase!==2)
  read('ch',phase!==1&&(mode!==1||phase===2));read('cc',phase!==2)
  read('ua',mode===0);read('target',mode===2)
  check()
  const r=HeatTools.heat(d)
  if(mode===1&&!phase)item('由热平衡求热侧 C',d.cc*(d.oc-d.tc)/(d.th-d.oh),'kW/K')
  item('热容量流率比',r.cr)
  item('NTU ／ 效能 ε',pretty(r.n)+' ／ '+pretty(r.e))
  item('效能上限',r.limit)
  item('功率',r.q,'kW',3);item('总热导 kA',r.ua,'kW/K')
  item('热侧出口',r.oh,'°C',2);item('冷侧出口',r.oc,'°C',2)
  item('两端温差',pretty(r.a,3)+' ／ '+pretty(r.b,3)+' K')
  item(d.m===5?'顺流 LMTD':'逆流基准 LMTD',r.lm,'K',3)
  item('修正系数 F',r.f);item('实际平均温差',r.mean,'K',3)
  if(d.m!==0&&d.m!==5)note((d.m===1?'双侧不混合用近似式。':'')+'端温差取逆流基准，F 乘基准温差得实际平均温差。'+(r.f<.8?'F 低于 0.8，建议复核流路。':''))
  if(phase)note('相变侧全程等温。另查可用潜热能否负担所需功率。')
  else note('稳态、常物性，无沿程散热。两侧功率都应等于 kA 乘以实际平均温差。')
 })
})()
