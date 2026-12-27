"""对已生成的四册、两个入口、逐题索引和链接目标作结构验收。"""
from pathlib import Path
from collections import Counter,defaultdict
from urllib.parse import unquote
import fitz,csv,re,json
S=Path(__file__).resolve().parent;B=S.parent;A=B/'核验'
def data(name):
 with (A/(name+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.reader(f))[1:]
html=(B/'开始学习.html').read_text()
assert not any(x in html for x in ['？。','。。','？？','$$','\\frac','尚未开放','«','»'])
for path,expected in [('开始学习.html','实验室/'),('实验室/实验图解.html',''),('印刷底稿/主教材.html','../实验室/')]:
 page=(B/path).read_text()
 assert re.findall(r'<script\b[^>]*\bsrc="([^"]+)"',page)==[expected+'装置数据.js']
 assert page.count('<script src=')==1 and 'data:image/' not in page
 assert not re.search(r'<(?:image|img|video|script|link|iframe|object|audio|source)\b[^>]*\b(?:href|src|poster|data)=["\x27](?:https?:|//|/|file:)',page,re.I)
 assert 'http' not in (B/'实验室/装置数据.js').read_text()
assert not re.search(r'<(?:image|img|video|script|link)\b[^>]*\b(?:href|src)="https?:',html)
q=data('训练映射');ids={r[0] for r in q}
from 导航复核 import source_check,paper
source_check(q,html)
secs=data('逐节台账');topics=data('目录与正文定位')
terms={i for l,i,*_ in topics if l in ('2','3')}
assert len(secs)==len(set(r[0] for r in secs))==74
assert all(v[3]==v[4] and v[0] in terms for v in secs)
assert len(q)==len(ids) and all(row[2] in terms and all(row) for row in q)
for k in 'qa':
 codes=re.findall(r'id="'+k+r'(\d+\.\d+-\d+|[DFG]\d+)"',html)
 assert len(codes)==len(ids) and set(codes)==ids
assert html.count('<summary>第一步</summary>')==html.count('<summary>解答与错因</summary>')==len(ids)
labs=re.findall(r'data-lab="([a-z]+)"',html)
figs=re.findall(r'<figure [^>]*data-fig="([a-zA-Z0-9]+)"',html)
figNames=set(r.split('|')[0] for r in (S/'图题.txt').read_text().splitlines() if r)
assert len(figNames)==len((S/'图题.txt').read_text().splitlines()),'图的识别名重复'
assert set(figs)==figNames,(figNames-set(figs),set(figs)-figNames)
assert len(labs)==len(set(labs))==19
videos=sorted((B/'实验室').glob('*.mp4'))
from 实验对照 import media
vvert=sorted((B/'实验室/竖屏').glob('*.mp4'))
assert len(videos)==len(vvert)==11 and set(p.name for p in videos)==set(p.name for p in vvert)==set(media.values())
assert len(videos)==11 and html.count('<video ')==len(videos)
assert html.count('<details class="course"')==13 and html.count('<details class="roadmap"')==1
assert len(re.findall(r'<details[ >]',html))==2*len(ids)+len(labs)+len(videos)+html.count('<details class="extend"')+14+13
assert html.count('<details class="retrieval web">')==13 and html.count('class="choicecard"')==13
assert not re.search(r'<details[^>]* open(?:[ =>])',html)
assert all(kw in html for kw in ['read-hx','swap-layout','各块最高温度'])
assert html.count('<div class="reveals">')==len(ids)
from 实验图 import specs
for f in S.glob('[0-9][0-9].txt'):
 for raw in f.read_text().splitlines():
  if raw.startswith('+'):where=raw[1:].split()[0]
  if raw.startswith('$'):assert specs[raw[1:]][0]==where,(raw,where,'实验与知识点不一致')
source=data('原书习题逐题定位');reviews=data('原书复习题逐题定位')
subtitles={i:t for lev,i,t,*_ in topics if lev=='3'}
baseline=json.loads((S/'追溯/既有图与知识点.json').read_text())
assert len(baseline['三级'])==316 and baseline['三级'].items()<=subtitles.items()
assert len(baseline['图'])==159 and set(baseline['图'])<=figNames
assert len(subtitles)>=316 and len(source)==624 and len(reviews)==130
assert len(q)==509 and all(r[2] in subtitles for r in q),'原创题须直达三级知识点'
answer_refs=dict(re.findall(r'<details id="a([^"]+)"><summary>解答与错因</summary>[^<]*(?:(?!</details>).)*?<span class="backlinks"><a href="#s(\d+\.\d+\.\d+)"',html,re.S))
assert answer_refs=={r[0]:r[2] for r in q},'电子版回看与台账不同'
cards=re.findall(r'<div hidden class="oqCard" id="([or][0-9]+-[0-9]+)" data-no="([0-9]+[.-][0-9]+)">',html)
assert len(cards)==len(source)+len(reviews)==len(dict(cards))
assert {('#'+k,v) for k,v in cards}=={(r[9],r[0]) for r in source+reviews}
for rows,kind,sep,sizes in [(source,'o','-',[42,97,74,38,32,74,61,34,69,85,18,0]),(reviews,'r','.',[11,15,11,9,11,10,14,14,13,12,5,5])]:
 numbers=[str(i)+sep+str(j) for i,n in enumerate(sizes,1) for j in range(1,n+1)]
 assert [r[0] for r in rows]==numbers
 for r in rows:
  assert len(r)==10 and all(v.strip() for v in r[:8]) and r[9]=='#'+kind+r[0].replace('.','-'),r
  assert int(r[1])+15==int(r[2]) and subtitles.get(r[3])==r[4],r
with (S/'追溯/原题页与核对状态.csv').open(encoding='utf-8-sig') as f:
 assert [r[:3] for r in source]==[r[:3] for r in list(csv.reader(f))[1:]]
supplement=sum(bool(r[8]) for r in source+reviews)
assert supplement==404
bridge=[r for r in source if r[0].startswith('4-')]
assert len(bridge)==38
print('电子查题',len(source),'道习题，',len(reviews),'道复习题，',supplement,'条条件提示，均有三级知识点与首步。')
exercise={x for x in ids if '-' in x}
diag={x for x in ids if x.startswith('D')};mock=ids-diag-exercise
assert len(mock)==12 and len(diag)==9
by={}
for i in range(13):
 txt=(S/('%02d.txt'%i)).read_text()
 lines=txt.splitlines()
 for ln in lines:
  if ln.startswith('?'):assert len(ln.split('|'))==6 and all(ln.split('|'))
 codes=[t for t in q if t[0].startswith(str(i)+'.')]
 secs0=[s[0] for s in secs if s[0].startswith(str(i)+'.')]
 assert set(t[1] for t in codes)==set('12345')
 for n in secs0:
  lv=[int(t[1]) for t in codes if t[0].startswith(n+'-')]
  assert 1 in lv and max(lv)>=3,(n,lv)
 def count(k):return sum(x.startswith(k) for x in lines)
 by[i]={'节':len(secs0),'三级知识点':count('+'),'跟算例块':count('!'),'习题':len(codes),'矢量图':count('@'),'装置图解':count('$'),'表格':count('%'),'独立数学式组':count('&')}
assert len(exercise)==sum(r['习题'] for r in by.values())
stats={'按章':by,'诊断':len(diag),'章节训练':len(exercise),'模拟':len(mock),'全部题目':len(ids),'短片':len(videos),'视频文件':len(videos)+len(vvert),'选读':html.count('<details class="extend"'),'装置':len(labs),'矢量图':len(figs),'数学排版数':html.count('</math>'),'原书习题入口':len(source),'原书第4章首步':len(bridge),'原书习题首步':len(source),'原书复习题入口':len(reviews),'附条件提示':supplement}
M,Q,H,R=('主教材','练习册','解析册','考试复习手册')
docs={k:fitz.open(B/(k+'.pdf')) for k in [M,Q,H,R]}
def curriculum():
 parts=json.loads((A/'精简/主线实测.json').read_text())
 for j,l,h in [(9,7000,8500),(10,7500,9000)]:
  sec=[v for v in parts if v['i'].split('.')[0]==str(j)]
  main=sum(v['main'] for v in sec)
  n=sum(v['steps'] for v in sec)
  assert l<=main<=h and 22<=n<=26 and len(sec)==6,(j,main,n)
  print(j,'主线',main,'算例',n)
 for q in ['10.2','10.6']:assert next(x['main'] for x in parts if x['i']==q)>=760
 assert len(set([i for i,l in enumerate((S/'选型卡.txt').read_text().splitlines()) if l.startswith('#')]))==13
 tt=docs[M].get_toc()
 pages=[p for _,t,p in tt if t=='本章脉络与模型选型卡']
 assert len(pages)==len(set(pages))==13
 for j,num in enumerate(pages):
  text=''.join(docs[M][num-1].get_text().split())
  assert '合书复述' in text and '本章脉络与模型选型卡' in text and '易错点' in text,(num,text[:48])
  nextTitle='第'+str(j+1)+'章' if j<12 else '附录'
  assert nextTitle in ''.join(docs[M][num].get_text().split())[:55],(num,nextTitle)
 apps=[n for lev,t,n in tt if t.startswith('附录 B')]
 assert len(apps)==6 and apps==list(range(apps[0],apps[0]+6)),apps
 for j,num in enumerate(apps,1):
  text=''.join(docs[M][num-1].get_text().split())
  assert '表B-'+str(j) in text
 stats['模型选型卡页']=pages
 stats['常用简表页']=apps
 print('章末选型与合书复述',pages,'简表 B-1 到 B-6',apps)
curriculum()
manifest=data('跨册跳转')
expected=Counter((b,int(n),t,int(k),round(float(h))) for b,n,tag,t,k,h in manifest)
seen=Counter();stats['印刷']={};pages=defaultdict(dict)
textbooks={};lines=[]
for name,d in docs.items():
 toc=d.get_toc();assert toc and all(0<x[2]<=len(d) for x in toc)
 menus={p for l,t,p in toc if t=='按章检索' or t.startswith('目录 ·')}
 assert menus
 bad=[];remote=local=0;fonts=set();text='';refs=d.resolve_names()
 for p in d:
  n=p.number+1;txt=p.get_text();text+=txt
  assert all(item[2] for item in p.get_fonts()),(name,n,'缺少字体资源')

  assert txt.strip() and '？。' not in txt and len(txt)>(36 if n==1 else 65),(name,n,txt)
  assert 590<p.rect.width<600 and 840<p.rect.height<848
  if n==1:
   assert not p.get_links() and not p.get_text(clip=(0,795,595,842)).strip(),(name,n,'封面有导航或页脚')
  else:assert re.search(r'传热学/自学版·'+str(n)+r'(?!\d)',re.sub(r'[^\S\n]','',txt)),(name,n,txt[:60])
  # 以正文左边界和例题内缩后的起点扫查行首孤立标点。
  marks=[(round(v[0],1),round(v[1],1),v[4][:20]) for v in p.get_text('words') if v[0]<95 and re.match(r'^[，。；、！？：】）”》]',v[4])]
  assert not marks,(name,n,'行首标点',marks)
  lo,hi=p.rect.width,0
  for span in p.get_texttrace():
   if any(t[1]==0 or t[0]==65533 for t in span['chars']):bad.append((n,span['font']))
   fonts.add(span['font'])
   x,y,u,v=span['bbox'];lo=min(lo,x);hi=max(hi,u)
   assert x>=-1 and y>=-1 and u<=p.rect.width+1 and v<=p.rect.height+1,(name,n,span['bbox'])
  if name in (Q,H):
   for block in p.get_text('dict',flags=0)['blocks']:
    for line in block.get('lines',[]):
     m=re.match(r'^(\d+\.\d+-\d+|[DFG]\d+)\s*L[1-5]\b',''.join(s['text'] for s in line['spans']))
     if m:
      assert m[1] not in pages[name]
      pages[name][m[1]]=(n,max(0,line['spans'][0]['bbox'][1]-19))
  back=False
  for l in p.get_links():
   if l['kind']==fitz.LINK_GOTOR:
    remote+=1;dest=unquote(l['file']);target=dest[:-4]
    assert target in docs and 0<=l['page']<len(docs[target])
    raw=d.xref_object(l['xref']);xyz=re.search(r'/XYZ\s+\S+\s+([.\d-]+)',raw)
    assert '/UF' in raw and xyz and '/GoToR' in raw
    y=max(0,p.rect.height-float(xyz[1]))
    seen[(name,n,target,l['page']+1,round(round(y,2)))]+=1
   elif 'page' in l:
    assert 0<=l['page']<len(d);local+=1
    if l.get('nameddest'):assert refs[l['nameddest']]['page']==l['page']
    if l['from'].y0>p.rect.height-50 and l['page']+1 in menus:back=True
  assert n==1 or n in menus or back,(name,n,'缺少回目录')
  lines.append([name,n,len(txt.strip()),round(lo,2),round(hi,2),len(marks)])
 if name==Q:assert remote==len(ids) and '易错点' not in text and '自评（分）' not in text and '起步　' not in text and '第一步　' not in text
 if name==H:assert remote==2*len(ids) and text.count('自评（分）')==12 and text.count('易错点')==len(ids) and text.count('第一步　')==len(ids)
 if name==M:assert remote==len(exercise)
 if name==R:assert len([t for l,t,n in toc if t.startswith('面试口述　')])==13 and text.count('追问')==49
 print(name,len(d),'页',len(toc),'书签',local,'内部链接',remote,'跨册链接','缺字形',bad[:4]);assert not bad,(name,bad[:10])
 stats['印刷'][name]={'页数':len(d),'书签':len(toc),'内部链接':local,'跨册链接':remote,'缺失字形':len(bad)}
 textbooks[name]=text
assert seen==expected,(list((seen-expected).items())[:4],list((expected-seen).items())[:4])
assert pages[Q].keys()==pages[H].keys()==ids
ref={v[0]:v[2] for v in q};dest=docs[M].resolve_names()
for b,n,tag,t,k,y in manifest:
 if b not in (M,R):assert pages[b][tag][0]==int(n)
 else:assert tag in docs[b][int(n)-1].get_text()
 if t==M:
  ds=dest['s'+ref[tag]];real=(ds['page']+1,max(0,docs[M][0].rect.height-ds['to'][1]-18))
 else:real=pages[t][tag]
 assert int(k)==real[0] and abs(float(y)-real[1])<.02,(b,n,tag,t,k,y,real)
for pair,tags in [((M,Q),exercise),((Q,H),ids),((H,Q),ids),((H,M),ids)]:
 assert Counter(row[2] for row in manifest if (row[0],row[3])==pair)==Counter(tags)
paper(docs,pages,q,manifest,data)
from 教学验收 import check as verify_study
stats['教学']=verify_study(docs[M],docs[R],html,data,[r for r in manifest if r[0]==R],ids,pages)
stats['跨册实际定位']=len(manifest)
with (A/'纸本逐页检查.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['册','实物页','提取文本字符数','左端pt','右端pt','左缘行首孤立标点']);w.writerows(lines)
(A/'成书统计.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2))
print('共',len(ids),'道题，',len(exercise),'道章题，',len(manifest),'条跨册链接核对至页和纵坐标；',len(figs),'幅矢量图。')

# 对用户重点指出的同页装置、关键数字、波段及单位进行产品级回归。
from 实验图 import specs
import unicodedata
def no_gap(t):
 return re.sub(r'\s+','',unicodedata.normalize('NFKC',t))
clean=[no_gap(p.get_text()) for p in docs[M]]
# 正文装置和三级标题紧邻时共用标题。独立图解仍须能从编号跳到对应知识点。
from html import unescape
def textonly(tag):
 return no_gap(unescape(re.sub(r'<[^>]+>','',tag)))
def readlab(inp,key):
 block=inp.split(f'id="lab-{key}" data-lab="{key}">',1)[1].split('<div class="web"><div class="trylab">',1)[0]
 title=re.search(r'class="labtop">(.*?)</div>',block,re.S).group(1)
 task=re.search(r'class="labtask">(.*?)</div>',block,re.S).group(1)
 base=re.search(r'class="labbase">(.*?)</div>',block,re.S).group(1)
 return title,task,base
standalone=(B/'实验室/实验图解.html').read_text()
proof=(B/'印刷底稿/主教材.html').read_text()
pages_lab={}
for key,(sec,title,task,*_) in specs.items():
 n=dest['lab-'+key]['page'];t=clean[n]
 caption,assignment,base=readlab(proof,key)
 forweb=readlab(html,key)
 assert list(map(textonly,forweb))==list(map(textonly,(caption,assignment,base))),(key,'两版装置文字不同')
 assert textonly(assignment)==textonly(task),(key,'实验条件有误')
 if '<h3' in caption:assert ('id="s'+sec+'"') in caption and dest['s'+sec]['page']==n,(key,'共用三级标题不在同页')
 else:assert textonly(caption)==no_gap(title),(key,'独立图名有误')
 for token in [textonly(caption),textonly(assignment),textonly(base),'尺寸示意','教学设定' if key=='oven' else 'MATLAB 计算 · 非实测']:
  assert token and no_gap(token) in t,(key,n+1,'装置图标题、条件或来源不在同页',token,t[:240])
 shown,what,source_line=readlab(standalone,key)
 assert textonly(shown)==no_gap('模拟实验 '+sec.rsplit('.',1)[0]+title) and textonly(what)==textonly(task)
 assert no_gap('§'+sec+'　原理') in textonly(source_line) and f'href="../开始学习.html#s{sec}"' in source_line,(key,source_line)
 assert docs[M][n].get_images(),(key,n+1,'无渲染图')
 pages_lab[key]=n+1
lab=clean[pages_lab['condense']-1]
for token in ['35.11','38.65','1.096','41.23','7.2.4','热流密度']:
 assert token in lab,token
n=dest['s7.2.4']['page']
tab=next(t for t in clean[n:n+4] if '表7.2-B' in t)
assert all(t in tab for t in ['38.65','1.096','41.23','20.88','29.53','35.11'])
assert '38.66' not in ''.join(clean[dest['s7.2']['page']:dest['s7.3']['page']])
framefile=(S/'物理图版/分镜.txt').read_text()
# 逐字检查两版共用的字幕，与嵌入脚本首行和分镜表比对。
from 实验对照 import captions
shared=(B/'实验室/装置数据.js').read_text()
assert shared.startswith('const labCaptions='+json.dumps(captions,ensure_ascii=False,separators=(',',':'))+';const apparatus=')
for body in [framefile,shared,html+shared,standalone+shared]:
 assert all(k in body for k in ['38.65','41.23','1.096','§7.2.4','8–13 μm 波段','1.88 μW'])
assert not '38.66' in framefile
assert any('Re×Pr=10000×0.703=7030' in no_gap(line) for p in range(dest['s6.2']['page'],dest['s6.2.2']['page']+1) for line in docs[M][p].get_text().splitlines())
assert '4200J÷60s=70W' in ''.join(clean[dest['s1.1']['page']:dest['s1.1']['page']+2])
assert any('本例热板入水后,表面降至70°C' in t and '92.3s' in t and '314.8s' in t for t in clean[dest['s3.1']['page']:dest['s3.1']['page']+2])
assert all(len(re.findall(r'^#'+str(c)+r'\.\d+\|',(S/f'{c:02d}.txt').read_text(),re.M))==count for c,count in [(5,6),(6,6),(7,8),(8,6),(9,6),(10,6),(11,3),(12,4)])
assert not any(len(x['small'])+len(x['overflow'])+len(x['escaped']) or x['scrollWidth']!=x['width'] for x in json.loads((A/'全书屏幕字号.json').read_text()))
assert len(pages_lab)==19
stats['装置同页']=pages_lab
def result(n):return json.loads((A/n).read_text())
resources=result('共用资源复核.json')
assert len(resources)==3
for r in resources:
 assert (r['webp'],r['posters'],r['decoded'],r['clips'],r['states'])==(26,22,48,22,90)
 assert r['bytes']==(B/r['file']).stat().st_size and not r['remote']
assert resources[0]['bytes']<2600000 and resources[1]['bytes']<800000
assert len({tuple(r['assets']) for r in resources})==1
assert all((S/'物理图版/渲染'/f).read_bytes()==(B/'实验室/图'/f).read_bytes() for f in resources[0]['assets'] if f.endswith('.webp'))
assert re.search(r'article\{content-visibility:auto;contain-intrinsic-size:auto 1200px',html)
progress=result('进度与目录实测.json')
assert (progress['graded'],progress['choices'],progress['filters'],progress['sectionLinks'],progress['groups'])==(509,1527,408,148,16)
assert progress['damaged']>=9 and all(progress[k] for k in ('download','reload','cancel','undo','limited'))
assert all(v['pinned']==(v['width']>=1200) and not v['errors'] for v in progress['views'])
assert [r['width'] for r in progress['views']]==[320,390,820,1199,1200,1280]
tools=result('计算器实测.json')
assert len(tools)==12 and {(r['width'],r['key']) for r in tools}=={(w,k) for w in [320,390,1200] for k in ('time','band','screen','hx')}
assert all(r['tests'] and r['layouts'] and r['bad'] and r['invalidText']>=5 for r in tools)
rows=data('随堂计算复算');values=[r for r in rows if r[3]!='输入保护']
assert len(values)>=4033 and all(float(r[-2])<=float(r[-1]) for r in values)
assert len(rows)-len(values)>=23
stats['离线自学']={'正式入口字节':resources[0]['bytes'],'实验室字节':resources[1]['bytes'],'共用图':resources[0]['decoded'],'自评题':progress['graded'],'筛选组合':progress['filters'],'随堂数值':len(values),'读数实测':sum(r['tests'] for r in tools),'防错实测':sum(r['bad']+r['invalidText'] for r in tools)}
print('资源、导航与计算',stats['离线自学'])
from 增补验收 import verify as verify_extra
stats['增补']=verify_extra(docs[M],html,standalone)
(A/'成书统计.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2))
print('同页图解',len(pages_lab),'组。§1.1、3.1、6.2、7.2、8.2 单位与关键值复查通过。')

for key,snips in {
 'shield':['433.5K','3084.68W/m2','154.23W/m2','净功率38.56W','5%'],
 'exchanger':['冷出86.62','热出66.69','冷侧虚线←','累计面积比例','66.62kW','13.38K','46.69K'],
 'diffusion':['补液','供热','0.20627','−15.958','+15.958','总通量0','20.105mmol'],
 'layout':['每块8×8格','A峰值44.28','B峰值36.01','平均28.24','平均31.23','黑圈标峰值']
}.items():
 t=clean[pages_lab[key]-1]
 assert all(no_gap(x) in t for x in snips),(key,t[:480])
assert all(token in ''.join(clean[dest['s12.2']['page']:dest['s12.3']['page']+1]) for token in ('110/011','35.40','35.96','36.28'))
# 逐字检查两版共用的字幕，与嵌入脚本首行和分镜表比对。
from 实验对照 import captions
shared=(B/'实验室/装置数据.js').read_text()
assert shared.startswith('const labCaptions='+json.dumps(captions,ensure_ascii=False,separators=(',',':'))+';const apparatus=')
for body in [framefile,shared,html+shared,standalone+shared]:
 for token in ['13.38 K','46.69 K','A 超温','B 合格','15 种排法','方点 B','44.28 °C']:
  assert token in body,(token,'缺少影片结果或工况')
assert '不能直接相减' not in framefile and '沿竖线相减才是当地温差' in framefile
plot=(S/'物理图版/设备与设计影片.js').read_text()
assert all(s in plot for s in ("[a,'A',red],[b,'B',teal]","'A 超温',f(a.peak[3])+' °C',red","'B 合格',f(b.peak[3])+' °C',teal","'局部放大'","e===a?red:teal"))
for book in [html,(B/'实验室/实验图解.html').read_text()]:
 assert "n==='A'?red:teal" in book
view=json.loads((A/'专题图/图幅检查.json').read_text())
assert not any(e['bad'] for e in view)
assert len(view)==sum(by[c]['矢量图'] for c in range(9,13))*3
assert {e['width'] for e in view}=={320,390,940}
print('第 9–12 章 4 幅装置纸本读数与方向、影片解说及配色标记、专题图版',len(view),'种宽度组合核对通过。')

