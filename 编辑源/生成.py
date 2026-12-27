from pathlib import Path
import csv,re
from 章节模板 import *
S=Path(__file__).resolve().parent
B=S.parent
import shutil
(B/'核验').mkdir(exist_ok=True)
for file in (S/'追溯').iterdir():
 if file.name!='原题页与核对状态.csv' and file.is_file() and file.suffix in ('.csv','.md'):shutil.copy2(file,B/'核验'/file.name)
import 主题索引
from 索引生成 import refresh,web_index,print_index,tables
source_lookup=refresh()
D=B/'印刷底稿';D.mkdir(exist_ok=True)
def get(n):return (S/n).read_text()
def link(i,label=''):return f'<a href="#s{i}">{label or i+" "+term(i)}</a>'
routes=[['','']+r.split('|') for r in get('路线.txt').splitlines()]
titles=[r.split('|') for r in get('标题.txt').splitlines()]
points=[r.split('|') for r in get('知识点.txt').splitlines()]
for c,t in enumerate(titles):
 assert len(t)-1==len(points[c])==len(routes[c][2].split())
 routes[c][0]=t[0];routes[c][1]=' '.join(t[1:])
def know(i):
 c,j=map(int,i.split('.'));return points[c][j-1].replace(' ',' · ')
def term(i):
 if i.count('.')==2:return sub[i]
 c,j=map(int,i.split('.'));return titles[c][j]
unit={}; qs=[];groups={};figs=[]
for path in sorted(S.glob('[0-9][0-9].txt')):
 for line in path.read_text().splitlines():
  if not line:continue
  if line[0]=='#':
   i,name,pre=line[1:].split('|');ch=int(i.split('.')[0]);assert i not in unit
   groups.setdefault(ch,[]).append(i);unit[i]=(term(i),pre,[name],[]);n=0
  elif line[0]=='?':
   level,task,hint,ans,err,back=line[1:].split('|');n+=1
   item=(i+'-'+str(n),level,task,hint,ans,err,back)
   unit[i][3].append(item);qs.append(item)
  else:unit[i][2].append(line)
sub=headings(unit)
diag=[tuple(x.split('|')) for x in get('诊断.txt').splitlines()]
recap=dict(x.split('|') for x in get('复习要点.txt').splitlines())
assert list(recap)==list(unit)
assert all(len(x)==7 and x[6] in sub for x in diag)
def question(q,m):return qrender(q,m,term,link)
def study(i):
 q=''.join('<a href="#s'+key+'">'+key.split('.')[-1]+'　'+title+'</a>' for key,title in sub.items() if key.startswith(i+'.'))
 return '<div class="subs">'+q+'</div>' if q else ''
def cover(title,desc):return '<section class="cover"><header>AI for Education　·　工程热物理</header><h1>传热学</h1><h2 style="color:#f7dfb6">'+title+'</h2><p>'+desc+'</p></section>'
def page(title,content,id=''):return f'<section id="{id or "p"+str(len(content))+str(abs(sum(map(ord,title))))}"><header>传热学　·　自学版</header><h2>{title}</h2>{content}</section>'
from 单位排版 import groupunits,quantity_script
def doc(name,body,web=False):
 html='<!DOCTYPE html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>传热学 · '+name+'</title><style>'+get('书.css')+get('实验.css')+'</style><body>'
 if name=='主教材':html=html.replace('</style>',get('主题索引.css')+'</style>')
 if web:
  html=html.replace('</style>',get('学习工具.css')+get('时间推进.css')+'</style>')+get('学习工具.html')
  body+='<script>'+get('阅读.js')+'\n'+get('查题.js')+'</script>'
 body=body.replace("独立编写　 /　 自学丛书","AI for Education　 /　 独立编写").replace('？。','？').replace('。。','。')
 body='<script>'+quantity_script()+'</script>'+groupunits(body)
 if 'data-lab=' in body:
  if not web:body=body.replace('="实验室/','="../实验室/')
  body+=labs.scripts('实验室/' if web else '../实验室/')
 import json
 names=dict(line.split('|') for line in get('图题.txt').splitlines() if line)
 html+='<main>'+body+'</main><script>'+get('设备关系.js')+'\nconst figNames='+json.dumps(names,ensure_ascii=False,separators=(',',':'))+';\n'+get('图.js').replace('/*EXTRA*/',get('专题图.js')+get('辐射图.js')+get('设备图.js'))+"""
document.addEventListener('click',e=>{let a=e.target.closest('a');if(a&&a.hash){let t=document.getElementById(a.hash.slice(1));if(t&&t.matches('details'))t.open=true}})
</script></body></html>"""
 if web:
  from hashlib import sha256
  tasks=diag+qs+[tuple(t.split('|')) for t in mock.splitlines() if re.match(r'^[FG]\d+\|',t)]
  bank=sha256(json.dumps([q[:3] for q in tasks],ensure_ascii=False).encode()).hexdigest()
  scripts=get('学习工具.js').replace('/*BANK*/',bank)+'\n'+get('随堂计算.js')+'\n'+get('计算面板.js')+'\n'+get('时间推进.js')+'\n'+labs.layout_script()
  # HTML 中 math 自动进入 MathML 命名空间，默认行内。印刷 XML 源保留完整属性。
  # 附录两端使用同一份完整标记，能对工程表逐字节复核。
  part,anchor,remaining=html.partition('<section id="ref">')
  assert anchor
  html=part.replace('<math xmlns="http://www.w3.org/1998/Math/MathML"','<math').replace('<math display="inline">','<math>')+anchor+remaining
  html=html.replace('</body>','<script>'+scripts+'</script></body>')
 ((B/'开始学习.html') if web else (D/(name+'.html'))).write_text(html)
