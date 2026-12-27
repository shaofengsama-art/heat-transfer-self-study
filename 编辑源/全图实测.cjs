// 在实际网页与印刷宽度下测量所有原理图的文字边框和变换后字号。另验切换和复原。
const fs=require('node:fs'),path=require('node:path')
const {openLocal,run,send,dir,stop}=require('./本地排印.cjs')
function inspect(paper){
 const rows=[]
 const round=x=>Math.round(x*1000)/1000
 for(const el of document.querySelectorAll('article figure[data-fig]')){
   const buttons=Array.from(el.querySelectorAll('.controls button')),fig=el.dataset.fig,chapter=el.closest('article').id
   const cases=buttons.length&&!paper?[...buttons]:[null]
   const old=el.querySelector('output').innerText
   const fingerprint=()=>[...el.querySelectorAll('svg text')].map(t=>t.textContent).join('~')
   const initial=fingerprint()
   for(let button of cases){
     if(button)button.click()
     if(!paper)window.fitGraph?.(el)
     const svg=el.querySelector('svg'),r=svg.getBoundingClientRect(),pane=svg.parentElement
     const unit=paper?.75:1
     const row={chapter,fig,width:innerWidth,unit:paper?'pt':'px',s:button?button.innerText:'默认',font:100,labels:0,scroll:pane.scrollWidth>pane.clientWidth+1?pane.scrollWidth-pane.clientWidth:0,bad:[]}
     if(!svg.getAttribute('aria-label')||!el.querySelector('figcaption').textContent)row.bad.push('无图注')
     const visible=Array.from(svg.querySelectorAll('text')).filter(t=>t.getBoundingClientRect().width>0)
     for(let [i,t] of visible.entries()){
       const m=t.getScreenCTM(),b=t.getBoundingClientRect(),px=unit*parseFloat(getComputedStyle(t).fontSize)*Math.hypot(m.a,m.b)
       row.font=Math.min(row.font,round(px));row.labels++
       if(b.left<r.left-1||b.top<r.top-1||b.right>r.right+1||b.bottom>r.bottom+1)row.bad.push(['边界',t.textContent])
       for(let v of visible.slice(i+1)){
         const u=v.getBoundingClientRect(),x=Math.min(b.right,u.right)-Math.max(b.left,u.left),y=Math.min(b.bottom,u.bottom)-Math.max(b.top,u.top)
         if(x>1&&y>3)row.bad.push(['交叠',t.textContent,v.textContent,round(x),round(y)])
       }
     }
     if(row.font<(paper?12.2:17.98)||row.labels===0)row.bad.push(['字级',row.font])
     if(!r.width||!r.height)row.bad.push('空图')
     if(button&&!el.querySelector('output').textContent)row.bad.push('无读数')
     rows.push(row)
   }
   if(el.querySelector('output').innerText!==old||fingerprint()!==initial)rows.at(-1).bad.push('复原')
 }
 return rows
}
async function main(){
 const expected=require('node:fs').readFileSync(require('node:path').join(__dirname,'图题.txt'),'utf8').trim().split('\n').length
 if(expected<159)throw Error('原有图版缺失')
 let rows=[]
 for(const paper of [false,true]){
  await openLocal(paper?'印刷底稿/主教材.html':'开始学习.html',940,870);await require('./本地排印.cjs').allPages()
  if(paper)await send('Emulation.setEmulatedMedia',{media:'print'})
  await run('document.querySelectorAll("details").forEach(d=>d.open=true)')
  for(let width of (paper?[639]:[320,350,390,540,940])){
    await send('Emulation.setDeviceMetricsOverride',{width,height:870,deviceScaleFactor:1,mobile:width<=540})
    await run('document.fonts.ready.then(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true)))))')
    let data=await run('('+inspect.toString()+')('+paper+')')
    rows.push(...data)
    const number=new Set(data.map(v=>v.fig)).size
    if(number!==expected)throw Error('原理图数目 '+number)
    const bad=data.filter(k=>k.bad.length)
    console.log(width,number,'状态',data.length,'触发横移',[...new Set(data.filter(x=>x.scroll>0).map(x=>x.fig))].join(',')||'无','文字下限',Math.min(...data.map(x=>x.font)),paper?'pt':'px','异常',bad.length)
    if(bad.length){process.exitCode=1;console.log(JSON.stringify(bad.slice(0,5)))}
  }
 }
 fs.writeFileSync(path.join(process.env.FIG_PROOF||path.join(dir,'核验'),'全书原理图逐状态.json'),JSON.stringify(rows,null,1))
}
main().catch(e=>{console.error(e);process.exitCode=1}).finally(stop)
