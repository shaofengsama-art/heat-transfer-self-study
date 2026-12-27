"""所有册使用同一组实物页码。链接框以当前版题号行、三级标题位置动态计算。"""
from pathlib import Path
import fitz,re,os,csv
from urllib.parse import unquote
B=Path(__file__).resolve().parent.parent;A=B/'核验'
M,Q,S,R=('主教材','练习册','解析册','考试复习手册')
docs={k:fitz.open(B/(k+'.pdf')) for k in [M,Q,S,R]}
from 导航字 import normal,strong,width
green=(.08,.35,.34)
height=docs[M][0].rect.height
def codes(d):
 out={}
 for p in d:
  for b in p.get_text('dict',flags=0)['blocks']:
   for l in b.get('lines',[]):
    m=re.match(r'^(\d+\.\d+-\d+|[DFG]\d+)\s*L[1-5]\b',''.join(x['text'] for x in l['spans']))
    if not m:continue
    tag=m[1]
    assert tag not in out,tag
    out[tag]=(p.number,fitz.Rect(l['spans'][0]['bbox']))
 return out
fq,fa=codes(docs[Q]),codes(docs[S])
refs={r['题号']:r['回看'] for r in csv.DictReader((A/'训练映射.csv').open(encoding='utf-8-sig'))}
assert fq.keys()==fa.keys()==refs.keys(),(refs.keys()-fq.keys(),refs.keys()-fa.keys())
print('题答链接',len(fq))
dest=docs[M].resolve_names()
from 推导页码 import insert_related
print("进阶双向页码",insert_related(docs[M]))
def goto(p,box,target,tn,y):
 p.insert_link({'kind':fitz.LINK_GOTOR,'file':target+'.pdf','from':box,'page':tn,'to':fitz.Point(0,min(height,max(0,y)))})
def label(p,x,y,a,txt):
 p.insert_text((x,y),a,**normal,fontsize=12.25,color=green)
 p.insert_text((x+13.15,y),str(txt),**normal,fontsize=12.25,color=green)
def within(p,box,tn,y=0):
 p.insert_link(dict(kind=fitz.LINK_GOTO,**{'from':fitz.Rect(box)},page=tn,to=fitz.Point(0,max(0,y))))
manifest=[];training=[]
plans=list(csv.DictReader((A/'复习清单映射.csv').open(encoding='utf-8-sig')))
study=[]