def index(items):
 def chapter(c):
  label=f'<h3 class="ctitle"><a href="#ch{c}">第{c}章　{titles[c][0]}</a></h3>'
  entries=''.join('<div class="entry">'+link(i,i+'　'+unit[i][0])+'</div>' for i in groups[c])
  return '<div class="unit">'+label+entries+'</div>'
 return '<div class="toc">'+''.join(chapter(c) for c in items)+'</div>'
def digital_start():
 import json
 old=[row.split('|') for row in get('追溯/旧版章节目次.txt').splitlines()]
 keys={}
 for c,labels in enumerate(old):
  for j,label in enumerate(labels):
   k=f's{c}.{j}' if j else f'ch{c}'
   if label!=titles[c][j]:keys[k]=[label]
 for line in get('检索别名.txt').splitlines():
  if not line:continue
  target,*tags=line.split('|')
  assert target in sub or target in unit,target
  keys.setdefault('s'+target,[]).extend(tags)
 主题索引.aliases(keys,sub)
 head='''<section class="cover" id="start"><header>AI for Education</header><h1>传热学</h1>
<div class="coverlinks"><a href="#s1.1">开始第 1 章</a><a href="#diagnosis">课前自测</a><a href="#s0.1">第 0 章基础</a><a href="#test">四册 PDF</a></div></section>'''
 parts=['''<section id="menu"><h2>目录</h2>
<input id="find" type="search" placeholder="查知识点或节号，如 3.2" aria-label="搜索节名与知识点" autocomplete="off">
<div id="found" role="status"></div>''']
 for c in groups:
  items=''.join(link(i,i+'　'+unit[i][0]) for i in groups[c])
  summary=f'<summary><span>第{c}章</span><span>{titles[c][0]}</span></summary>'
  parts.append(f'<details class="course" id="menu{c}">{summary}<div class="courseItems">{items}<a href="#ch{c}">本章全部知识点</a></div></details>')
 parts.append('<details class="roadmap"><summary>学习路线与练习分级</summary>'+intro().split('</h2>')[1].split('<h3>章节关系')[0]+'<p>L1 基础 · L2 应用 · L3 选法 · L4 综合 · L5 迁移。* 表示选学。</p></details>')
 parts.append('</section><script>window.findAliases='+json.dumps(keys,ensure_ascii=False,separators=(',',':'))+'</script>')
 return head+''.join(parts)
