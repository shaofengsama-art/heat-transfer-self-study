// 逐次操作学生看到的按钮和滑块。换热器用常系数解析解，散热板按邻格热阻重新列能量平衡。
const {openLocal,send,run,shot,stop,dir}=require('./本地排印.cjs')
const fs=require('fs'),p=require('path')
async function testControl(){
 const assert=(ok,why)=>{if(!ok)throw Error(JSON.stringify(why))}
 const settle=()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(()=>ok(true))))
 const q=(s,root=document)=>root.querySelector(s)
 const all=(s,root=document)=>[...root.querySelectorAll(s)]
 const out={width:innerWidth,sections:0,layouts:0,feasible:0,cells:0,minPx:1000,maxBalance:0}
 const info=(el)=>{
   for(let t of [el,...el.querySelectorAll('*')]){
    if(!t.clientWidth)continue
    assert(t.scrollWidth<=t.clientWidth+2,[t.tagName,t.textContent.slice(0,32),t.scrollWidth,t.clientWidth])
    if(![...t.childNodes].some(n=>n.nodeType===3&&n.data.trim()))continue
    out.minPx=Math.min(out.minPx,parseFloat(getComputedStyle(t).fontSize))
   }
 }
 const slide=q('#hx-distance'),sensor=q('#read-hx'),panel=q('#lab-exchanger')
 const buttons=all('.changes button',panel)
 assert(slide&&sensor&&buttons.length===5,'读数器')
 location.hash='read-hx';await settle()
 assert(sensor.open,'测温入口未展开')
 for(const [i,sgn] of [1,-1,-1,1].entries()){
  buttons[i].click()
  // s=A'/A，热流体入口在 s=0。解析求 ΔT(s)=ΔT(0) exp(-gs)。
  const ua=i<2?2.5:2,g=ua*(.5+sgn),F=s=>-Math.expm1(-g*s)/g
  const th0=80/(1+(sgn<0?ua*F(1):0))
  for(let j=0;j<=100;j++){
   slide.value=String(j);slide.dispatchEvent(new Event('input',{bubbles:true}))
   const s=j/100,h=100-.5*ua*th0*F(s),dt=th0*Math.exp(-g*s),c=h-dt
   const expect=[h.toFixed(2)+' °C',c.toFixed(2)+' °C',dt.toFixed(2)+' K']
   const numbers=all('.thermopair strong',sensor).map(t=>t.textContent)
   assert(expect.join()===numbers.join()&&dt>0,[i,j,numbers,expect])
   assert(q('.station strong',sensor).textContent.endsWith(j+'%'),['面积标尺',i,j])
   const bars=all('svg .hxCursor',panel)
   assert(bars.length===2,'双屏测量线')
   for(const bar of bars){
    const slim=!!bar.closest('.slim'),line=bar.children[1]
    const point=line.getPointAtLength(0),last=line.getPointAtLength(line.getTotalLength())
    const X=slim?121+614*s:104+610*s,Y=t=>slim?738-2.77*(t-20):636-1.91*(t-20)
    const [cool,hot]=all('circle',bar)
    const xp=177.873+(622.127-177.873)*s,yp=188.955+s*(202.972-188.955)-(slim?0:12)
    assert(Math.abs(+cool.getAttribute('cx')-xp)<.002&&hot.getAttribute('cx')===cool.getAttribute('cx')&&Math.abs(+cool.getAttribute('cy')-yp)<.002&&Math.abs(+hot.getAttribute('cy')-yp-49.124)<.002,['装置与曲线截面不同',s])
    assert(Math.max(Math.abs(point.x-X),Math.abs(last.x-X),Math.abs(point.y-Y(h)),Math.abs(last.y-Y(c)))<.002,[i,j,'竖线与温度点'])
   }
   if(j===0||j===100){
    const words=q('.thermopair',sensor).textContent
    assert(words.includes(j?'热出口':'热入口')&&words.includes((j===0)===(sgn===1)?'冷入口':'冷出口'),[i,j,words])
    info(sensor)
   }
   out.sections++
  }
 }
 buttons.at(-1).click()
 assert(slide.value==='50'&&panel.dataset.state==='1','截面复原')
 sensor.open=false;await settle()
 assert(!q('.hxCursor',panel),'收起后不应显示游标')
 location.hash='swap-layout';await settle()
 const game=q('#swap-layout'),cells=all('.boardCells button',game),[undo,reset]=all('.swapActions button',game)
 assert(game.open&&cells.length===6&&game.dataset.pattern==='110/110','换位入口')
 const click=(i)=>cells[i].click()
 click(0);click(5)
 assert(game.dataset.pattern==='010/111'&&q('.choiceB',game)&&q('.swapResult',game).innerText.includes('36.01'),'A 到 B')
 undo.click();assert(game.dataset.pattern==='110/110'&&q('.choiceA',game),'换位撤回')
 click(1);click(3);assert(game.dataset.pattern==='110/110'&&cells[3].getAttribute('aria-pressed')==='true','同种材料的改选')
 click(3);assert(!q('[aria-pressed=true]',game),'取消选取')
 reset.click()
 // 枚举两格低导热位置。每次从当前格局走到下一格局，热源不随材料移动。
 for(let i=0;i<6;i++)for(let j=i+1;j<6;j++){
  const on=Array.from({length:6},(_,k)=>+(k!==i&&k!==j)),code=on.slice(0,3).join('')+'/'+on.slice(3).join('')
  const old=game.dataset.pattern.replace('/','').split('').map(Number)
  const plus=[],minus=[]
  on.forEach((x,k)=>{if(x!==old[k])(x?plus:minus).push(k)})
  while(plus.length){click(plus.pop());click(minus.pop())}
  assert(game.dataset.pattern===code,['到达排法',code,game.dataset.pattern])
  const d=apparatus[2].layout.design.find(d=>d.name===code)
  assert(d.high.flat().join()===on.join(),'材料位置映射')
  const t=d.temp,block=(a,b)=>3*Math.floor(a/8)+Math.floor(b/8)
  const lambda=(a,b)=>on[block(a,b)]?10:1
  const maxima=[0,0,0,0,0,0],src=[0,.6,0,0,0,.4]
  let sum=0,left=0
  for(let a=0;a<16;a++)for(let b=0;b<24;b++){
   const k=block(a,b),v=t[a][b],l=lambda(a,b)
   sum+=v;maxima[k]=Math.max(maxima[k],v)
   let loss=b===0?.02*l*(v-20):0
   left+=loss
   for(let [di,dj] of [[0,1],[0,-1],[1,0],[-1,0]]){
    let u=a+di,w=b+dj
    if(u<0||u>15||w<0||w>23)continue
    const resistance=50/l+50/lambda(u,w)
    loss+=(v-t[u][w])/resistance
   }
   out.maxBalance=Math.max(out.maxBalance,Math.abs(loss-src[k]/64))
   out.cells++
  }
  const peak=Math.max(...maxima),mean=sum/(16*24)
  assert(Math.abs(left-1)<1e-9&&out.maxBalance<1e-10,[code,'温度场残差',out.maxBalance,left])
  const vals=all('.boardMax span',game)
  for(let k=0;k<6;k++){
   const cell=cells[k]
   assert(cell.textContent.includes(on[k]?'高导热':'低导热')&&q('span',cell).textContent===(src[k]?src[k].toFixed(2)+' W':'0 W'),[k,code,'热源或材料'])
   assert(vals[k].textContent===maxima[k].toFixed(2)&&vals[k].classList.contains('hotCell')===(maxima[k]===peak),[code,k,'读数或热点'])
  }
  const words=q('.swapResult',game).textContent
  for(let w of [code,mean.toFixed(2),peak.toFixed(2),peak<=40?'合格':'超温'])assert(words.includes(w),[code,w,words])
  if(peak<=40)out.feasible++
  out.layouts++;info(game)
 }
 assert(out.minPx>=18&&out.feasible===3&&out.layouts===15&&q('.swapActions span',game).textContent.includes('15 / 15'),out)
 reset.click();assert(game.dataset.pattern==='110/110'&&undo.disabled&&q('.swapActions span',game).textContent.includes('1 / 15'),'换位复原')
 assert(document.body.scrollWidth===innerWidth,'页面溢出')
 return out
}
async function main(){
 const data=[]
 for(const file of ['开始学习.html','实验室/实验图解.html']){
  const tag=file.includes('/')?'实验室':'教材'
  await openLocal(file,940,970)
  await send('Network.enable')
  await send('Network.setBlockedURLs',{urls:['http://*','https://*']})
  for(const width of [320,390,940]){
   await send('Emulation.setDeviceMetricsOverride',{width,height:970,mobile:width<600,deviceScaleFactor:1})
   const row=await run('('+testControl.toString()+')()')
   console.log(file,JSON.stringify(row));data.push({file,...row})
   if(tag==='实验室'){
    const sample=async(id,ref)=>shot(id,'核验/图版/'+ref+'-'+width+'.png',width<640?1.5:1)
    await sample('#swap-layout','换位A')
    await run("(()=>{const c=document.querySelectorAll('#swap-layout .boardCells button');c[0].click();c[5].click();return true})()")
    await sample('#swap-layout','换位B')
    await run("(()=>{document.querySelector('#swap-layout .swapActions button:last-of-type').click();document.getElementById('read-hx').open=true;const r=document.getElementById('hx-distance');r.value='38';r.dispatchEvent(new Event('input'));return true})()")
    await sample('#lab-exchanger .labpaper','测温线')
   }
   await run("document.getElementById('swap-layout').open=false;document.getElementById('read-hx').open=false;location.hash='lab';true")
  }
 }
 if(!process.env.BOOK_TEST_ROOT)fs.writeFileSync(p.join(dir,'核验','截面与换位实验.json'),JSON.stringify(data,null,2))
}
main().catch(e=>{console.error(e);process.exitCode=1}).finally(stop)