revnames=docs[R].resolve_names()
for book,d in docs.items():
 toc=d.get_toc(False);back={};printed={};lists=set();footerlinks=set()
 assert not any(x.get('kind')==fitz.LINK_GOTOR for p in d for x in p.get_links()),'须先重新排印四册'
 for level,title,n,loc in toc:
  if not (title.startswith('目录 ·') or title=='按章检索'):continue
  p=d[n-1];lists.add(n-1)
  for link in p.get_links():
   if 'page' not in link:continue
   name=link.get('nameddest','');box=link['from'];to=link['page']
   if not re.fullmatch(r'(s\d+\.\d+|ch?\d+|diagnosis|mock[FG]|formula[1-4]|plan[0-3]|outline|method|lab-[a-z]+)',name):continue
   if name in printed:continue
   printed[name]=to
   if not name.startswith('lab-'):back[to]=n-1
   right=320 if name.startswith('lab-') else 533
   x=right-width(str(to+1),fontsize=12.25)
   y=(box.y0+box.y1)/2+4.25
   assert not p.get_text(clip=(x-1,y-12,right+2,y+1)).strip(),(book,name,x,y,'目录页码位置')
   p.insert_text((x,y),str(to+1),**strong,fontsize=12.25,color=green)
   within(p,(x-3,y-13,right+3,y+3),to,height-link['to'].y-15)
 expected=13+74+sum(n.startswith('lab-') for n in dest) if book==M else 23 if book==R else 16
 print(book,len(d),'目录页码',len(printed));assert len(printed)==expected,printed
 if book==M:
  import 主题索引
  主题索引.insert(d,dest,within,strong,width,green,normal)
  first=next(n for _,title,n,_ in toc if title=='易错点与回看索引')
  last=next(n for _,title,n,_ in toc if title.startswith('第0章 '))
  fixes={line.split('|')[0]:line.split('|')[1] for line in (B/'编辑源/查错.txt').read_text().splitlines()}
  picked=set()
  for number in range(first,last):
   p=d[number-1]
   for item in p.get_links():
    name=item.get('nameddest','')
    if not name.startswith('s') or name[1:] not in fixes or name in picked:continue
    picked.add(name)
    target=dest[name];num=target['page']+1
    assert item['page']==num-1
    top=item['from'].y0
    # 与症状同行，右列保留 38 pt 空位。
    box=fitz.Rect(502,top,541,top+20)
    assert not p.get_text('text',clip=box).strip(),(number,name,'查错页码重叠')
    p.insert_text((502,top+13.2),'p. '+str(num),**normal,fontsize=12.25,color=green)
    within(p,box,num-1,height-target['to'][1]-15)
  print('查错指向三级知识点及实际页码',len(picked))
  assert picked=={'s'+v for v in fixes}
 current=min(lists)
 for p in d:
  if p.number in back:current=back[p.number]
  if p.number==0 or p.number in lists:continue
  y=p.rect.height-26
  p.insert_text((470,y),'目录',**normal,fontsize=12.25,color=green)
  p.insert_text((497,y),'/ '+str(current+1),**normal,fontsize=12.25,color=green)
  within(p,(469,y-11,530,y+4),current)
  if book==R:
   for r in plans:
    if revnames[r['清单']]['page']!=p.number:continue
    txt=r['区间'];word=r['首题']
    segments=[fitz.Rect(v[:4]) for v in p.get_text('words') if v[4]==txt]
    assert len(segments)==1,(p.number+1,txt,segments,p.get_text()[:132])
    b=segments[0];x=b.x1+4;y=b.y0+11.7;tn,row=fq[word]
    area=fitz.Rect(x-1,y-12,x+37,y+2)
    assert x+37<558 and not p.get_text(clip=area).strip(),(p.number+1,txt,area,'清单位置')
    p.insert_text((x,y),'p.'+str(tn+1),fontsize=12.25,**normal,color=green)
    goto(p,fitz.Rect(b.x0,b.y0-1,x+37,b.y1+1),Q,tn,height-row.y0+19)
    manifest.append((R,p.number+1,word,Q,tn+1,round(max(0,row.y0-19),2)))
    study.append([txt,word,p.number+1,tn+1,round(x,3),round(y,3)])
  if book!=M:continue
  if '独立训练' not in p.get_text():continue
  inside=False;start=None
  origins=[span['origin'] for b in p.get_text('dict',flags=0)['blocks'] for ln in b.get('lines',[]) for span in ln['spans'] if span['text'].strip()=='独立训练']
  origins=iter(origins)
  for x1,y1,x2,y2,word,*_ in p.get_text('words',delimiters='　'):
   if word=='独立训练':inside=True;start=next(origins)
   if word=='｜':inside=False
   if inside and word in fq:
    tn,r=fq[word]
    if start is not None:
     assert word.endswith('-1'),(word,'须为本节第1题')
     x,y=start[0]+61.25,start[1]
     box=fitz.Rect(x,y-11,x+76,y+2)
     assert not p.get_text(clip=box).strip() and (x1>=box.x1+2 or y1>y+3), (p.number,word,box,'练习册起页无空间')
     p.insert_text((x,y),'练习册 p.'+str(tn+1),**normal,fontsize=12.25,color=green)
     training.append([word.split('-')[0],p.number+1,word,tn+1,round(x,2),round(y,2)])
     start=None
    goto(p,fitz.Rect(x1-1,y1-1,x2+3,y2+1),Q,tn,height-r.y0+19)
    manifest.append((book,p.number+1,word,Q,tn+1,round(max(0,r.y0-19),2)))
    footerlinks.add(word)
 if book==M:
  expected={x for x in refs if '-' in x}
  assert footerlinks==expected,(expected-footerlinks)
 if book in [Q,S]:
  source,target,other=(fq,fa,S) if book==Q else (fa,fq,Q)
  for tag,(n,box) in source.items():
   tn,tbox=target[tag];p=d[n];x=box.x0-42;y=box.y1-3
   label(p,x,y,'解' if book==Q else '题',tn+1)
   goto(p,fitz.Rect(x-3,y-12,box.x1,y+4),other,tn,height-tbox.y0+19)
   manifest.append((book,n+1,tag,other,tn+1,round(max(0,tbox.y0-19),2)))
   if book==S:
    ds=dest['s'+refs[tag]];tn=ds['page'];at=ds['to'][1]
    label(p,544,y,'书',tn+1)
    goto(p,fitz.Rect(540,y-12,579,y+4),M,tn,at+18)
    manifest.append((book,n+1,tag,M,tn+1,round(max(0,height-at-18),2)))
 if book!=M:
  for lvl,t,n,loc in toc:
   loc['to']=fitz.Point(0,max(0,loc['to'].y-26))
  d.set_toc(toc,collapse=2)
  d.set_metadata(dict(title='传热学 · '+book,subject='传热学自学版',creator='AI for Education'))
 for p in d:
  for item in p.get_links():
   if item['kind']==fitz.LINK_GOTOR:
    d.xref_set_key(item['xref'],'A/F/UF',fitz.get_pdf_str(unquote(item['file'])))
 d.subset_fonts(fallback=True)  # 本地 1.24 的原生裁剪可能丢失全角字宽，使用其 fontTools 实现。
 target=B/(book+'.temp');d.save(target,garbage=1,deflate=True);d.close();os.replace(target,B/(book+'.pdf'))
with (A/'跨册跳转.csv').open('w',newline='',encoding='utf-8-sig') as fp:
 w=csv.writer(fp);w.writerow(['从','页','题号','到','目标页','距页顶pt']);w.writerows(manifest)
print('跨册实际链接',len(manifest))

assert len(training)==len(set(row[0] for row in training))==74
with (A/'节末练习起页.csv').open('w',newline='',encoding='utf-8-sig') as fp:
 w=csv.writer(fp);w.writerow(['节号','主教材实物页','首题','练习册实物页','x','y']);w.writerows(training)
print('节末练习起页',len(training))

assert len(study)==len(plans)
with (A/'复习清单起页.csv').open('w',newline='',encoding='utf-8-sig') as fp:
 w=csv.writer(fp);w.writerow(['区间','首题','手册页','练习册起页','x','y']);w.writerows(study)
print('清单实物页',len(study))
