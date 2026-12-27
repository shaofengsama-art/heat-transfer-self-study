"""从分章导读生成电子检索、纸本查页表和两份逐题校核记录。"""
from pathlib import Path
from dataclasses import dataclass
from itertools import groupby
from html import escape
import csv,re
S=Path(__file__).resolve().parent
T=S/'追溯'
A=S.parent/'核验'

@dataclass(frozen=True)
class Item:
 c:int
 review:bool
 j:int
 pg:int
 sec:str
 topic:str
 step:str
 caution:str
 @property
 def number(self):return f'{self.c}{"." if self.review else "-"}{self.j}'
 @property
 def id(self):return ('r' if self.review else 'o')+f'{self.c}-{self.j}'
 @property
 def kind(self):return '复习题' if self.review else '习题'

def blocks(rows,by):
 for key,block in groupby(rows,key=by):
  items=list(block)
  yield key,items[0],items[-1]

def write_csv(name,header,seq):
 with (A/(name+'.csv')).open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(header);w.writerows(seq)

def refresh():
 sub=dict(s[1:].split(maxsplit=1) for p in S.glob('[0-9][0-9].txt') for s in p.read_text().splitlines() if s.startswith('+'))
 terms={**sub}
 for c,t in enumerate((S/'标题.txt').read_text().splitlines()):
  for n,k in enumerate(t.split('|')[1:],1):terms[f'{c}.{n}']=k
 rows=[]
 for c in range(1,13):
  pg=None
  for raw in (S/'逐题导读'/f'{c:02d}.txt').read_text().splitlines():
   if raw.startswith('@'):
    n=int(raw[1:])
    assert pg is None or n==pg+1,(c,n,pg)
    pg=n;continue
   a=raw.split('|')
   assert len(a) in [4,5] and all(a) and pg,(c,raw)
   j,i,t,first=a[:4]
   assert i in sub,(c,j,i)
   for ref in re.findall(r'§(\d+\.\d+(?:\.\d+)?)',raw):assert ref in terms,(raw,ref)
   rows.append(Item(c,j.startswith('R'),int(j.lstrip('R')),pg,i,t,first,a[4] if len(a)==5 else ''))
 assert len({q.id for q in rows})==len(rows)==754
 with (T/'原题页与核对状态.csv').open(encoding='utf-8-sig') as f:
  old=list(csv.reader(f))[1:]
 assert [(q.number,q.pg) for q in rows if not q.review]==[(r[0],int(r[1])) for r in old]
 assert [sum(q.review==v for q in rows) for v in [False,True]]==[624,130]
 for review,label in [(False,'习题'),(True,'复习题')]:
  write_csv('原书'+label+'逐题定位',['原题','印刷页','扫描页','建议前置','首查知识点','状态','知识对象','第一步','条件与疑点','电子定位'],
    ([q.number,q.pg,q.pg+15,q.sec,sub[q.sec],'题号、起页与首步导读，未作完整解答',q.topic,q.step,q.caution,'#'+q.id] for q in rows if q.review==review))
 groups={};checks=[];ranges=[];sections=[]
 refs=(S/'路线.txt').read_text().splitlines()
 for c in range(1,13):
  r=[q for q in rows if q.c==c and q.review]
  e=[q for q in rows if q.c==c and not q.review]
  for a in [r,e]:assert [q.j for q in a]==list(range(1,len(a)+1))
  assert [r[0].pg,e[0].pg if e else 0]==[int(x) for x in refs[c].split('|')[1].split()[:2]]
  groups[c]=(r,e)
  checks.append([c,r[0].pg,r[0].pg+15,len(r),len(e),sum(bool(q.caution) for q in r+e)])
  if e:
   same=list(blocks(e,lambda q:q.sec))
   ranges.append(';'.join(f'{a.j} {b.j} {a.pg} {b.pg} {i}' for i,a,b in same))
   sections.append(' '.join(f'{b.j}:{i}' for i,a,b in same))
 write_csv('复习题',['章','印刷起页','扫描起页','复习题','习题','附条件提示'],checks)
 (S/'原题页.txt').write_text('\n'.join(ranges)+'\n')
 (S/'原题分组.txt').write_text('\n'.join(sections)+'\n')
 print('原书首步导读',len(rows),'条，附条件或疑点',sum(bool(q.caution) for q in rows),'条')
 return groups

