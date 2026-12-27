const fs=require('fs'),p=require('path'),os=require('os'),url=require('url'),{spawn,execFileSync}=require('child_process')
const dir=p.resolve(__dirname,'..'),tmp=fs.mkdtempSync(p.join(os.tmpdir(),'heat-')),chrome=process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
let child=spawn(chrome,['--headless','--disable-background-networking','--no-first-run','--disable-extensions','--remote-debugging-pipe','--user-data-dir='+tmp],{stdio:['ignore','ignore','ignore','pipe','pipe']})
child.once('exit',()=>{try{fs.rmSync(tmp,{recursive:true,force:true,maxRetries:3,retryDelay:125})}catch(e){console.warn('排印暂存未清除',tmp)}})
let num=0,buf='',pending={},sessionId
child.stdio[4].setEncoding('utf8').on('data',t=>{let parts=(buf+t).split('\0');buf=parts.pop();for(let part of parts){let m=JSON.parse(part);if(m.id){pending[m.id](m);delete pending[m.id]}}})
function send(method,params={}){return new Promise((resolve,reject)=>{let id=++num;pending[id]=m=>m.error?reject(m.error):resolve(m.result);child.stdio[3].write(JSON.stringify({id,sessionId,method,params})+'\0')})}
async function run(expression){let r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value}
async function start(){
let {targetId}=await send('Target.createTarget',{url:'about:blank'});sessionId=(await send('Target.attachToTarget',{targetId,flatten:true})).sessionId
await send('Page.enable')
for(let file of [...fs.readdirSync(p.join(dir,'印刷底稿')).filter(s=>s.endsWith('.html')).map(s=>'印刷底稿/'+s),'开始学习.html']){
let isWeb=!file.includes('/')
await send('Page.navigate',{url:url.pathToFileURL(p.join(dir,file)).href});await new Promise(r=>setTimeout(r,220))
await run('document.fonts.ready.then(()=>Promise.all([...document.querySelectorAll("image")].map(e=>{let i=new Image();i.src=e.getAttribute("href");return i.decode()}))).then(()=>true)')
if(isWeb)await run("document.documentElement.classList.add('readingAll');document.body.offsetHeight;window.layoutFormulas?.();document.querySelectorAll('figure[data-fig]').forEach(e=>window.fitGraph?.(e));new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done(true))))")
let checks=await run(`(()=>{let ids=[...document.querySelectorAll('[id]')].map(e=>e.id);return [document.title,ids.length-new Set(ids).size,[...document.querySelectorAll('a[href^="#"]')].filter(e=>!ids.includes(e.hash.slice(1))).map(e=>e.hash),document.querySelectorAll('figure:not(:has(svg))').length]})()`)
console.log(JSON.stringify(checks));if(checks[1]||checks[2].length||checks[3])throw Error('链接或插图检查失败')
if(!isWeb){if(process.env.WEBONLY)continue;
const outfile=p.join(dir,p.basename(file,'.html')+'.pdf'),python=process.env.PYTHON||'python3'
async function printPart(pageRanges,fileName){
 let pdf=await send('Page.printToPDF',{transferMode:'ReturnAsStream',printBackground:true,preferCSSPageSize:true,generateDocumentOutline:true,generateTaggedPDF:true,displayHeaderFooter:false,pageRanges})
 let chunks=[]
 for(;;){
  let d=await send('IO.read',{handle:pdf.stream,size:1024*1024})
  chunks.push(Buffer.from(d.data,d.base64Encoded?'base64':'utf8'))
  if(d.eof)break
 }
 await send('IO.close',{handle:pdf.stream})
 fs.writeFileSync(fileName,Buffer.concat(chunks))
}
if(file.endsWith('主教材.html')){
 const joined=[]
 for(let pass=0;pass<=12;pass++){
 let parts=[],cnt=900 // 一次导完常规册，合用中文子集，保留超长册分段检查
 for(let n=1;n<5000;n+=cnt){
  let part=p.join(tmp,'part'+n+'.pdf')
  try{await printPart(n+'-'+(n+cnt-1),part)}
  catch(e){if(n>1&&e.message?.toLowerCase().includes('page range exceeds'))break;throw e}
  parts.push(part)
  let num=Number(execFileSync(python,['-c','import fitz,sys;print(len(fitz.open(sys.argv[1])))',part]).toString().trim())
  if(num<cnt)break
 }
 execFileSync(python,[p.join(__dirname,'合并印刷.py'),outfile,...parts],{stdio:'inherit'})
 const neighbors=JSON.parse(execFileSync(python,[p.join(__dirname,'推导页码.py'),outfile],{encoding:'utf8'}))
 const together=Object.keys(neighbors)
 if(!together.length)break
 if(pass===12)throw Error('同页选读反复流动，须查版式')
 const result=await run('('+function(keys){
  return keys.map(k=>{
   const place=document.getElementById('from-'+k),heading=document.getElementById(k),parent=heading.closest('.printedMore')
   if(!place||!heading||!parent)throw Error('选读位置缺失 '+k)
   heading.querySelector('a').remove()
   heading.removeAttribute('id')
   parent.classList.add('direct')
   place.replaceWith(parent)
   return {id:k,title:heading.textContent}
  })
 }.toString()+')('+JSON.stringify(together)+')')
 if(result.length!==together.length)throw Error('同页选读移动失败')
 joined.push(result)
 console.log('同页选读就地排印',together)
 await run('new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(()=>ok(true))))')
 }
 fs.writeFileSync(p.join(dir,'核验','同页选读.json'),JSON.stringify(joined,null,2))
}else await printPart('',outfile)
continue}
let verify=await run(`(()=>{
let checks=[];for(let [f,i,t] of [['truncation',0,'0.999751'],['truncation',1,'0.950642'],['truncation',3,'0.772526'],['semi',1,'32.58'],['critical',2,'1.133'],['peak',2,'板外'],['exchange',1,'24.1'],['exchange',2,'54.1'],['wind',2,'53.33'],['cool',2,'18.48'],['step',2,'−40'],['flow',0,'29.45'],['fin',3,'0.25'],['slab',1,'0.594']]){
let fig=document.querySelector('[data-fig='+f+']'),bs=fig.querySelectorAll('button');bs[i].click();let v=fig.innerText;checks.push(v.replaceAll('-', '−').includes(t));bs[bs.length-1].click()}
let f=document.getElementById('find');f.value='集中参数';f.oninput();checks.push(!!document.querySelector('#found a[href="#s3\\.2"]')||document.getElementById('found').innerText.includes('3.2'));f.value='';f.oninput()
let test=document.getElementById('qD3'),grade=s=>test.querySelector('[data-grade='+s+']').click(),panel=document.getElementById('relearn')
grade('wrong');checks.push(panel.querySelector('a[href="#s0.2.1"]')?.hash=='#s0.2.1');grade('done');checks.push(!panel.querySelector('a'));grade('new');checks.push(test.querySelector('[aria-pressed=true]')?.dataset.grade==='new')
f.value='局部热平衡';f.oninput();checks.push([...document.querySelectorAll('#found a')].some(a=>a.hash=='#s1.1.4'));f.value='';f.oninput()
let opens=document.querySelectorAll('details[open]').length;for(let d of document.querySelectorAll('details')){let s=d.querySelector('summary');s.click();if(!d.open)checks.push(false);s.click();if(d.open)checks.push(false)}
return [checks,opens,performance.getEntriesByType('resource').filter(x=>x.name.startsWith('http')).length]})()`)
console.log('数值/检索、预展开、网络资源',JSON.stringify(verify));if(verify[0].includes(false)||verify[1]||verify[2])throw Error('离线交互失败')
for(let width of [360,390,820,320,324,330,335,345,347,350,353,354]){
await send('Emulation.setDeviceMetricsOverride',{width,height:840,mobile:true,deviceScaleFactor:1})
await run('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))')
let result=await run(`(()=>{let buttons=0,fail=[],clash=[];for(let f of document.querySelectorAll('figure')){let before=f.innerHTML;for(let b of [null,...f.querySelectorAll('button')]){if(b){b.click();buttons++;}let texts=[...f.querySelectorAll('text')];for(let [i,t] of texts.entries()){let r=t.getBoundingClientRect(),box=f.querySelector('svg').getBoundingClientRect();if(r.width===0&&r.height===0&&t.getAttribute('display')==='none'&&f.querySelector('.visual').clientWidth<383&&['chart','chartheat'].includes(f.dataset.fig)&&['0.1','0.3','0.5','0.7','0.9'].includes(t.textContent))continue;if(r.left<box.left-1||r.right>box.right+1||r.top<box.top-1||r.bottom>box.bottom+1)clash.push([f.dataset.fig,t.textContent,'越界']);if(texts.slice(i+1).some(u=>{let a=u.getBoundingClientRect();return a.x<r.right-2&&a.right>r.x+2&&a.y<r.bottom-2&&a.bottom>r.y+2}))clash.push([f.dataset.fig,t.textContent])}}if(f.innerHTML!==before){let j=0;while(j<before.length&&f.innerHTML[j]===before[j])j++;fail.push([f.dataset.fig,before.slice(j-30,j+76),f.innerHTML.slice(j-30,j+76)])}}let ds=[...document.querySelectorAll('details')];ds.forEach(d=>d.open=true);return [document.body.scrollWidth,[...document.querySelectorAll("main *")].filter(e=>e.scrollWidth>e.clientWidth+2&&e.clientWidth>0&&!e.matches('.visual,.expression,.expression math')).slice(0,4).map(e=>[e.closest('article')?.id,e.tagName,e.textContent.slice(0,50),e.scrollWidth-e.clientWidth]),buttons,fail,ds.length,clash]})()`);console.log(width,...result);if(result[0]!==width||result[1].length||result[3].length||result[5].length)throw Error('布局或复原失败')
if(width==390){await run("document.querySelector('[data-fig=wall]').scrollIntoView({block:'center'})");await new Promise(r=>setTimeout(r,200));let shot=await send('Page.captureScreenshot');fs.writeFileSync(p.join(dir,'核验/手机.png'),Buffer.from(shot.data,'base64'))}
}
}}
start().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>child.kill())
