// 对照 Python 独立基准，操作成品里的输入、切换、复原和错误反馈。测试在正常按需排版下执行。
const {openLocal,run,send,stop,dir}=require('./本地排印.cjs')
const fs=require('fs'),p=require('path'),assert=require('node:assert/strict')
const jobs=JSON.parse(fs.readFileSync(p.join(__dirname,'../核验/随堂基准.json'),'utf8'))
const call=(f,...a)=>run('('+f.toString()+')(...'+JSON.stringify(a)+')')
const delay=t=>new Promise(r=>setTimeout(r,t))
async function verify(key,jobs,width){
 const root=document.getElementById('calc-'+key),button=root.querySelector('.calcTitle'),calc=root.querySelector('.calcAnswer')
 const reset=root.querySelector('.toolLine button')
 const check=(ok,...why)=>{if(!ok)throw Error(JSON.stringify([key,...why]))}
 const fields=[...root.querySelectorAll('input,select')]
 const send=(e,value)=>{e.value=String(value);e.dispatchEvent(new Event(e.matches('select')?'change':'input',{bubbles:true}))}
 const set=params=>{for(const e of fields)if(e.dataset.param in params)send(e,params[e.dataset.param])}
 const errors=[],init=calc.textContent,fmt=n=>n.replace(/−/g,'-')
 const wanted={
  band:{f1:'到短波端的份额',f2:'到长波端的份额',part:'两者之差',power:'带内辐射力'},
  screen:{q0:'无屏热流密度',q:'加屏热流密度',ts:'屏温',cut:'热流减少',drop:'冷板降温',bare:'原冷板温度',shielded:'加屏后冷板温度'},
  time:{center:'中心温度',surface:'表面温度',mean:'体积平均温度',ratio:'中心剩余温差比'},
  hx:{cr:'热容量流率比',limit:'效能上限',q:'功率',ua:'总热导 kA',oh:'热侧出口',oc:'冷侧出口',lm:'逆流基准 LMTD',f:'修正系数 F',mean:'实际平均温差'}
 }[key]
 let tests=0,bad=0,blocked=0
 function numeric(s,v,k){
   const pct=['part','cut'].includes(k),x=parseFloat(fmt(s))/(pct?100:1)
   const tol=({center:.0051,surface:.0051,mean:key==='time'?.0051:.00051,drop:.0051,ts:.0051,bare:.0051,shielded:.0051,q0:.00051,q:.00051,oh:.0051,oc:.0051,lm:.00051,power:.00051,ratio:.00000051,f1:.00000051,f2:.00000051})[k]||.0000051
   const allowed=s.includes('e')?Math.max(tol,Math.abs(v)*.000051):tol
   check(Number.isFinite(v)&&Math.abs(x-v)<=allowed,s,v,k,allowed)
   tests++
 }
 function audit(box){
  for(const e of [box,...box.querySelectorAll('*')]){
   if(!e.clientWidth||e.matches('option'))continue
   if(e.scrollWidth>e.clientWidth+2||parseFloat(getComputedStyle(e).fontSize)<18)errors.push([e.tagName,e.className,e.scrollWidth-e.clientWidth,e.textContent.slice(0,16)])
   if(e.matches('select,input,button')&&e.getBoundingClientRect().height<43.98)errors.push(['点击高度',e.outerHTML.slice(0,45)])
   if(e.matches('select')){
    const probe=document.createElement('span')
    probe.style='width:max-content;position:fixed;visibility:hidden;white-space:nowrap;left:0;top:0'
    probe.textContent=e.selectedOptions[0].text;box.append(probe)
    if(probe.offsetWidth+27>e.clientWidth)errors.push(['选项遮挡',probe.textContent,probe.offsetWidth,e.clientWidth])
    probe.remove()
   }
  }
 }
 check(!root.querySelector('.calcPad').hidden,'未展开')
 let seen=new Set()
 for(const {input,ref} of jobs){
  reset.click();set(input)
  if(!ref){
   check(calc.classList.contains('warning')&&!calc.querySelector('.calcRow')&&calc.textContent.length>5,input,calc.textContent)
   bad++;continue
  }
  check(!calc.classList.contains('warning')&&!/NaN|Infinity|undefined/.test(calc.textContent),input,calc.textContent)
  const lines=[...calc.querySelectorAll('.calcRow')].map(e=>[e.firstChild.textContent,e.lastChild.textContent])
  const map=Object.fromEntries(lines)
  for(let [k,label] of Object.entries(wanted)){
   if(key==='time'&&input.g===3&&k==='surface')label='端面外缘温度'
   if(key==='hx'&&k==='lm'&&input.m===5)label='顺流 LMTD'
   if(key==='screen'&&!input.free&&['drop','bare','shielded'].includes(k))continue
   if(key==='time'&&ref.center===undefined){check(!(label in map),'不该显示温度',input);continue}
   if(typeof map[label]!=='string')throw Error(JSON.stringify([label,map,input]))
   numeric(map[label],ref[k],k)
  }
  if(key==='time'){
   const pairs=lines.filter(r=>r[0].includes('Bi ／ Fo'))
   for(const [i,part] of ref.parts.entries()){
    const [bi,fo]=pairs[i][1].split(' ／ ')
    numeric(bi,part.bi,'bi');numeric(fo,part.fo,'fo')
   }
   if(ref.center===undefined){check(calc.textContent.includes('多项'),'应提示多项解');blocked++}
  }
  if(key==='hx'){
   const [n,e]=map['NTU ／ 效能 ε'].split(' ／ ')
   numeric(n,ref.n,'n');numeric(e,ref.e,'e')
  }
  const type=[input.g,input.m,input.mode,input.phase,input.free,ref.parts?.map(e=>e.method).join()].join('-')
  if(!seen.has(type)){audit(root);seen.add(type)}
 }
 for(const v of ['','NaN','3.0.0','<b>bad</b>','1e309']){
  reset.click();const first=fields.find(e=>!e.disabled&&e.matches('input'));send(first,v)
  check(first.getAttribute('aria-invalid')==='true'&&calc.classList.contains('warning')&&!calc.querySelector('b,script,.calcRow'),v)
 }
 reset.click();check(calc.textContent===init,'复原',calc.textContent,init)
 audit(root);check(!errors.length&&document.body.scrollWidth===innerWidth,width,errors.slice(0,6))
 button.click();check(root.querySelector('.calcPad').hidden,'不能收起');button.click()
 return {width,key,tests,bad,blocked,fields:fields.length,layouts:seen.size,invalidText:5}
}
async function main(){
 const rows=[]
 for(const w of [320,390,1200]){
  await openLocal('开始学习.html',w,920,1,w<530)
  await send('Emulation.setFocusEmulationEnabled',{enabled:true})
  for(const [key,fn] of Object.entries({time:'transient',band:'band',screen:'screen',hx:'heat'})){
   await call(k=>{location.hash='calc-'+k;return true},key)
   await delay(350)
   let d=await call(k=>document.getElementById('calc-'+k).getBoundingClientRect().top-document.querySelector('nav').getBoundingClientRect().bottom,key)
   assert(d>=-1&&d<80,'标题定位 '+[key,d])
   const row=await call(verify,key,jobs.filter(x=>x.fn===fn),w)
   console.log(row);rows.push(row)
   if(!process.env.BOOK_TEST_ROOT&&(w===390||w===1200)){
    if(key==='screen')await run("(()=>{let b=document.querySelector('#calc-screen select');b.value='1';b.dispatchEvent(new Event('change'));return true})()")
    await delay(120)
    const cover=await send('Page.captureScreenshot',{captureBeyondViewport:false,fromSurface:true})
    const folder=p.join(dir,'核验','学习工具')
    fs.mkdirSync(folder,{recursive:true});fs.writeFileSync(p.join(folder,w+'计算-'+key+'.png'),Buffer.from(cover.data,'base64'))
   }
  }
 }
 assert.equal(rows.length,12)
 if(!process.env.BOOK_TEST_ROOT)fs.writeFileSync(p.join(dir,'核验','计算器实测.json'),JSON.stringify(rows,null,2))
 console.log('实际读数',rows.reduce((s,r)=>s+r.tests,0),'，输入保护',rows.reduce((s,r)=>s+r.bad+r.invalidText,0))
}
main().catch(e=>{console.error(e);process.exitCode=1}).finally(stop)
