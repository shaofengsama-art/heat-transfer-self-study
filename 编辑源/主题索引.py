"""中英文索引共用词表。音序由编辑确认并随源保存，不需要在线拼音服务。"""
from pathlib import Path
from html import escape
import re,csv,unicodedata
S=Path(__file__).resolve().parent
A=S.parent/'核验'
def load():
 a=[tuple(line.split('|')) for line in (S/'主题词.txt').read_text().splitlines() if line]
 assert len(a)==len({r[1] for r in a})==len({r[2] for r in a})==288
 assert all(re.fullmatch('[a-z]+',r[3]) and re.match('[A-Z]',r[2]) for r in a)
 assert len({k.rsplit('.',1)[0] for k,*_ in a})==74
 return a
def aliases(keys,sub):
 for k,zh,en,py,hint in load():
  assert k in sub,k
  lst=keys.setdefault('s'+k,[])
  for word in [zh,en]:
   if word in lst:lst.remove(word)
   lst.append('!'+word) # 词表的主讲位置先于只提及该词的别名
def groups():
 data=load()
 for lang,limit in [('zh',48),('en',24)]:
  zh=lang=='zh'
  src=sorted(data,key=lambda r:r[3] if zh else re.sub('[^a-z]','',r[2].lower()))
  for j in range(0,len(src),limit):
   a=src[j:j+limit];idx=j//limit+1
   ini=lambda row:row[3 if zh else 2][0].upper()
   letters=ini(a[0])+('–'+ini(a[-1]) if ini(a[0])!=ini(a[-1]) else '')
   title=('中文拼音' if zh else '英文')+'　'+letters+'　'+str(idx)+' / '+str(len(src)//limit)
   yield lang,idx,title,a
def output():
 html=[]
 for lang,idx,title,items in groups():
  zh=lang=='zh'
  heading='h2' if zh and idx==1 else 'div'
  key='idx'+lang+('' if idx==1 else str(idx))
  ref='<a class="topicTop" href="#idxen">英文索引</a>' if zh else '<a class="topicTop" href="#idxzh">中文索引</a>'
  html.append(f'<section id="{key}" class="terms {lang}"><div class="topicBar"><{heading} class="topicMain">主题索引</{heading}><h3>{title}</h3>{ref}</div>')
  html.append('<div class="topicBody">')
  for i in range(0,len(items),24):
   html.append('<div class="topicCol">')
   if zh:html.append('<div class="termHead"><span>术语</span><span>知识点</span><span>页码</span></div>')
   else:html.append('<div class="termHead"><span>Term</span><span>中文术语</span><span>知识点</span><span>页码</span></div>')
   last=''
   for k,ch,en,order,_ in items[i:i+24]:
    code=(order if zh else en)[0].upper()
    new=last!=code;last=code
    inner=f'<b>{code if new else ""}</b>'
    if not zh:inner+=f'<span lang="en">{escape(en)}</span>'
    inner+=f'<span>{escape(ch)}</span><span class="termNum">{k}</span>'
    html.append('<div class="termRow'+(' firstLetter' if new else '')+'">'+inner+'</div>')
   html.append('</div>')
  html.append('</div></section>')
 return ''.join(html)
def norm(s):
 return re.sub(r'\s+','',unicodedata.normalize('NFKC',s)).replace('−','-').replace('–','-')
def spot(d,names,k,keyword):
 """以题名为起点。定义或应用示例在下一页时，按关键词精确落到对应行。"""
 item=names['s'+k]
 n=item['page'];y=d[n].rect.height-item['to'][1]
 if keyword:
  loc=sorted((r['page'],d[0].rect.height-r['to'][1]) for name,r in names.items() if re.fullmatch(r's\d+\.\d+(\.\d+)?',name) and (r['page'],d[0].rect.height-r['to'][1])>(n,y))
  end=loc[0] if loc else (n+3,0)
  for j in range(n,end[0]+1):
   p=d[j]
   for box in p.search_for(keyword):
    if (j,box.y0)>=(n,y-6) and (j,box.y0)<end:
     return j,max(0,box.y0-24)
  raise AssertionError((k,n+1,keyword,'未找到索引的指定落点'))
 return n,max(0,y-19)
def insert(d,names,within,font,width,green,normal):
 import fitz
 toc={t:n for level,t,n in d.get_toc()}
 assert toc['主题索引']==names['idxzh']['page']+1
 rows=[];tops=0;pages=[];dest={}
 for k,ch,en,order,kw in load():dest[ch]=spot(d,names,k,kw)
 def top(p):
  nonlocal tops
  hit=set()
  for link in p.get_links():
   key=link.get('nameddest','')
   if key not in ['idxen','idxzh','stuck'] or key in hit:continue
   hit.add(key);tops+=1
   box=link['from'];n=names[key]['page']
   assert link['page']==n
   # 由链接中四字标签的真实末端写入页码，留白由 topicTop 预留。
   tag={'idxen':'英文索引','idxzh':'中文索引','stuck':'查错索引'}[key]
   opts=[q for q in p.search_for(tag) if abs(q.y0-box.y0)<12 and abs(q.x0-box.x0)<6]
   assert opts,(p.number+1,box,tag)
   q=opts[0];x=q.x1+4;y=(q.y1+q.y0)/2+4.35
   text='p.'+str(n+1);rect=fitz.Rect(x-1,y-12,x+33,y+3)
   assert not p.get_text(clip=rect).strip(),(p.number+1,tag,'页码留白')
   p.insert_text((x,y),text,**normal,fontsize=12.25,color=green)
   if rect.x1>box.x1+1:within(p,rect,n)
 top(d[1])
 for lang,idx,title,items in groups():
  num=toc[title];pages.append(num);p=d[num-1]
  top(p)
  # 取本页实际印出的知识点号作定位基准。一个条目占一条水平带。
  nums=sorted([w[:5] for w in p.get_text('words') if re.fullmatch(r'\d+\.\d+\.\d+',w[4])],key=lambda w:(w[0]>291,w[1]))
  assert len(nums)==len(items),(num,title,len(nums),len(items))
  for j,((x0,y0,x1,y1,code),(k,ch,en,py,kw)) in enumerate(zip(nums,items)):
   assert code==k,(num,j,code,k)
   target,y=dest[ch]
   a=59 if lang=='en' or j<24 else 307
   b=538 if lang=='en' or j>=24 else 291
   ymid=(y0+y1)/2
   line=fitz.Rect(a-3,ymid-11,b+1,ymid+11)
   txt=norm(p.get_text(clip=line))
   assert norm(ch) in txt and (lang=='zh' or norm(en) in txt),(num,j,txt,ch,en)
   x=b-3-width(str(target+1),fontsize=12.25)
   assert x-x1>=4 and not p.get_text(clip=(x-1,ymid-9,b+1,ymid+9)).strip(),(num,j,x,x1,'数字占位')
   p.insert_text((x,ymid+4.2),str(target+1),**font,fontsize=12.25,color=green)
   within(p,line,target,y)
   rows.append(['中文' if lang=='zh' else '英文',num,ch,en,k,target+1,round(y,2),kw,round(x,2),round(ymid,2)])
 assert pages==list(range(len(d)-len(pages)+1,len(d)+1)) and tops==len(pages)+3
 assert len(rows)==2*len(dest)==576
 with (A/'中英文主题定位.csv').open('w',encoding='utf-8-sig',newline='') as out:
  w=csv.writer(out);w.writerow(['分册索引','所在页','中文','英文','知识点','主教材页','距顶pt','正文指定词','页码x','行中心y']);w.writerows(rows)
 print('中英文主题索引',len(dest),'词，',len(rows),'个整行链接，',pages[0],pages[-1])
