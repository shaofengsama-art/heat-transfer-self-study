"""按全书训练题的实际编号生成两份复习清单、章节口述和四页选式表。"""
from pathlib import Path
from mathml import inline
from collections import defaultdict
import csv,re
S=Path(__file__).parent
def rows(name):
 return [t.split('|') for t in (S/(name+'.txt')).read_text().splitlines() if t.strip()]
def oral(c):
 title0=['量纲、温标与功率','热路与系统边界','导热、热源与肋片','瞬态模型与剩余显热','离散、稳定性与误差','边界层与相似','单相对流的选式条件','凝结、沸腾与热管','发射、吸收与反射','角系数与辐射热阻','换热器热计算','扩散传质与表面反应','优化与各向异性'][c]
 chunks=[]
 for i,title,ask,solve,more,answer in rows('面试'):
  if int(i)!=c:continue
  n=len(chunks)+1
  chunks.append(f'<div class="say"><div><b>{n}　{title}</b>　{inline(ask)}</div><p><strong>作答　</strong>{inline(solve)}</p><p><strong>追问　</strong>{inline(more)}　{inline(answer)}</p></div>')
 assert 3<=len(chunks)<=4
 return f'<section class="orals" id="oral{c}"><header>考研复试　/　第 {c} 章</header><h2>面试口述　{title0}</h2>'+''.join(chunks)+'</section>'
def sheets():
 chunks=[];head='';data=[];opened=False;cols=0
 for row in rows('核心选式')+[['#']]:
  kind,s=row[0][0],row[0][1:]
  if kind in '#>!%' and opened:data.append('</tbody></table>');opened=False
  if kind=='#':
   if head:
    k=len(chunks)+1
    chunks.append((f'formula{k}',str(k)+'　'+head,f'<section class="sheet" id="formula{k}"><header>闭卷考试核心选式速查总表　/　{k}</header><h2>{head}</h2>'+''.join(data)+'</section>'))
   head=s;data=[]
  elif kind=='>':data.append('<h3>'+s+'</h3>')
  elif kind=='%':
   cols=len(row);data.append('<table><thead><tr>'+''.join(f'<th>{f}</th>' for f in [s]+row[1:])+'</tr></thead><tbody>');opened=True
  elif kind=='!':data.append('<div class="endtip">'+inline(s)+'</div>')
  elif len(row)==1:
   if opened:data.append('</tbody></table>');opened=False
   data.append('<p>'+inline(row[0])+'</p>')
  else:
   assert opened and len(row)==cols,row
   data.append('<tr>'+''.join('<td>'+inline(f)+'</td>' for f in row)+'</tr>')
 assert len(chunks)==4
 return chunks
def generate(qs):
 ids={q[0] for q in qs}
 groups=defaultdict(list);record=[];days=defaultdict(set)
 for g,d,label,task,nums in rows('复习清单'):
  day=int(d);days[g].add(day);entries=[]
  i=0 if g=='3' else (day-1)//10+1
  for t in nums.split():
   start,sep,last=t.partition(':')
   pref,first=re.fullmatch(r'([DFG]|\d+\.\d+-)(\d+)',start).groups()
   end=pref+last if sep else start
   codes=[pref+str(n) for n in range(int(first),int(last or first)+1)]
   assert codes and all(x in ids for x in codes),codes
   labelnum=start+('～'+end if sep else '')
   record.append([f'plan{i}',day,labelnum,start,' '.join(codes)])
   entries.append(f'<span class="drill">{labelnum}</span>')
  groups[i].append(f'<div class="studyday"><div><b>第 {day} 天　{label}</b>　{task}</div><div class="numbers">'+' '.join(entries)+'</div></div>')
 assert days=={str(x):set(range(1,x+1)) for x in (3,30)}
 with (S.parent/'核验/复习清单映射.csv').open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(['清单','天','区间','首题','分解题号']);w.writerows(record)
 allSheets=sheets()
 links=[('outline','公开考纲与复习范围'),('method','计算题的模型选择与检查')]+[(k,'选式 '+title) for k,title,h in allSheets]
 html=''.join(h for _,_,h in allSheets)
 info=['第 1 天抓基础，第 2 天练选式，第 3 天闭卷。每组先遮住答案，错了圈出第一步。','前十天练导热。先写条件、再代数，次日从昨天的错题开始。','按几何和边界选式。每道题先写长度、物性温度和范围。','先做综合题，再做整卷。每晚选本章一道口述题，合书讲给自己听。']
 for i,body in groups.items():
  title=['3 天期末急救','30 天考研冲刺 · 第 1–10 天','30 天考研冲刺 · 第 11–20 天','30 天考研冲刺 · 第 21–30 天'][i]
  links.append((f'plan{i}',title))
  html+=f'<section id="plan{i}" class="revplan"><header>必刷清单　/　题号后的 p. 为该组在练习册的起页</header><h2>{title}</h2><p>{info[i]}</p>'+''.join(body)+'</section>'
 return ''.join(f'<div class="entry"><a href="#{key}">{name}</a></div>' for key,name in links),html
