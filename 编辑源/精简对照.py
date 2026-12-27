"""用原入口与当前入口的同口径渲染结果，写出可按节核查的编辑记录。"""
from pathlib import Path
from html import escape
from statistics import mean
import csv, json, re, hashlib
S=Path(__file__).resolve().parent
B=S.parent
A=B/'核验'
Q=A/'精简'
before=S/'追溯/前版主线.json'
def load(p):return json.loads(p.read_text())
def rows(p):
 with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def table(p,header,seq):
 with (Q/p).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(header);w.writerows(seq)
def count(data,field):return sum(r[field] for r in data)
def pct(x,y):return round(100*(y/x-1),1) if x else 0
def labels(rows):return {r['i']:r for r in rows}
def summarize(a,b):
 stats={}
 for field in ['main','example','compact','plus','plusLines','figures','experiments','eqs','steps','qs','task','answer']:
  u,v=map(lambda x:count(x,field),(a,b))
  stats[field]=[u,v]
 for field in ['n','heading','lead']:
  stats[field]=[round(mean(r['phone'][field] for r in data),1) for data in (a,b)]
 stats['initial']=[sum(r['phone']['readoutEnd'] is not None and 0<r['phone']['readoutEnd']<=844 for r in d) for d in (a,b)]
 return stats
def pos(t):return t if t is not None else ''
def digits(x):return f'{x:,}'
def pair(x):return ' → '.join(digits(k) for k in x)
def run():
 old,now=load(before),load(Q/'主线实测.json')
 assert len(old)==len(now)==74
 oldid,newid=labels(old),labels(now)
 secs=[r for r in rows(A/'目录与正文定位.csv') if r['层级']=='2']
 assert list(oldid)==list(newid)==[k['编号'] for k in secs]
 chapters=[s.split('|')[0] for s in (S/'标题.txt').read_text().splitlines()]
 assert len(chapters)==13
 stat=summarize(old,now)
 chapter_data=[]
 for c,title in enumerate(chapters):
  a,b=[[k for k in values if k['i'].startswith(str(c)+'.')] for values in (old,now)]
  d=summarize(a,b)
  chapter_data.append([c,title,len(a),*d['main'],pct(*d['main']),*d['compact'],*d['plus'],*d['steps'],*d['qs'],*d['figures'],*d['experiments'],*d['task'],*d['answer']])
 head=['章','学科名称','节数','前版主线','本版主线','主线变动百分比']
 for field in ['含图式表','选读','例块','章题','原理图','装置','章题题干','章题提示解析错因']:head+=['前版'+field,'本版'+field]
 table('按章对照.csv',head,chapter_data)
 tab=[];pages=[]
 for item in secs:
  key=item['编号'];t=item['学科名称'];page=item['主教材实物页']
  a=oldid[key];b=newid[key]
  assert a['i']==b['i'] and all(a[n]==b[n] for n in ['qs','experiments']) and all(b[n]>=a[n] for n in ['figures','steps']),key
  oldp,newp=a['phone'],b['phone']
  v=[key,t,int(page),a['main'],b['main'],pct(a['main'],b['main'])]
  for f in ['compact','plus','steps','qs','figures','experiments','task','answer','each']:v.extend([a[f],b[f]])
  for f in ['n','heading','lead','firstVisual','readoutEnd','firstExample']:v.extend([pos(oldp[f]),pos(newp[f])])
  v+=['首屏'+key+'.png','../正文'+key+'.png']
  tab.append(v)
  for img in v[-2:]:assert (Q/img).is_file()
  prior=S/'追溯/前版首屏'/(key+'.png')
  lead=next(x.split('|')[1] for x in (S/('%02d.txt'%int(key.split('.')[0]))).read_text().splitlines() if x.startswith('#'+key+'|'))
  lead=re.sub(r'<[^>]+>','',lead)
  pages.append({'key':key,'title':t,'page':int(page),'lesson':lead,'oldImg':prior.is_file(),'main':[a['main'],b['main']],'titleY':[oldp['lead'],newp['lead']],'screen':[oldp['n'],newp['n']],'end':[oldp['readoutEnd'],newp['readoutEnd']]})
 head=['节号','名称','本版主教材实物页','前版主线','本版主线','主线变动百分比']
 for field in ['含图式表','选读','例块','章题','原理图','装置','章题题干','章题提示解析错因','最长主线段落','首屏字符','首屏标题类字符','首段顶边 px','首图顶边 px','首次装置读数底边 px','首例顶边 px']:head+=['前版'+field,'本版'+field]
 head+=['本版首屏','本版纸本']
 assert all(len(x)==len(head) for x in tab)
 table('逐节对照.csv',head,tab)
 stats={'对照入口SHA256':'ee755f3702da92f9d37ab39a678129b7c75896aeab1570afe6e57be47f4d8f18','当前入口SHA256':hashlib.sha256((B/'开始学习.html').read_bytes()).hexdigest(),'基准摘要SHA256':hashlib.sha256(before.read_bytes()).hexdigest(),'主线变动节数':sum(b['main']!=a['main'] for a,b in zip(old,now)),'差值顺序':'前版，本版','汇总':stat,'主线变动百分比':pct(*stat['main']),'主线含选读':[stat['main'][i]+stat['plus'][i] for i in (0,1)],'图式表及选读':[stat['compact'][i]+stat['plus'][i] for i in (0,1)],'前版实图数':sum(t['oldImg'] for t in pages)}
 (Q/'精简统计.json').write_text(json.dumps(stats,indent=2,ensure_ascii=False)+'\n')
 chart=''.join(f'<tr><td>{c}　{escape(name)}</td><td>{digits(x)}</td><td>{digits(y)}</td><td>{z}%</td></tr>' for c,name,_,x,y,z,*etc in chapter_data)
 doc='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>全书修订与版面核查</title>
