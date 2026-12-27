// node 排片.cjs /path/frames [windplate ...] [--test] [--check] [--phone|--wide]
const fs=require('fs'),p=require('path'),{once}=require('events'),{spawn}=require('child_process')
const {openLocal,run,stop,dir}=require('../本地排印.cjs')
const test=process.argv.includes('--test'),check=process.argv.includes('--check')
const tmp=process.argv[2],keys=process.argv.slice(3).filter(n=>n[0]!=='-')
const fmt=n=>String(n+1).padStart(4,'0')
const read=s=>fs.readFileSync(p.join(__dirname,s),'utf8')
const parse=f=>JSON.parse(read(f))
const image=s=>'data:image/png;base64,'+fs.readFileSync(s).toString('base64')
const code=read('双屏影片.js').replace('/* 新装置 */',()=>read('设备与设计影片.js'))
const all=read('分镜.txt').trim().split('#').slice(1).map(s=>{
 let [head,...shots]=s.trim().split('\n'),[key,name,end,poster,title,sec]=head.split('|')
 return {key,name,end:+end,poster:+poster,title,sec,frames:shots.map(l=>{let [t,part,burn,transcript]=l.split('|');return {t:+t,part,burn,transcript}})}
})
function pose(k,t){
 if(k==='shield'&&t>=5&&t<8)return Math.round(Math.min(72,(t-5)*24))
 if(k==='layout'&&t>=18&&t<22)return Math.round(Math.min(96,(t-18)*24))
 if(k==='bath')return t<9?Math.round(Math.min(64,Math.max(0,(t-4)*24))):null
 if(k==='wall')return t<4||t>=20?null:Math.round(Math.min(80,Math.max(0,Math.min((t-10)*24,48),48+(t-18)*24)))
 if(k==='fin')return t<6||t>=8?null:Math.min(48,Math.round((t-6)*24))
 return null
}
const transitions={
 shield:[[5,8],[36,41]],exchanger:[[12,19],[26,33]],diffusion:[[12,19],[34,40]],layout:[[18,22],[32,35.8]],
 wall:[[10,12],[18,19+8/24]],bath:[[4,4+64/24],[9,15],[20,25],[28,34],[39,45],[49,53]],fin:[[6,8],[20,26]],
 windplate:[[20,27],[27,34],[34,41]],tubebank:[[5,7],[11,14.5],[17,21.2]],
 condense:[[20,27],[27,34]],spectrometer:[[5,9.1],[12,16.1],[19,23.1]]}
function canonical(k,t,item){
 let v=item.frames.findLast(z=>z.t<=t).t
 for(let [a,b] of transitions[k]){if(t>=a&&t<b)return t;if(t>=b)v=Math.max(v,b)}
 return v
}
async function one(item,port){
 let k=item.key,folder=p.join(dir,'核验','短片',k+(port?'-竖屏':''))
 if(!check)fs.mkdirSync(folder,{recursive:true})
 const outdir=p.join(dir,'实验室',port?'竖屏':'')
 fs.mkdirSync(outdir,{recursive:true})
 let target=p.join(outdir,item.name+'.mp4'),staging=p.join(outdir,'.'+item.name+'.partial.mp4')
 const datasets=[k==='shield'?['noscreen',k]:k==='layout'?['layoutb',k]:k==='tubebank'?['inlinebank','widebank',k]:k==='fin'?['bare','onefin','five',k]:[k]][0]
 let marks={},images={},poses=[]
 for(let name of datasets){marks[name]=parse('渲染/'+name+'.json');images[name]=image(p.join(__dirname,'渲染',name+'.png'))}
 if(['wall','fin'].includes(k))poses=JSON.parse(fs.readFileSync(p.join(tmp,'示教',k,'projection.json'),'utf8'))
 const input=[item,parse('工况/'+k+'.json'),marks,poses,images,port]
 await run(code+'\nlabSeries(...'+JSON.stringify(input)+').then(m=>{window.movie=m;return true})')
 let loaded=new Set(),min=1e4
 async function draw(t,format){
  let j=pose(k,t)
  if(j!==null&&!loaded.has(j)){
   let path=k==='bath'?p.join(tmp,'入水','fall_'+fmt(j)+'.png'):p.join(tmp,'示教',k,k+'_'+fmt(j)+'.png')
   await run('movie.load("motion'+j+'","'+image(path)+'").then(()=>true)')
   loaded.add(j)
  }
  return await run('movie.frame('+t+',"'+format+'")')
 }
 const samples=[...new Set([...item.frames.map(f=>f.t),item.poster,...transitions[k].map(([a,b])=>Math.floor((a+b)/2))])].sort((a,b)=>a-b)
 // 按成片的实际 24 fps 时序检查。静帧在编码时复用，按同一规则合并。
 const times=check?[...new Set(Array.from({length:item.end*24},(_,j)=>canonical(k,j/24,item)))]:samples
 let errors=[],labels=0,margin=Infinity
 for(let t of times){
  try{
   let [q,n,m]=await draw(t,'check')
   if(!(q>=(port?59:39)&&n>0&&m>=8))throw Error('排字超限 '+JSON.stringify({q,n,m}))
   min=Math.min(q,min);labels+=n;margin=Math.min(margin,m)
   if(!check){let v=await draw(t,'image/png');fs.writeFileSync(p.join(folder,String(t).padStart(2,'0')+'s.png'),Buffer.from(v,'base64'))}
  }catch(e){errors.push([t,e.message.split('Error: ').at(-1).slice(0,160)])}
 }
 if(errors.length){console.error('检查失败',k,port,errors);process.exitCode=1;return}
 if(check)console.log([k,port?'竖屏':'宽屏',item.end*24,times.length,labels,min,margin.toFixed(3)].join('\t'))
 else console.log(k,port?'竖屏':'宽屏',samples.length,'个样点，最小字级',min)
 if(check||test)return
 let output=spawn('ffmpeg',['-hide_banner','-loglevel','error','-y','-framerate','24','-c:v','mjpeg','-f','image2pipe','-i','pipe:0','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-threads','5','-crf','16','-g','48','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart','-metadata','title='+item.name,'-metadata','comment=Blender 装置示意与 MATLAB 模型计算，非实验测量。',staging],{stdio:['pipe','ignore','inherit']})
 const done=once(output,'close');let prev=-1,last
 try{
  for(let j=0;j<item.end*24;j++){
   let t=canonical(k,j/24,item)
   if(t!==prev)last=Buffer.from(await draw(t,'image/jpeg'),'base64')
   prev=t
   if(!output.stdin.write(last))await once(output.stdin,'drain')
  }
 }finally{output.stdin.end()}
 let [rc]=await done
 if(rc)throw Error('转码错误 '+rc)
 fs.renameSync(staging,target)
 console.log('输出',item.name,item.end,'秒',Math.round(fs.statSync(target).size/1024),'KiB')
}
async function main(){
 const data=all.filter(it=>!keys.length||keys.includes(it.key))
 if(!data.length)throw Error('影片不存在')
 if(check)console.log(['片名标识','画面','编码帧','去重时刻','文字框','最低设计字级','最小边距'].join('\t'))
 await openLocal('编辑源/物理图版/空白.html')
 for(const item of data)for(let port of process.argv.includes('--phone')?[true]:process.argv.includes('--wide')?[false]:[false,true])await one(item,port)
}
main().catch(e=>{console.error(e);process.exitCode=1}).finally(stop)
