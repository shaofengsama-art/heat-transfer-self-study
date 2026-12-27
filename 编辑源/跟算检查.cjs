// 真实按钮事件，独立比对文字、答案、复位和窄屏反馈框。
const {openLocal,run,send,stop,dir,visibleShot}=require('./本地排印.cjs')
const fs=require('fs'),p=require('path'),assert=require('node:assert/strict')
const expected=fs.readFileSync(p.join(__dirname,'先猜.txt'),'utf8').trim().split(/\r?\n/).map(s=>s.split('|'))
async function test(){
 const rows=[]
 for(const width of [320,390,1280]){
  await openLocal('开始学习.html',width,890);await require('./本地排印.cjs').allPages()
  const got=await run('('+function(){
   const cards=[...document.querySelectorAll('.predict')]
   const results=[]
   for(const b of cards){
    b.scrollIntoView({block:'center',behavior:'instant'})
    const [l,r]=b.querySelectorAll('button'),why=b.querySelector('.why'),show=()=>why.getBoundingClientRect().height>0
    let ok=!show(),val=[b.dataset.point,b.firstChild.textContent.replace(/^先猜一猜\s*/,''),l.textContent,r.textContent,'',why.lastChild.textContent],range=0
    for(const [i,x] of [l,r].entries()){
     x.click()
     if(why.textContent.startsWith('猜对了。'))val[4]+=i
     range=Math.max(range,why.scrollWidth-why.clientWidth)
     ok=ok&&show()&&why.textContent.endsWith(val[5])&&x.getAttribute('aria-pressed')==='true'&&b.querySelectorAll('button[aria-pressed="true"]').length===1&&parseFloat(getComputedStyle(why).fontSize)>=18&&x.getBoundingClientRect().height>=43.9
    }
    r.click()
    results.push({ok:ok&&!show()&&b.querySelectorAll('button[aria-pressed=true]').length===0,val,range})
   }
   const list=[...document.querySelectorAll('article>aside.worked')].map(b=>[b.closest('article').id,b.querySelector('b').textContent.trim(),[...b.querySelectorAll('strong')].map(x=>x.innerText).join('、')])
   return {results,list}
  }.toString()+')()')
  assert.deepEqual(got.results.map(z=>z.val),expected)
  assert.deepEqual(got.results.filter(z=>!z.ok||z.range>1),[])
  assert.equal(got.list.length,32)
  for(const [s,e,labels] of got.list)assert.equal(labels,'题意与已知、模型与假设、分步求解、物理校验')
  for(let n=0;n<=12;n++)assert.ok([2,3].includes(got.list.filter(([s])=>s.startsWith("s"+n+".")).length))
  await run('(()=>{let b=document.querySelector(".predict button");b.scrollIntoView({block:"center"});b.focus();return true})()')
  for(let type of ['keyDown','keyUp'])await send('Input.dispatchKeyEvent',{type,key:'Enter',code:'Enter',text:type==='keyDown'?'\r':'',windowsVirtualKeyCode:13,nativeVirtualKeyCode:36})
  assert(await run('!!document.querySelector(".predict.chosen .why")'))
  if(!process.env.BOOK_TEST_ROOT&&width===390)await visibleShot('.predict.chosen','核验/先猜手机.png')
  rows.push({width,questions:got.results.length,choices:got.results.length*2,worked:got.list.length,keyboard:'Enter'})
 }
 if(!process.env.BOOK_TEST_ROOT)fs.writeFileSync(p.join(dir,'核验','先猜实测.json'),JSON.stringify(rows,null,2))
 console.log('先猜、改选、复位和键盘',rows)
}
test().catch(e=>{console.error(e);process.exitCode=1}).finally(stop)