<style>*{box-sizing:border-box}body{color:#132d31;background:#fcfbf6;font:19px/1.68 "PingFang SC",system-ui,sans-serif;margin:0 auto;padding:22px;max-width:1100px}
 a{color:#00554e;text-underline-offset:4px}h1,h2,h3{font-family:Songti SC,serif;color:#073f40;line-height:1.4}h1{font-size:1.9em;margin:.5em 0}h2{font-size:1.38em}h3{font-size:1.19em}b{color:#973b20}
 details{margin-block:20px;border-block:1px solid #a1bab0;padding-block:10px}summary{cursor:pointer;font-weight:620}
 table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}th,td{padding:6px;text-align:right;border-bottom:1px solid #9dbdb5}th:first-child,td:first-child{text-align:left}
 button,select{font:inherit;color:#064646;border:1px solid #0c514e;padding:.45em .6em;border-radius:6px;background:#fff;cursor:pointer}button:disabled{opacity:.6}
 .pick{display:flex;flex-wrap:wrap;gap:8px}select{flex:1;min-width:12em;max-width:100%}
 .photos{display:flex;flex-wrap:wrap;gap:24px;justify-content:center}figure{margin:0;max-width:100%}img{vertical-align:top;display:block;border:1px solid #9cb3af;max-width:100%;height:auto}figcaption{margin:10px 0;font-weight:630}
 #lead{border-left:4px solid #c46736;padding-left:1em}p{margin:.68em 0}#sizes{display:flex;gap:10px;flex-wrap:wrap}#sizes span{padding-right:1em}
 @media(max-width:600px){body{font-size:18px;padding:12px}select{flex-basis:100%;width:100%}td,th{font-size:18px;padding:4px 2px}.photos{gap:6px}.pic{overflow:auto}.pic img{max-width:none}}</style>
<main><a href="../../开始学习.html">打开正式教材</a>　<a href="../本批核验说明.md">核验说明</a>
<h1>全书修订与版面核查</h1>
<p>@@summary@@</p>
<details><summary>分章数据与计数口径</summary>
<p>基准版和本版都在 1280 px 宽视口读取。主线统计节内直接可见的导入、正文、例题和辨析框的非空字符，含行内公式，不计自动例号、标题、单列公式、图、表、选读和节末习题。另列加入图式表的口径，计显示的图注、文字标记和表格，排除按钮、重复转置表、交互读数及题答。选读取去掉折叠标题后的内容字符，含图式表，单列统计。字符数不能衡量学习效果。</p>
<table><thead><tr><th>章</th><th>前版</th><th>本版</th><th>变动</th></tr></thead><tbody>@@chart@@</tbody></table>
<p>@@more@@</p>
<p><a href="按章对照.csv">按章数据</a>　<a href="逐节对照.csv">逐节数据</a>　<a href="精简统计.json">汇总与文件标识</a>　<a href="../纸本字号.csv">纸本字号</a></p></details>
<h2>逐节查看首屏和 PDF 实际页</h2>
<div class="pick"><select id="s" aria-label="选择节号"></select><button id="prev">上一节</button><button id="next">下一节</button></div>
<h3 id="title"></h3><p id="lead"></p><div id="sizes"></div><p id="links"></p>
<div class="photos"><figure id="left"><figcaption>前版的首屏</figcaption><div class="pic"><img width="390" height="844" id="old" alt="前版的首屏"></div></figure>
<figure><figcaption>本版首屏</figcaption><div class="pic"><img id="phone" width="390" height="844" alt="本版首屏"></div></figure></div>
<p>首屏为 Chrome 的 390 × 844 px 视口。首段位置从屏幕顶端量到导入段上缘。首屏字符按完整显示的非空字符估算，含标题和图示文字，不含顶栏和题目。页面窄时可横移查原图。</p>
<figure><figcaption id="paperCap"></figcaption><a id="full"><div class="pic"><img id="paper" alt="本节纸本实际页"></div></a></figure>
</main><script>
const rows=@@data@@, e=id=>document.getElementById(id), sel=e('s')
rows.forEach((r,k)=>sel.add(new Option(r.key+'　'+r.title,k)))
function render(i){
 const d=rows[i]
 sel.value=i;e('prev').disabled=i===0;e('next').disabled=i===rows.length-1
 e('title').textContent='§'+d.key+'　'+d.title;e('lead').textContent=d.lesson
 const m=['主线 '+d.main.join(' → ')+' 字符','首段 '+d.titleY.join(' → ')+' px','首屏 '+d.screen.join(' → ')+' 字符']
 if(d.end[0]!=null&&d.end[1]!=null)m.push('装置读数底边 '+d.end.join(' → ')+' px')
 e('sizes').replaceChildren(...m.map(s=>{let a=document.createElement('span');a.textContent=s;return a}))
 e('left').hidden=!d.oldImg
 if(d.oldImg)e('old').src='../../编辑源/追溯/前版首屏/'+d.key+'.png'
 e('phone').src='首屏'+d.key+'.png';e('paper').src=e('full').href='../正文'+d.key+'.png'
 e('paperCap').textContent='本版主教材第 '+d.page+' 页，点图看原尺寸'
 e('links').innerHTML='<a href="../../开始学习.html#s'+d.key+'">进入本节</a>　<a href="../../主教材.pdf#page='+d.page+'">打开 PDF</a>'
}
function refresh(){let i=rows.findIndex(r=>'#'+r.key===location.hash);render(i<0?rows.findIndex(r=>r.key==='7.2'):i)}
function go(i){if(rows[i])location.hash=rows[i].key}
sel.onchange=()=>go(+sel.value);e('prev').onclick=()=>go(+sel.value-1);e('next').onclick=()=>go(+sel.value+1)
window.onhashchange=refresh;refresh()</script></html>'''
 doc=doc.replace('@@summary@@',f"74 节主线共 <b>{pair(stat['main'])}</b> 个非空字符，变动 {pct(*stat['main'])}%。现有 {stat['steps'][1]} 个跟算例、{stat['qs'][1]} 道章题、{stat['figures'][1]} 幅原理图和 {stat['experiments'][1]} 组装置。")
 doc=doc.replace('@@chart@@',chart).replace('@@more@@',f"含图式表的主线为 {pair(stat['compact'])} 个字符，另有选读 {pair(stat['plus'])} 个字符。合计 {pair(stats['图式表及选读'])} 个字符。章题题干 {pair(stat['task'])} 个字符，提示、解析和错因 {pair(stat['answer'])} 个字符，均不计自动题号和导航。首屏平均标题类文字 {pair(stat['heading'])} 个字符。{stats['前版实图数']} 节附前版首屏，全部 74 节附本版首屏和纸本页。")
 doc=doc.replace('@@data@@',json.dumps(pages,ensure_ascii=False).replace('</','<\\/'))
 (Q/'逐节查看.html').write_text(doc)
 print(f"全书 74 节，主线 {pair(stat['main'])} 个非空字符，变动 {pct(*stat['main'])}%。含图式表与选读 {pair(stats['图式表及选读'])}。")
if __name__=='__main__':run()
