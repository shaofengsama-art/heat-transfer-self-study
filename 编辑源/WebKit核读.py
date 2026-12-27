"""在 macOS 的隔离 WebKit 视图检查成品。可在重新排印后另行执行。"""
import json, subprocess, tempfile, hashlib, platform, os
from pathlib import Path
S=Path(__file__).resolve().parent
B=Path(os.environ.get('BOOK_TEST_ROOT',S.parent)).resolve()
widths=[320,324,330,335,345,347,350,353,354,360,375,390,414,540,541,680,735,736,796,801,820,829,830,858,960,1280]
files=['开始学习.html','实验室/实验图解.html']
src=(S/'阅读尺寸.cjs').read_text()
src=src[src.index('async function ready()'):src.index('async function main()')]
# 隐藏的独立视图没有前台绘制时钟，读取尺寸以触发布局。
frame='const frames=()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))'
assert src.count(frame)==1
src=src.replace(frame,'const frames=async()=>{document.body.offsetHeight}')
src+="""
await ready()
const m=examine(false)
const lab=file.startsWith('实验室')
const videos=document.querySelectorAll('.labunit video').length
const resources=Object.values(apparatus[0])
const decode=await Promise.all(resources.map(async href=>{const i=new Image();i.src=href;await i.decode();return i.naturalWidth>=800&&i.naturalWidth*9===16*i.naturalHeight}))
const toggles=[...document.querySelectorAll('video')].filter(v=>v.defaultMuted&&v.muted&&v.closest('.clip')?.querySelector('.talk')?.textContent==='开启讲解').length
const curves=document.querySelectorAll('#evolution polyline').length
const pass=toggles===11&&curves===(lab?0:3)&&decode.length===26&&decode.every(Boolean)&&!!document.querySelector('nav,a')&&m.width===expected&&m.scrollWidth===expected&&videos===11
 &&!m.small.length&&!m.overflow.length&&!m.escaped.length&&m.labs===19&&m.scrollFigures===0
 &&m.figures===(lab?0:__FIGURES__)&&(lab||m.mathUnits>0)
const result={...m,pass,file,expected,videos,toggles,curves,decoded:decode.length}
delete result.svgSubscripts
return result
"""
src=src.replace('__FIGURES__',str(len((S/'图题.txt').read_text().splitlines())))
def sums():return {name:hashlib.sha256((B/name).read_bytes()).hexdigest() for name in files}
start=sums()
with tempfile.TemporaryDirectory(prefix='heat-webkit-') as d:
 output=Path(d)/'read'
 js=Path(d)/'check.js'
 js.write_text(src)
 subprocess.run(['xcrun','clang','-O2','-fobjc-arc','-framework','AppKit','-framework','WebKit',str(S/'WebKit核读.m'),'-o',str(output)],check=True)
 proc=subprocess.run([str(output),str(B),str(js),*map(str,widths)],capture_output=True,text=True,timeout=210)
 values=[json.loads(line) for line in proc.stdout.splitlines()]
 if proc.stderr:print(proc.stderr[-1500:])
 for r in values:
  if not r['pass']:print(r['file'],r['width'],r['scrollWidth'],r['small'][:3],r['overflow'][:3],r['escaped'][:3])
 proc.check_returncode()
 assert [(r['file'],r['width']) for r in values]==[(f,w) for f in files for w in widths]
 assert all(r['pass'] for r in values) and sums()==start
 out={'系统':'macOS '+platform.mac_ver()[0],'视口':widths,'指纹':start,'测量':values}
 if 'BOOK_TEST_ROOT' not in os.environ:
  (B/'核验/WebKit阅读尺寸.json').write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n')
 print('WebKit',len(values),'组页面与视口，普通文字或图字过小、公式越界和横向溢出均为 0。')