def intro():
 p=''
 for name,ids,note in [
  ('初学','0.1 0.3 1.2 1.3','认单位、判热流方向、选热阻。'),
  ('跟课','2.2 3.2 5.3 8.2','按节号跟课，推导前写清假设和边界。'),
  ('期末','1.3 2.3 4.4 10.3','先做 L1、L2，隔天重做错题，最后限时模拟。'),
  ('考研','2.4 3.3 5.4 9.3','按大纲选 L3 至 L5，独立列方程、验极限。'),
  ('面试','1.2 5.1 7.4 8.5','给出定义、适用条件和反例。见复习手册。'),
  ('工程','1.6 4.6 6.6 10.5','列出物性来源、压降、误差和适用范围。')]:
  p+=f'<div class="row"><b>{name}</b>　{note}<div>'+ '　'.join(link(i) for i in ids.split())+'</div></div>'
 return page('学习路线与知识地图','<div class="paths">'+p+'</div>'+'''<h3>章节关系</h3>
<p>0 单位与守恒 → 1 热路 → 2 稳态导热 → 3 非稳态导热 → 4 数值解<br>5 对流理论 → 6 单相对流 → 7 相变　　8 辐射定律 → 9 辐射计算<br>10 换热器综合应用　　11 传质　　12 专题与进展</p>
<p>L1 基础 · L2 应用 · L3 选法 · L4 综合 · L5 迁移。* 表示选学。</p><p class="print"><a class="topicTop" href="#stuck">查错索引</a>　<a class="topicTop" href="#idxzh">中文索引</a>　<a class="topicTop" href="#idxen">英文索引</a>　点节末题号进入练习册。</p>''','start')
def extras(name):
 path=S/(name+'.html')
 return path.read_text() if path.exists() else ''
from 复习编排 import oral,generate
root=cover('自学教材','导热　·　对流　·　辐射　·　换热器')+intro()
for k in [0,3,6,8,10]:
 last={0:2,3:5,6:7,8:9,10:12}[k];block=index(list(groups)[k:last+1])
 name='目录 · '+str(k)+' 至 '+str(last)+' 章' if k!=last else '目录 · 第'+str(k)+'章'
 root+=page(name,block,'menu' if not k else 'menu'+str(k))
root+=page('目录 · 模拟实验',labs.print_index(),'lablistprint').replace('<section ','<section class="print" ',1)
fixes=[x.split('|') for x in get('查错.txt').splitlines()]
assert [x[0].rsplit('.',1)[0] for x in fixes]==list(unit)
assert all(x[0] in sub for x in fixes)
def fault_entry(code,label,tip):
 return f'<div class="fix"><a href="#s{code}"><b>{label}</b><span>§{code}</span></a><span>{inline(tip)}</span></div>'
