"""核对网页标题和纸本书签、目录、三级定位，以同一份标题表为准。"""
from pathlib import Path
import re,fitz,csv
s=Path(__file__).resolve().parent;b=s.parent;A=b/'核验'
html=(b/'开始学习.html').read_text()
d=fitz.open(b/'主教材.pdf')
toc={t:n for l,t,n in d.get_toc()}; dest=d.resolve_names()
other={k:fitz.open(b/(k+'.pdf')) for k in ['练习册','解析册','考试复习手册']}
sub={};full={};chapter={};out=[]
def img(doc,n,name):
 doc[n-1].get_pixmap(matrix=fitz.Matrix(1.48,1.48)).save(str(A/(name+'.png')))
def norm(t):return re.sub(r'\s+','',t)
def check(n,title):
 assert norm(title) in norm(d[n-1].get_text()),(title,n)
def enter(i,t,level):
 title=i+'　'+t;name='s'+i
 assert '?' not in t and '？' not in t and title in toc,(i,t)
 n=toc[title];check(n,title)
 assert n==dest[name]['page']+1,(i,n,dest[name])
 assert f'href="#s{i}"' in html
 if level==2:
  assert f'<h2>{title}</h2>' in html and f'href="#s{i}">{title}</a>' in html
  for k,doc in other.items():
   assert title in (b/'印刷底稿'/(k+'.html')).read_text()
   if k!='考试复习手册':assert title in {row[1] for row in doc.get_toc()},(k,title)
  full[i]=n
 else:
  assert f'<h3 id="s{i}"><span>{i}</span>　{t}</h3>' in html
  sub[i]=n
 out.append([level,i,t,n,'#'+name])
for c,r in enumerate((s/'标题.txt').read_text().splitlines()):
 ch,*units=r.split('|');assert '？' not in ch and '?' not in ch
 heading=f'第{c}章 {ch}';assert f'<h2>{heading}</h2>' in html
 chapter[c]=toc[heading];check(chapter[c],heading)
 out.append([1,c,ch,chapter[c],f'#ch{c}'])
 for k,doc in other.items():assert f'{c}　{ch}' in {row[1] for row in doc.get_toc()}
 lines=(s/f'{c:02d}.txt').read_text().splitlines()
 for j,t in enumerate(units,1):
  sec=f'{c}.{j}';enter(sec,t,2)
  a=[ln[1:].split(maxsplit=1) for ln in lines if ln.startswith('+'+sec+'.')]
  assert a
  for ix,(i,f) in enumerate(a,1):
   assert i==f'{sec}.{ix}';enter(i,f,3)
