"""在加完页码的成书上逐条回读中英文主题词和目的地，另核对六组工况与讲解。"""
from pathlib import Path
import unicodedata, csv, json, re, fitz
from collections import Counter
S=Path(__file__).resolve().parent;A=S.parent/'核验'
def rows(name):return list(csv.DictReader((A/(name+'.csv')).open(encoding='utf-8-sig')))
def read(name):return json.loads((A/(name+'.json')).read_text())
def norm(s):return re.sub(r'\s+','',unicodedata.normalize('NFKC',s)).replace('–','-').replace('−','-')
def themes(d):
 words=[r.split('|') for r in (S/'主题词.txt').read_text().splitlines() if r]
 t={zh:(sec,en,pin,word) for sec,zh,en,pin,word in words}
 toc={label:p for lev,label,p in d.get_toc()}
 loc={r['编号']:r for r in rows('目录与正文定位') if r['层级']=='3'}
 n=toc['主题索引']
 assert len(t)==288 and len(d)==n+17
 data=rows('中英文主题定位')
 assert len(data)==576 and len({k.rsplit('.',1)[0] for k,*_ in words})==74
 assert all(k in loc for k,*_ in words)
 assert [r['中文'] for r in data[:288]]==[q[1] for q in sorted(words,key=lambda q:q[3])]
 assert [r['英文'] for r in data[288:]]==[q[2] for q in sorted(words,key=lambda q:re.sub('[^a-z]','',q[2].lower()))]
 name=d.resolve_names();direct=0;head=0;min_gap=500
 for pg in [2]+list(range(n,n+18)):
  p=d[pg-1];links=p.get_links();txt=norm(p.get_text());labels=[x for x in links if x.get('nameddest') in ('idxzh','idxen','stuck')]
  assert len(labels)==(3 if pg==2 else 1),pg
  for q in labels:
   key=q['nameddest'];dest=name[key]['page']+1
   label={'idxen':'英文索引','idxzh':'中文索引','stuck':'查错索引'}[key]
   assert q['page']+1==dest and norm(p.get_text(clip=q['from']+(-1,-2,2,2)))==label+'p.'+str(dest),(pg,label,p.get_text(clip=q['from']))
   head+=1
  if pg==2:continue
  check=[r for r in data if int(r['所在页'])==pg]
  zh=pg<n+6
  local=[q for q in links if q['kind']==fitz.LINK_GOTO and q['from'].width>215]
  assert len(local)==len(check)==(48 if zh else 24),(pg,len(local),len(check))
  for idx,l in enumerate(local):
   assert not any(l['from'].intersects(j['from']) for j in local[:idx]),(pg,idx,'点击区重叠')
  for r in check:
   cn=r['中文'];sec,en,pin,key=t[cn]
   assert sec==r['知识点'] and en==r['英文'] and key==r['正文指定词']
   x,y=float(r['页码x']),float(r['行中心y'])
   at=[li for li in local if li['from'].contains(fitz.Point(x,y))]
   assert len(at)==1,(cn,x,y)
   li=at[0];box=li['from'];num=li['page']+1
   assert num==int(r['主教材页']) and abs(li['to'].y-float(r['距顶pt']))<.02,(pg,cn)
   parts=p.get_text('words',clip=box,sort=True)
   fields=sorted(parts,key=lambda e:e[0])
   content=norm(''.join(v[4] for v in fields))
   expect=norm(('' if zh else en)+cn+sec+str(num))
   assert content==expect or content[0].isalpha() and content[1:]==expect,(pg,cn,content,expect)
   gap=min(right[0]-left[2] for left,right in zip(fields,fields[1:]))
   min_gap=min(min_gap,gap)
   assert gap>=-.45 and fields[-1][4]==str(num) and fields[-2][4]==sec,(pg,cn,gap)
   want=int(loc[sec]['主教材实物页']);selfref=name['s'+sec]
   assert want==selfref['page']+1
   if key:
    pos=li['to'].y
    assert 0<=num-want<=3 and any(abs(b.y0-pos-24)<.3 for b in d[num-1].search_for(key)),(pg,cn,key)
   else:
    assert want==num and abs(max(0,p.rect.height-selfref['to'][1]-19)-li['to'].y)<.05,(cn,want,num)
    assert norm(loc[sec]['学科名称']) in norm(d[num-1].get_text()),sec
   direct+=1
 assert direct==576 and head==21
 for shown in ('中文','英文'):
  sub={r['中文']:r['主教材页'] for r in data if r['分册索引']==shown}
  assert len(sub)==288
  if shown=='中文':pairs=sub
  else:assert pairs==sub
 got=read('主题词检索')
 assert len(got['result'])==1152 and not got['miss'] and not got['other']
 for panel in ('find','quickSearch'):
  assert Counter((s,t) for p,s,t,i,cnt in got['result'] if p==panel and i==1)==Counter((s,w) for s,zh,en,*_ in words for w in [zh,en])
 print('288 词双向索引与整行落点',direct,'主入口、快捷目录双语首条命中',1152,'中文起页',n,'英文起页',n+6,'文字间最小净空',round(min_gap,2))
 return {'中文起页':n,'英文起页':n+6,'主题词':len(t),'索引定位':direct,'索引导航':head,'双语检索':1152}
def verify(d,html,standalone):
 stats=themes(d)
 assert html.count('id="evolution"')==1 and not 'id="evolution"' in standalone
 a=read('时间推进复核');b=read('推进实测')
 assert a['工况']==6 and a['温度值']==len(rows('时间推进复算'))==3528 and a['时间层']==98
 assert max(a[k] for k in ('最大差K','最大离散残差K','节点温度和最大漂移K'))<2e-11
 assert [r['width'] for r in b]==[320,390,768,1200,1440] and all(r['minPx']>=18 and all(r[t] for t in ('keys','play','pause','restart')) for r in b)
 stats.update({'时间层':98,'推进温度值':3528,'推进曲线点':sum(r['points'] for r in b),'推进读数':sum(r['readings'] for r in b)})
 assert stats['推进曲线点']==19110 and stats['推进读数']==1470
 for text in (html,standalone):
  assert text.count('<video controls muted ')==11 and '开启讲解' in text and '无声短片' not in text
 tracks=rows('讲解音轨')
 assert len(tracks)==22 and len(rows('逐段音量'))==188
 assert sum(int(q['讲解段']) for q in tracks)==188 and len(set(q['解码音轨SHA256'] for q in tracks))==11
 assert len(rows('短片片段核对'))==2*sum(int(q['定位点']) for q in rows('短片全解码') if '/' not in q['视频'])
 assert all('普通话' in r['声音'] for r in rows('短片全解码'))
 assert len(read('离线播放与交互'))==2 and all(q['voices']==q['players']==11 and not q['errors'] for f,q in read('离线播放与交互'))
 stats.update({'讲解段':94,'解码音轨':22,'原画一致':22})
 return stats
if __name__=='__main__':themes(fitz.open(S.parent/'主教材.pdf'))