errors=page('易错点与回看索引',''.join(fault_entry(*x) for x in fixes),'stuck')
root+=errors
from 附录表 import cards
selection_cards=cards()
practice_prompt=['<br>'.join(s.split('|')[2:]) for s in get('选型卡.txt').splitlines() if s.startswith('#')]
goals=get('目标.txt').splitlines()
main='';web='';practice='';answer='';review='';ledger=[]
for c,(title,skills,pages,ends) in enumerate(routes):
 blocks='';ex=[]
 for j,(skill,pg) in enumerate(zip(skills.split(),pages.split()),1):
  i=f'{c}.{j}';data=unit.get(i);name,pre,lines,q=data or ('','','',[])
  eqs=[l[1:] for l in lines if l.startswith(('=','&'))]
  ledger.append([i,pg,int(pg)+15 if c else '',skill,name,pre,' / '.join(eqs),','.join(l[1:] for l in lines if l.startswith(('@','$'))),sum(l.startswith('!') for l in lines),','.join(e[0] for e in q),ends,'目录核对，正文见页级记录' if c else '新增'])
  if not data:continue
  if j==1:
   prereq='、'.join(dict.fromkeys(t for x in groups[c] for t in unit[x][1].split() if not t.startswith(str(c)+'.')))
   if prereq=='起点':prereq='基本四则运算'
   else:prereq='　'.join(link(t,'§'+t) for t in prereq.split('、') if t in unit)
   start=f'<section id="ch{c}"><h2>第{c}章 {title}</h2><p>{goals[c]}</p><p>先修 {prereq}</p>'+''.join('<div class="row">'+link(x)+study(x)+'</div>' for x in groups[c])+'</section>'
   if c==0:start=start.replace('</h2>','</h2><a href="#diagnosis">D1–D9　前置知识诊断</a>',1)
   main+=start;web+=start
   if c==0:
    main+=starters(diag,'main',question,page);web+=starters(diag,'web',question,page)
    practice+=starters(diag,'q',question,page);answer+=starters(diag,'a',question,page)
  size='short' if len(name)<18 else 'long' if len(name)<24 else 'wide'
  lead=f'<article class="{size}" id="s{i}"><header>第 {c} 章　/　{title}</header><h2>{i}　{name}</h2><div class="tag" hidden>{know(i)}</div><div class="refs">先修 '+('　'.join(link(s,s) for s in pre.split()) if pre!='起点' else '基本四则运算')+(f'　原书 p.{pg}' if c else '')+'</div>'
  base=lead+render(lines,i,figs)
  numbered=split_questions(q)
  foot='<footer>独立训练　<span class="trainpage"></span>'+'　'.join('<span class="trainid">'+e[0]+' · L'+e[1]+'</span>' for e in numbered)+'</footer>'
  main+=deeper_print(base)+foot+'</article>'
  # 电子正文先呈现结论。该节的先修链接放在例题与动笔练习之间。
  refs=re.search('<div class="refs">.*?</div>',base)[0]
  tiny={'3.3':'time','8.2':'band','9.5':'screen','10.4':'hx'}.get(i)
  tool=f'<div class="calc web" id="calc-{tiny}" data-calc="{tiny}"></div>' if tiny else ''
  if i=='3.2':tool+='<a class="web calcGo" href="#calc-time">§3.3　Bi、Fo 与冷却时间估算</a>'
  if i=='4.4':tool+='<a class="web calcGo" href="#evolution">§4.5　显式与全隐式的动态对照</a>'
  if i=='4.5':
   marker='<h3 id="s4.5.4">'
   assert base.count(marker)==1
   base=base.replace(marker,get('时间推进.html')+marker)
  web+=base.replace(refs,'')+tool+refs+practice_web(i,name,q,question)+'</article>'
  ex.extend(q)
  note=recap[i]
  blocks+='<div class="row"><b>'+i+'　'+skill+'</b>　'+inline(note)+'</div>'
 if not ex:continue
 card=inline(selection_cards[c]);main+=card;web+=card
 for m in ('q','a'):
  s=page(f'{c}　{title}',''.join(practice_section(n,unit[n][0],unit[n][3],m,question) for n in groups[c]),'c'+str(c))
  if m=='q':practice+=s
  else:answer+=s
 review+=page(str(c)+'　'+title,'<div class="mini">'+blocks+'</div><div class="recall"><b>合书复述</b>　'+inline(practice_prompt[c])+'</div>','c'+str(c))+oral(c)
