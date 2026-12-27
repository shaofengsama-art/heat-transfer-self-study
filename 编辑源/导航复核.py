"""直接读取四册成品，核对题号、导航字形、起页与文字位置。另用 Poppler 核图。"""
from pathlib import Path
from collections import Counter
import re,subprocess,fitz,csv,json,hashlib
S=Path(__file__).resolve().parent;B=S.parent;A=B/'核验'
def source_check(q,html):
 codes=[];all_tables=[];subscripts='\u1d66\u1d67\u1d50'
 def check(text):assert not any(c in text for c in subscripts),'发现误用的希腊下标或修饰字母'
 for f in [*sorted(S.glob('[0-9][0-9].txt')),S/'附录.html',S/'图.js',S/'专题图.js',S/'模拟.html']:
  txt=f.read_text();check(txt)
  if not f.stem.isdigit():continue
  for ln in txt.splitlines():
   if ln.startswith('#'):i=ln[1:].split('|')[0];t=k=0;last=(0,())
   if ln.startswith('%'):
    label='表 '+i+'-'+chr(65+t);t+=1
    assert re.match(r'^%表 \d+\.\d+-[A-Z]\s+',ln) and ln.startswith('%'+label),(i,ln)
    all_tables.append(label)
   if ln.startswith('?'):
    lv,task,_,_,_,where=ln[1:].split('|')
    order=(int(lv),tuple(map(int,where.split('.'))))
    assert order>=last,(i,ln)
    last=order;k+=1
    codes.append([i+'-'+str(k),lv,where])
    check(task)
 assert codes==[row[:3] for row in q if '-' in row[0]]
 for name in ['开始学习','练习册','解析册','主教材','考试复习手册']:
  src=html if name=='开始学习' else (B/f'印刷底稿/{name}.html').read_text()
  check(src)
  if name=='考试复习手册':continue
  if name=='主教材':
   a=re.findall(r'<span class="trainid">([\d.-]+) · L(\d)</span>',src)
  else:a=re.findall(r'<strong>(\d+\.\d+-\d+)　L(\d)</strong>',src)
  assert a==[(k,lv) for k,lv,where in codes],name
  if name in ('主教材','开始学习'):
   assert re.findall(r'<caption>(表 \d+\.\d+-[A-Z])\s',src)==all_tables
 print('74 节题号及难度、同级回看顺序，章题',len(codes),'章内表格',len(all_tables))
def paper(docs,pages,q,manifest,data):
 out=A/'导航复核';out.mkdir(exist_ok=True)
 main='主教材';ex='练习册';ans='解析册'
 labels={main:36,ex:3,ans:3,'考试复习手册':5}
 keys=[c[0] for c in q if '-' in c[0]]
 plans=data('节末练习起页')
 assert [r[2] for r in plans]==[k for k in keys if k.endswith('-1')] and len(plans)==74
 assert [row[2] for row in manifest if row[0]==main]==keys
 for n in (ex,ans):assert list(pages[n])==[r[0] for r in q],n
 for sec,n,first,target,x,y in plans:
  assert first==sec+'-1' and pages[ex][first][0]==int(target)
  p=docs[main][int(n)-1];x=float(x);y=float(y)
  clip=p.get_text(clip=fitz.Rect(x-64,y-15,x+83,y+5))
  assert '独立训练练习册p.'+target==re.sub(r'\s+','',clip),(sec,clip)
 results={}
 for name,d in docs.items():
  file=B/(name+'.pdf')
  report=subprocess.check_output(['pdffonts',str(file)],text=True)
  (out/(name+'-字体.txt')).write_text(report)
  lines=report.strip().splitlines()[2:]
  assert lines and all(ln.split()[-5]=='yes' and 'china-s' not in ln.lower() for ln in lines),(name,[ln for ln in lines if ln.split()[-5]!='yes'][:5])
  checked={};nav=set();seen=[];active=[]
  menus={p for l,t,p in d.get_toc() if t=='按章检索' or t.startswith('目录 ·')}
  for p in d:
   n=p.number+1
   for x,ext,ty,family,key,*_ in p.get_fonts():
    if key=='BookReaderNav':nav.add(x)
    if x in checked:continue
    assert 'china-s' not in (family+key).lower()
    if ty=='Type0':
     font=d.extract_font(x)
     assert font[3] and len(font[3])>64,(name,n,family,'未嵌入')
    checked[x]=ty
   txt=p.get_text()
   back=re.sub(r'\s+','',p.get_text(clip=(461,795,552,839)))
   if n in menus or n==1:assert not back,(name,n,back)
   else:
    assert re.fullmatch(r'目录/\d+',back) and int(back[3:]) in menus,(name,n,back)
    assert any(l.get('page')==int(back[3:])-1 and l['from'].y0>795 for l in p.get_links())
   if name==main:
    seen.extend(re.findall(r'(?<!\d)(\d+\.\d+-\d+)\s*·\s*L[1-5]',txt))
   if name in (ex,ans):
    for v in p.get_text('words'):
     if v[0]<22 and re.match('^[解题]',v[4]):active.append(v[4][0])
     if v[0]>540 and v[4].startswith('书'):active.append('书')
  assert nav and all(checked[x]=='Type0' for x in nav)
  if name==main:
   assert seen==keys,('纸本节末题号',len(seen))
   assert list(dict.fromkeys(re.findall(r'附录\s*([A-F])(?:　|[ \n/])',''.join(p.get_text() for p in d))))==list('ABCDEF')
  if name in (ex,ans):
   assert Counter(active)==Counter({'解':509} if name==ex else {'题':509,'书':509}),(name,Counter(active))
  for n in (1,labels[name]):
   base=out/(name+str(n))
   cmd=['pdftoppm','-singlefile','-f',str(n),'-l',str(n),'-r','112','-png',str(file),str(base)]
   p=subprocess.run(cmd,capture_output=True,text=True,check=True)
   assert not re.search('error|missing font|substitut',p.stderr,re.I),(cmd,p.stderr[:400])
   assert base.with_suffix('.png').stat().st_size>14000
  results[name]={'PDF字库':len(lines),'未嵌入':0,'Type0':list(checked.values()).count('Type0'),'Type3':list(checked.values()).count('Type3'),'导航字库':len(nav),'回目录':len(d)-len(menus)-1,'边栏':dict(Counter(active)),'Poppler渲染页':[1,labels[name]]}
  print(name,results[name])
 (out/'字库与导航.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