def reference(text):
 return re.sub(r'§(\d+\.\d+(?:\.\d+)?)',r'<a href="#s\1">§\1</a>',escape(text))

def web_index(groups,term):
 opts=''.join(f'<option value="{c}">第 {c} 章</option>' for c in groups)
 out=['''<section id="originals"><header>附录 F　/　原书查题索引</header><h2>原书查题</h2>
<p>《传热学》第六版 · 解题第一步</p>
<form id="oqForm" role="search" aria-label="在原书导读中检索">
<div class="oqBar"><input id="oqText" type="search" aria-label="原书题号或关键词" placeholder="1-9、复习 1.3 或词语" autocomplete="off"><button type="reset">清空</button></div>
<div class="oqChoice"><select id="oqChapter" aria-label="按章选题"><option value="">按章选题</option>'''+opts+'''</select>
<select id="oqKind" aria-label="题型"><option value="o">习题</option><option value="r">复习题</option></select>
<select id="oqNumber" aria-label="原书题号与主题" disabled><option value="">选题号</option></select></div></form>
<div id="oqStatus" role="status"></div><div id="oqMatches"></div><div id="oqShelf">''']
 for r,e in groups.values():
  for q in r+e:
   out.append(f'<div hidden class="oqCard" id="{q.id}" data-no="{q.number}"><h3>{q.kind} {q.number}　{escape(q.topic)}</h3>')
   out.append(f'<p><b>第一步　</b>{reference(q.step)}</p>')
   if q.caution:out.append('<p>'+reference(q.caution)+'</p>')
   out.append(f'<p><a href="#s{q.sec}">§{q.sec}　{escape(term(q.sec))}</a></p>')
   out.append(f'<div class="oqBase"><span>原书第 {q.pg} 页</span><a href="#{q.id}">本题链接</a></div></div>')
 out.append('</div></section>')
 return ''.join(out)

def print_index(groups,titles):
 # 查页表每章按题号排，在同一页开头的题目合并成一项。
 out=[]
 def seq(qs):
  return ''.join(f'<span><b>{a.number}'+(f'～{b.j}' if a!=b else '')+f'</b>　{pg}</span>' for pg,a,b in blocks(qs,lambda q:q.pg))
 for part in [range(1,7),range(7,13)]:
  heading=f'原书查题 · 第 {part.start} 至 {part.stop-1} 章'
  out.append(f'<section class="opaper" id="originals{"" if part.start==1 else "2"}"><header>附录 F　/　原书查题索引</header><h2>{heading}</h2>')
  out.append('<p>每组左为题号，右为原书页码。此表用 1.3 表示第 1 章复习题 3，1-3 表示习题 3。解题第一步见电子版“查题”。</p>')
  for c in part:
   r,e=groups[c]
   out.append(f'<div class="ogroup"><h3><a href="#ch{c}">第{c}章　{titles[c][0]}</a></h3><div class="opages">{seq(r)}{seq(e)}</div></div>')
  out.append('</section>')
 return ''.join(out)

def tables():
 data=[line.split('|') for line in (S/'附录查数.txt').read_text().splitlines()]
 assert len(data)==20
 out=['<div class="pkeys"><div class="phead" aria-hidden="true"><b>附录</b><b>物性或图表</b><b>原书页</b><b>查表时注意</b><b>对应节</b></div>']
 for j,(pg,title,tip,sec) in enumerate(data,1):
  out.append(f'<div class="pkey"><b>{j:02d}</b><span>{title}</span><span>p.{pg}</span><span>{tip}</span><a href="#s{sec}">§{sec}</a></div>')
 return ''.join(out)+'</div>'

if __name__=='__main__':refresh()