with open(B/'核验/逐节台账.csv','w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow('节号 原书页 扫描页 技能 新标题 前置 主要关系 图 算例块数 训练 复习起页与习题起页及文献起页 状态'.split());w.writerows(ledger)
from 附录表 import symbols,properties
app=extras('附录')
legacy=app[app.index('<table class="thermo"'):app.index('</tbody></table>')+16]
jumpNames=[('symbols0','符号'),('symbols3','一符多义'),*[(f'ref-b{n+1}',t) for n,t in enumerate(['固体','干空气','水和蒸气','表面辐射','函数与首根','污垢与传热系数'])],('ref-tables','原书查表'),('ref-data','常数与出处'),('examples','疑点')]
jump='<div class="apLinks web">'+''.join(f'<a href="#{x}">{t}</a>' for x,t in jumpNames)+'</div>'
app=jump+symbols()+properties(legacy)+app[app.index('</section><section id="ref-tables">'):]
appendix=page('附录 · 物性、符号与查表',inline(app).replace('<!--查数-->',tables()),'ref')+extras('索引')
mock=extras('模拟')
def exams(mode):
 out=''
 for group in mock.split('##')[1:]:
  title,*items=group.strip().splitlines()
  out+=page(title,''.join(question(tuple(t.split('|')),mode) for t in items),'mock'+items[0][0])
 return out
guide=page('自测与纸本','<p><a href="#mockF">期末模拟卷</a>　<a href="#mockG">考研模拟卷</a></p><p><a href="四册合订本.pdf">四册合订本 PDF</a>　题目、解析与知识点可在同一文件中跳转。</p><div class="web">'+''.join(f'<a href="{f}.pdf">{f} PDF</a>　' for f in ['主教材','练习册','解析册','考试复习手册'])+'</div>','test')
labs.standalone()
doc('离线自学',digital_start()+web+guide+exams('web')+web_index(source_lookup,term)+errors+labs.gallery()+appendix,True)
doc('主教材',root+main+appendix+print_index(source_lookup,titles)+主题索引.output())
extra_toc,extra_guide=generate(diag+qs+[tuple(t.split('|')) for t in mock.splitlines() if re.match(r'^[FG]\d+\|',t)])
review+=extra_guide
for title,content,mode,description in [('练习册',practice,'q','按难度分组。写清步骤和单位。'),('解析册',answer,'a','按题号查首步、解答与错因。'),('考试复习手册',review,'r','逐章复习　·　49 道口述　·　选式速查　·　考前清单')]:
 toc=page('按章检索',('' if mode=='r' else '<div class="entry"><a href="#diagnosis">D1–D9　前置知识诊断</a></div>')+''.join(f'<div class="entry"><a href="#c{c}">{c}　{routes[c][0]}</a></div>' for c in groups)+(extra_toc if mode=='r' else '<div class="entry"><a href="#mockF">期末综合模拟</a></div><div class="entry"><a href="#mockG">考研综合模拟</a></div>')+'<p>L1 基础 · L2 应用 · L3 选法 · L4 综合 · L5 迁移</p>','lookup')+(inline(extras('考试')) if mode=='r' else '')
 if mode=='r':toc=toc.replace('id="lookup"','id="lookup" class="reviewmenu"')
 doc(title,cover(title,description)+toc+content+exams(mode) if mode!='r' else cover(title,description)+toc+content)
print(len(unit),len(qs),len(figs))
assert len(qs)==len(set(e[0] for e in qs))
with open(B/'核验/训练映射.csv','w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['题号','分层','回看','起步技能','误区'])
 for code,l,t,h,a,e,r in diag+qs+[tuple(t.split('|')) for t in mock.splitlines() if re.match(r'^[FG]\d+\|',t)]:
  assert term(r) and all((code,l,t,h,a,e,r)),(code,r)
  w.writerow([code,l,r,h,e])

# 写出学术标题与实际图、题、例的关系。明示“被哪道题指向”，不推断技能覆盖。
fig_titles=dict(l.split('|') for l in get('图题.txt').splitlines() if l)
with (B/'核验/逐项内容定位.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f)
 w.writerow(['知识点','标题','网页位置','原书节起页','先修','算例','矢量图','模拟装置','表格数','数学式组数','选读','回看此处的章题'])
 emitted=set()
 for i,(name,pre,body,q) in unit.items():
  j=e=0
  blocks={}
  section=i
  for l in body:
   if l.startswith('+'):
    section=l[1:].split(maxsplit=1)[0]
    assert section in sub
   if not l.startswith(('@','!','$','%',':','&','=')):continue
   entry=blocks.setdefault(section,{'!':[],'@':[],'$':[],'%':[],':':[],'&':[]})
   kind=l[0];data=l[1:].strip()
   if kind=='!':
    e+=1;data=f'例 {i}·{e}'+('（四步）' if '|' in data else '')
   if kind=='@':
    j+=1;data=f'图 {i}·{j} '+fig_titles[data]
   if kind=='$':data=labs.specs[data][1]+' #lab-'+data
   entry['&' if kind=='=' else kind].append(data)
  for t in [i]+[k for k in sub if k.startswith(i+'.')]:
   if t==i and t not in blocks:continue
   x=blocks.get(t,{})
   def listing(key):return ' / '.join(x.get(key,[]))
   assert f'id="s{t}"' in web
   cells=[t,term(t),'#s'+t,next(r[1] if not i.startswith('0.') else '新增' for r in ledger if i==r[0]),pre,listing('!'),listing('@'),listing('$'),len(x.get('%',[])),len(x.get('&',[])),listing(':'),' '.join(k[0] for k in qs if k[-1]==t)]
   w.writerow(cells);emitted.add(t)
assert emitted.issuperset(sub)

