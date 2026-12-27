const fs=require('fs'),p=require('path'),{execFileSync}=require('child_process')
const {openLocal,run,send,shot,stop,dir}=require('./本地排印.cjs')
const secs=['1.1','2.1','3.1','7.2'],out='核验/简排/'
const dest=p.join(dir,out);fs.mkdirSync(dest,{recursive:true})
function make(file,web){
 let html=fs.readFileSync(p.join(dir,file),'utf8'),start=html.indexOf('<main>')+6
 const articles=[...html.matchAll(/<article class="[^"]+" id="s([^"]+)">[\s\S]*?<\/article>/g)].filter(m=>secs.includes(m[1])).map(m=>m[0])
 if(articles.length!=4)throw Error('四节抽样缺失')
 // 摘出四节也要保留不带内文的本地装置数据脚本。
 let scripts=html.slice(html.indexOf('<script',html.lastIndexOf('</article>')))
 let intro=html.slice(start,html.indexOf('</script>',start)+9);if(!intro.includes('window.fitQuantities'))throw Error('缺少单位排版函数')
 let text=html.slice(0,start)+intro+articles.join('')+scripts
 text=text.replaceAll('="../实验室/','="../../实验室/').replaceAll('="实验室/','="../../实验室/').replaceAll('href="#','href="../../开始学习.html#')
 text=text.replace(/href="\.\.\/\.\.\/开始学习.html#([^"]+)"/g,(m,k)=>articles.some(ar=>ar.includes('id="'+k+'"'))?'href="#'+k+'"':web?m:'')
 text=text.replace('</style>',(!web?'@media print{article{break-before:page!important;margin-top:0!important}}':'')+'</style>')
 if(!text.includes('<script src="../../实验室/装置数据.js"></script>'))throw Error('样章装置数据路径')
 const name=out+(web?'试排':'纸本')+'.html';fs.writeFileSync(p.join(dir,name),text);return name
}
function inspect(){
 let all=[],tiny=[],over=[]
 for(const art of document.querySelectorAll('article')){
  let rect=art.getBoundingClientRect(),bottom=rect.top+784,n=0,m=0,gs=[]
  let first=art.querySelector('.scene')
  for(let el of art.querySelectorAll('*')){
   let box=el.getBoundingClientRect()
   if(!box.width||!box.height||el.closest('.extend:not([open]) > :not(summary)'))continue
   if(el.scrollWidth>el.clientWidth+2&&el.clientWidth>0&&!el.matches('.expression,.visual'))over.push([art.id,el.tagName,el.className,el.textContent.slice(0,34),el.scrollWidth-el.clientWidth])
   if(el.closest('math,sub,sup')||el.matches('tspan')||!el.childNodes.length)continue
   const own=[...el.childNodes].filter(t=>t.nodeType===3&&t.data.trim().length)
   if(!own.length)continue
   let size=parseFloat(getComputedStyle(el).fontSize)*(el.getScreenCTM?el.getScreenCTM().a:1)
   if(size<17.97)tiny.push([art.id,el.tagName,el.textContent.slice(0,30),size])
   if(el.matches('text'))gs.push(size)
   for(let t of own){
    const range=new Range();range.selectNodeContents(t)
    const rects=[...range.getClientRects()].filter(b=>b.width&&b.height)
    if(!rects.length)continue
    let visible=rects.filter(b=>b.top<bottom).length
    n+=Math.round(t.data.replace(/\s+/g,'').length*visible/rects.length)
    m+=visible
   }
  }
  all.push({section:art.id,firstScreenNonwhiteApprox:n,mainSize:getComputedStyle(art.querySelector('p:not(.scene)')).fontSize,lead:getComputedStyle(first).fontSize,navSize:getComputedStyle(document.querySelector('nav')).fontSize,graphMinPx:Math.round(Math.min(...gs)*100)/100})
 }
 return {width:document.body.scrollWidth,all,tiny,over}
}
async function runTest(){
 let www=make('开始学习.html',true),prn=make('印刷底稿/主教材.html',false)
 await openLocal(prn,950,1050);await require('./本地排印.cjs').allPages()
 if(await run('document.querySelectorAll("figure:not(:has(svg))").length')) throw Error('图缺失')
 await run('Promise.all([...document.querySelectorAll("svg image")].map(e=>{let i=new Image();i.src=e.getAttribute("href");return i.decode()})).then(()=>true)')
 let pdf=await send('Page.printToPDF',{printBackground:true,preferCSSPageSize:true,generateDocumentOutline:true,generateTaggedPDF:true})
 fs.writeFileSync(p.join(dest,'四节抽样.pdf'),Buffer.from(pdf.data,'base64'))
 await openLocal(www,390,844,2,true);await require('./本地排印.cjs').allPages()
 let data=[]
 for(let width of [390,360,820]){
  await send('Emulation.setDeviceMetricsOverride',{width,height:844,mobile:width<500,deviceScaleFactor:2})
  await new Promise(r=>setTimeout(r,125))
  let stats=await run('('+inspect.toString()+')()')
  console.log(JSON.stringify(stats));data.push(stats)
  if(width===390){
   for(let id of secs.concat(['lab-condense','s7.2.4','lab-bath'])){
    let anchor=(secs.includes(id)?'s':'')+id
    if(!await run('!!document.getElementById("'+anchor+'")'))continue
    await run('document.getElementById("'+anchor+'").scrollIntoView({block:"start"})')
    await new Promise(r=>setTimeout(r,70))
    let d=await send('Page.captureScreenshot')
    fs.writeFileSync(p.join(dest,'手机'+id+'.png'),Buffer.from(d.data,'base64'))
   }
  }
 }
 fs.writeFileSync(p.join(dest,'屏幕测量.json'),JSON.stringify(data,null,2))
 execFileSync('python3',[p.join(__dirname,'样张测量.py')],{stdio:'inherit'})
 for(const name of [www,prn])fs.unlinkSync(p.join(dir,name))
}
runTest().catch(e=>{console.error(e);process.exitCode=1}).finally(stop)