assert len(full)==74 and len(chapter)==13
with (A/'目录与正文定位.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['层级','编号','学科名称','主教材实物页','网页锚点']);w.writerows(out)
print('标题与目录一致',len(chapter),'章',len(full),'节',len(sub),'三级知识点')
for t,n in toc.items():
 if t.startswith('目录 ·'):img(d,n,'目录'+str(n))
for anchor,label in [('idxzh','中文主题索引'),('idxen','英文主题索引')]:
 img(d,dest[anchor]['page']+1,label)
for i,n in full.items():
 img(d,n,'正文'+i)
for i,name in {'1.3.2':'1.3三段推导','1.3.5':'1.3多层墙','2.3.7':'2.3临界半径','2.4.4':'2.4总效率','3.3.3':'3.3正交','3.3.4':'3.3截断','3.3.6':'3.3体均','4.3.5':'4.3迭代','4.5.6':'4.5数值校核'}.items():
 img(d,sub[i],'正文'+name)
pages=[norm(p.get_text()) for p in d]
checks=[]
for k,name in [('chart','3.3中心与位置线算图'),('chartheat','3.3放热线算图'),('cutcylinder','3.5短圆柱'),('polarcell','4.2极坐标'),('axisring','4.2轴线'),('threshold','3.1测温时差'),('profiles','3.1三时刻'),('rodflow','4.1热功率'),('finbalance','2.4肋片微段'),('delays','3.3到温时间'),('refine','4.5网格误差'),('bandarea','8.2带内面积')]:
 label=dict(x.split('|') for x in (s/'图题.txt').read_text().splitlines() if x)[k]
 matches=[n for n,t in enumerate(pages,1) if norm(label) in t];assert matches,label
 img(d,matches[-1],'正文'+name);checks.append(['主教材',matches[-1],'正文'+name+'.png'])
for key,v in dest.items():
 if key.startswith('lab-'):img(d,v['page']+1,'装置-'+key[4:])
img(d,full['3.2']+1,'正文3.2续')
for t,n in toc.items():
 if t.startswith('原书查题 ·'):img(d,n,'原书查题'+t.split('第 ')[1].split(' ')[0])
 if t=='原书附录对应表':img(d,n,'附录查数')
img(other['练习册'],3,'习题');img(other['解析册'],len(other['解析册']),'模拟解析')
img(other['考试复习手册'],3,'考纲对照')
# 使用真实书签和当前文件中的数值定位，避免保留上次的页号。
import unicodedata
selected={'5.4.2':'5.4相似方程','5.4.4':'5.4分段功率','6.1.4':'6.1充分发展','6.2.4':'6.2壁温迭代','7.2.4':'7.2物性与凝结量','7.2.5':'7.2横管','7.5.2':'7.5水与铜','8.2.4':'8.2波段积分','8.4.6':'8.4气体温度基准'}
for i,title in selected.items():img(d,sub[i],'正文'+title)
for name,tag,sec in [('6.2单管例','7030','6.2'),('7.2三测点','表7.2-B','7.2'),('7.5双向计算','已知ΔT','7.5'),('8.2探头','1.88μW','8.2'),('8.4温比核对','0.12453','8.4')]:
 matches=[j for j in range(full[sec],full[sec]+12) if tag in unicodedata.normalize('NFKC',pages[j-1])]
 assert matches,(sec,tag)
 img(d,matches[0],'正文'+name);checks.append(['主教材',matches[0],'正文'+name+'.png'])
for k in ('5.4','6.2','7.2','8.2','9.3','9.6','10.3','10.5','11.1','11.3','12.2','12.4'):
 for name in ('练习册','解析册'):
  doc=other[name]
  n=next(page for l,t,page in doc.get_toc() if t.split()[0]==k)
  label=name+k;img(doc,n,label);checks.append([name,n,label+'.png'])
for k in ('5','6','7','8','9','10','11','12'):
 doc=other['考试复习手册']
 n=next(page for l,t,page in doc.get_toc() if t.split()[0]==k)
 label='复习'+k;img(doc,n,label);checks.append(['考试复习手册',n,label+'.png'])
for key,n in full.items():
 checks.append(['主教材',n,'正文'+key+'.png'])
for key,label in {'9.1.4':'9.1方板角系数','9.3.3':'9.3重辐射面','9.6.3':'9.6温度迭代','10.3.3':'10.3多程修正','10.4.3':'10.4效能与出口','10.5.2':'10.5面积与压降','11.2.3':'11.2湿球','11.3.3':'11.3反应层','12.1.2':'12.1效率指标','12.2.3':'12.2网格比较','12.3.3':'12.3拟合误差','12.4.3':'12.4坐标变换'}.items():
 n=sub[key]
 img(d,n,'正文'+label);checks.append(['主教材',n,'正文'+label+'.png'])
for k,label in [('projectray','9.1可见性'),('trianglecavity','9.3三面槽'),('gasgap','9.4气体'),('shellpasses','10.2分程'),('hxpairs','10.3同轴对照'),('pipebypass','10.6热桥'),('filmprofile','11.1气膜'),('reactionpair','11.3浓度剖面'),('layoutnodes','12.2热路'),('tensorflux','12.4各向异性')]:
 title=dict(x.split('|') for x in (s/'图题.txt').read_text().splitlines() if x)[k]
 n=next(i for i,t in enumerate(pages,1) if norm(title) in t)
 img(d,n,'正文'+label);checks.append(['主教材',n,'正文'+label+'.png'])
for k,item in sorted(dest.items()):
 if k.startswith('lab-'):checks.append(['主教材',item['page']+1,'装置-'+k[4:]+'.png'])
with (A/'本批抽页索引.csv').open('w',encoding='utf-8-sig',newline='') as file:
 w=csv.writer(file);w.writerow(['册','本版页码','抽页图片']);w.writerows(checks)
