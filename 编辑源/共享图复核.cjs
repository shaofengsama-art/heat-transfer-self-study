// 只通过文档相对路径加载。逐个检查装置的全部变体、横竖封面与媒体。
const {openLocal,run,dir,stop,send}=require('./本地排印.cjs')
const fs=require('fs'),p=require('path'),assert=require('node:assert/strict'),{fileURLToPath}=require('url')
async function resources(){
 const photos=Object.values(apparatus[0])
 const used=new Set(),traces=[]
 const imgs=()=>[...document.querySelectorAll('.apparatus image')].map(i=>i.getAttribute('href'))
 for(const box of document.querySelectorAll('[data-lab]')){
  for(const b of box.querySelectorAll('.changes button')){
   b.click();traces.push(box.dataset.lab)
   for(const i of box.querySelectorAll('.apparatus image'))used.add(i.getAttribute('href'))
  }
 }
 for(const v of imgs())used.add(v)
 const posters=new Set(),films=new Set()
 for(const v of document.querySelectorAll('video')){
  const fname=v.closest('[data-lab]').dataset.lab
  for(const name of ['wide','phone'])films.add(v.dataset[name])
  posters.add(v.dataset.poster)
  const actual=v.getAttribute('poster')
  posters.add(actual)
  if(actual===v.dataset.poster)posters.add(actual.replace('-v.jpg','-h.jpg'))
  if(!(v.src.includes('.mp4')&&actual.includes(fname)))throw Error(actual)
 }
 const union=[...new Set([...photos,...posters,...document.querySelectorAll('.cinema img')].map(v=>new URL(v.src||v,document.baseURI).href))]
 const decoded=await Promise.all(union.map(async href=>{
  const i=new Image();i.src=href
  await i.decode()
  return [i.src,i.naturalWidth,i.naturalHeight]
 }))
 const links=[...document.querySelectorAll('[src],video,[poster],image[href],link[href]')].flatMap(e=>['src','href','poster','data-wide','data-phone','data-poster'].map(k=>e.getAttribute(k))).filter(Boolean)
 return {decoded,used:[...used].sort(),photos:photos.sort(),posters:[...posters].sort(),states:traces.length,
  videos:[...films].sort(),links:links.map(k=>new URL(k,document.baseURI).href),remote:performance.getEntriesByType('resource').filter(e=>!e.name.startsWith('file:')).map(e=>e.name),slides:Object.keys(labCaptions).length}
}
async function main(){
 let report=[],seen
 for(const file of ['开始学习.html','实验室/实验图解.html',...process.env.BOOK_TEST_ROOT?[]:['印刷底稿/主教材.html']]){
  const html=fs.readFileSync(p.join(dir,file),'utf8')
  assert(!/data:image|;base64,|<base\b/i.test(html))
  await openLocal(file,1260,860)
  await send('Network.enable');await send('Network.setBlockedURLs',{urls:['http://*','https://*']})
  const result=await run('('+resources.toString()+')()')
  const {decoded,links,photos,used,slides,videos,states,posters,remote}=result
  assert.deepEqual([decoded.length,photos.length,slides,videos.length,posters.length,states],[48,26,11,22,22,90])
  assert.deepEqual(remote,[])
  assert.deepEqual(used,photos)
  const names=[]
  for(const url of [...links,...decoded.map(r=>r[0])]){
   const target=fileURLToPath(url),name=p.relative(dir,target)
   assert(!name.startsWith('..')&&fs.statSync(target).isFile(),url)
   assert(name.startsWith('实验室/'),name);names.push(name)
  }
  const all=decoded.map(([url,w,h])=>{
   const name=p.basename(fileURLToPath(url))
   if(name.endsWith('.jpg'))assert.deepEqual([w,h],name.endsWith('-v.jpg')?[540,783]:[960,540])
   else assert(w>=800&&16*h===w*9,name+' '+w+'x'+h)
   return name
  }).sort()
  if(seen)assert.deepEqual(all,seen);seen=all
  const data={file,bytes:Buffer.byteLength(html),webp:photos.length,posters:posters.length,decoded:decoded.length,clips:videos.length,states,remote,assets:all}
  report.push(data);console.log(file,data.bytes,'字节，解码',data.decoded,'图、外部请求',remote.length)
 }
 if(!process.env.BOOK_TEST_ROOT)fs.writeFileSync(p.join(dir,'核验','共用资源复核.json'),JSON.stringify(report,null,2))
}
main().catch(e=>{console.error(e);process.exitCode=1}).finally(stop)
