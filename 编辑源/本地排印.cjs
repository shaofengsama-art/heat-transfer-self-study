const fs=require('fs'),p=require('path'),os=require('os'),url=require('url'),{spawn}=require('child_process')
const dir=process.env.BOOK_TEST_ROOT||p.resolve(__dirname,'..'),tmp=fs.mkdtempSync(p.join(os.tmpdir(),'heat-')),chrome=process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
let child=spawn(chrome,['--headless','--disable-background-networking','--no-first-run','--disable-extensions','--remote-debugging-pipe','--user-data-dir='+tmp],{stdio:['ignore','ignore',process.env.OUT?'inherit':'ignore','pipe','pipe']})
child.once('exit',()=>{try{fs.rmSync(tmp,{recursive:true,force:true,maxRetries:3,retryDelay:125})}catch(e){console.warn('排印暂存未清除',tmp)}})
let num=0,buf='',pending={},sessionId
child.stdio[4].setEncoding('utf8').on('data',t=>{let parts=(buf+t).split('\0');buf=parts.pop();for(let part of parts){let m=JSON.parse(part);if(process.env.HEAT_DEBUG&&m.method&&!m.method.includes('frame'))console.warn('event',m.method,JSON.stringify(m.params).slice(0,150));if(m.method==='Inspector.targetCrashed'||m.method==='Target.targetCrashed'){console.error('浏览器渲染进程意外结束',m);child.kill();process.exitCode=1}if(m.id&&pending[m.id]){pending[m.id](m);delete pending[m.id]}}})
function send(method,params={}){return new Promise((resolve,reject)=>{let id=++num;const t=setTimeout(()=>{delete pending[id];reject(Error('等候浏览器响应超时 '+method+' '+(params.expression||'').slice(0,90)))},45000);if(process.env.HEAT_DEBUG)console.log(id,method,(params.expression||'').slice(0,60));pending[id]=m=>{clearTimeout(t);return m.error?reject(m.error):resolve(m.result)};child.stdio[3].write(JSON.stringify({id,sessionId,method,params})+'\0')})}
async function run(expression){let r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value}

async function openLocal(file,width=900,height=1100,scale=1,mobile=false){
 let {targetId}=await send('Target.createTarget',{url:'about:blank'});sessionId=(await send('Target.attachToTarget',{targetId,flatten:true})).sessionId
 await send('Page.enable')
 await send('Emulation.setDeviceMetricsOverride',{width,height,mobile,deviceScaleFactor:scale})
 await send('Page.navigate',{url:url.pathToFileURL(p.join(dir,file)).href})
 await new Promise(r=>setTimeout(r,220))
 await run('document.fonts.ready.then(()=>Promise.all([...document.images].map(e=>e.decode().catch(()=>{})))).then(()=>true)')
}
async function shot(query,path,scale=1){
 if(process.env.BOOK_TEST_ROOT)return

 let r=await run("(()=>{let el=document.querySelector("+JSON.stringify(query)+"),a=el.getBoundingClientRect();return {x:a.left+scrollX,y:a.top+scrollY,width:a.width,height:a.height}})()")
 let d=await send('Page.captureScreenshot',{captureBeyondViewport:true,clip:{...r,scale}})
 if(!process.env.BOOK_TEST_ROOT)fs.writeFileSync(p.join(dir,path),Buffer.from(d.data,'base64'))
}
// 超长正文截取当前视口，避免让 Chrome 为数十万像素高的整册生成栅格。
async function visibleShot(query,path,block='center'){
 if(process.env.BOOK_TEST_ROOT)return
 const r=await run("new Promise(ok=>{const el=document.querySelector("+JSON.stringify(query)+");el.scrollIntoView({block:"+JSON.stringify(block)+",behavior:'instant'});requestAnimationFrame(()=>requestAnimationFrame(()=>ok(el.getBoundingClientRect().toJSON())))})")
 if(!r.width||!r.height)throw Error('截图对象为空 '+query)
 let d=await send('Page.captureScreenshot',{captureBeyondViewport:false,fromSurface:true})
 fs.writeFileSync(p.join(dir,path),Buffer.from(d.data,'base64'))
}
function stop(){child.kill()}
// 仅供逐项穷举核验用，另由学习实测.cjs 在正常按需排版下核对真实跳转。
async function allPages(){await run("document.documentElement.classList.add('readingAll');document.body.offsetHeight;window.layoutFormulas?.();document.querySelectorAll('figure[data-fig]').forEach(e=>window.fitGraph?.(e));new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done(true))))")}
module.exports={allPages,run,send,openLocal,shot,visibleShot,stop,dir}

