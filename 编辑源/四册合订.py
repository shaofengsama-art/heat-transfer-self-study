"""保留四册原页，改用实际页引用，避免阅读器需要解析中文文件路径。"""
from pathlib import Path
from collections import Counter
from urllib.parse import unquote
import fitz, json, re, os, csv, hashlib, tempfile, subprocess, sys
S=Path(__file__).resolve().parent
B=S.parent; A=B/'核验'; dest=B/'四册合订本.pdf'
names=('主教材','练习册','解析册','考试复习手册')
docs={n:fitz.open(B/(n+'.pdf')) for n in names}
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def near(a,b):return len(a)==len(b) and all(abs(t-u)<.02 for t,u in zip(a,b))
def target(d,l):
 # 导出器为命名目标使用自下而上的 PDF 坐标。跨文档目标必须读原始 XYZ，
 # 某些库仅从远程动作返回页号，点位恒为零。
 if l.get('nameddest'):
  t=anchors[l['nameddest']]
  assert t['page']==l['page']
  return t['to']
 typ,arr=d.xref_get_key(l['xref'],'A/D')
 assert typ=='array' and '/XYZ' in arr,arr
 key,pos=arr.strip('[]').split('/XYZ')
 if l['kind']==fitz.LINK_GOTOR:assert int(key)==l['page']
 else:assert key.strip()==str(d.page_xref(l['page']))+' 0 R'
 x,y,zoom=map(float,pos.split())
 assert zoom==0
 return x,y
def links_for(n,p):
 d=docs[n]
 for l in p.get_links():
  r=l['from']
  if l['kind']==fitz.LINK_URI:
   yield dict(kind=fitz.LINK_URI,uri=l['uri'],**{'from':r}); continue
  cross=l['kind']==fitz.LINK_GOTOR
  t=Path(unquote(l['file'])).stem if cross else n
  j=l['page']; assert 0<=j<len(docs[t]) and not docs[t][j].rotation
  x,y=target(d,l)
  h=docs[t][j].rect.height
  assert -0.1<=y<=h+0.1 and -0.1<=x<docs[t][j].rect.width
  top=max(0,h-y)
  checks.append([offset[n]+p.number+1,offset[t]+j+1,x,y,*list(r),int(cross)])
  if cross:seen[(n,p.number+1,t,j+1,top)]+=1
  yield dict(kind=fitz.LINK_GOTO,page=offset[t]+j,to=fitz.Point(x,top),zoom=0,**{'from':r})
book=fitz.open();offset={};toc=[];labels=[];checks=[];seen=Counter();expected={}
for n,d in docs.items():
 offset[n]=len(book)
 book.insert_pdf(d,links=False,annots=False)
 labels.append(f'{offset[n]} << /S /D /P {fitz.get_pdf_str(n+" ")} /St 1 >>')
 for k,(level,title,p,loc) in enumerate(d.get_toc(False)):
  assert p==loc['page']+1 and loc['kind']==fitz.LINK_GOTO
  if k==0:title=n
  elif k==1 and p==1:title='封面'
  to=fitz.Point(0,0) if p==1 else loc['to']
  toc.append([level,title,p+offset[n],dict(kind=fitz.LINK_GOTO,page=p+offset[n]-1,to=to,zoom=0)])
for n,d in docs.items():
 anchors=d.resolve_names()
 for p in d:
  ix=offset[n]+p.number; q=book[ix]
  want=expected[ix]=list(links_for(n,p))
  for link in want:q.insert_link(link)
print('分册起页',{k:v+1 for k,v in offset.items()},'本地定位',len(checks),'跨册转入',sum(seen.values()),flush=True)
with (A/'跨册跳转.csv').open(encoding='utf-8-sig') as fp:
 rows=list(csv.reader(fp))[1:]
 required=Counter((n,int(pg),v,int(to),float(y)) for n,pg,tag,v,to,y in rows)
assert sum(seen.values())==len(rows)==2098
for a,b in zip(sorted(seen.elements()),sorted(required.elements())):
 assert a[:4]==b[:4] and abs(a[4]-b[4])<.011,(a,b)
book.xref_set_key(book.pdf_catalog(),'PageLabels','<< /Nums ['+' '.join(labels)+'] >>')
book.xref_set_key(book.pdf_catalog(),'PageMode','/UseOutlines')
book.set_toc(toc,collapse=1)
book.set_metadata(dict(title='传热学自学版 · 四册合订本',creator='AI for Education',subject='主教材、练习册、解析册、考试复习手册'))
temp=dest.with_suffix('.partial');book.save(temp,garbage=1,deflate=True);book.close()
with fitz.open(temp,filetype='pdf') as test:
 assert len(test)==sum(map(len,docs.values())) and test.get_toc()==[t[:3] for t in toc]
 assert len(test.get_page_labels())==4
 for n,d in docs.items():
  for p in d:
   i=offset[n]+p.number;q=test[i];ls=q.get_links()
   assert len(ls)==len(expected[i]),(n,p.number,'数量')
   for a,b in zip(ls,expected[i]):
    assert a['kind']==b['kind'] and near(a['from'],b['from']),(n,i,a,b)
    if a['kind']==fitz.LINK_URI:assert a['uri']==b['uri']
    else:assert a['page']==b['page'] and near(a['to'],b['to']),(n,i,a,b)
   assert p.get_text()==q.get_text() and p.get_pixmap().samples==q.get_pixmap().samples,(n,p.number,'内容')
  print(n,len(d),'页的文字、72 dpi 画面及链接位置均一致',flush=True)
summary={'页数':len(expected),'起页':{n:o+1 for n,o in offset.items()},'书签':len(toc),'跨册转入':len(rows),'内部跳转':len(checks),'文献网址':sum(map(len,expected.values()))-len(checks),'SHA256':sha(temp)}
if sys.platform=='darwin':
 with tempfile.TemporaryDirectory(prefix='heat-pdfkit-') as t:
  exe=Path(t)/'validate'
  subprocess.run(['xcrun','clang','-fobjc-arc','-framework','AppKit','-framework','PDFKit',str(S/'合订实测.m'),'-o',str(exe)],check=True)
  data='\n'.join(' '.join(map(str,r)) for r in checks)+'\n'
  run=subprocess.run([str(exe),str(temp)],text=True,input=data,capture_output=True)
  if run.returncode:print(run.stderr);run.check_returncode()
  native=json.loads(run.stdout)
  assert native['页数']==len(expected) and native['内部跳转']==len(checks) and native['跨册转入']==len(rows) and native['书签']==len(toc) and native['文献网址']==summary['文献网址']
  summary['PDFKit']=native
os.replace(temp,dest)
(A/'合订核验.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
print(summary)
