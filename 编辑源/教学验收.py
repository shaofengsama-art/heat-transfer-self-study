"""跟算例、微互动、短推导、手册和各题组的纸电回读。"""
from pathlib import Path
from collections import Counter
import fitz,re,json,unicodedata
S=Path(__file__).resolve().parent;B=S.parent;A=B/'核验'
def compact(t):
 return re.sub(r'\s+','',unicodedata.normalize('NFKC',t))
def check(main,rev,html,data,plans,ids,pages):
 texts=[compact(p.get_text()) for p in main]
 paper=(B/'印刷底稿/主教材.html').read_text()
 groups=Counter()
 ex=data('四步例复算')
 for k in set(r[0] for r in ex):
  groups[int(k.split('.')[0])]+=1
 assert all(groups[i] in (2,3) for i in range(13)) and sum(groups.values())==32
 assert paper.count('class="worked"')==html.count('class="worked"')==32
 parts=['题意与已知','模型与假设','分步求解','物理校验']
 for s in texts:
  assert len(set(s.count(t) for t in parts))==1,('跟算例跨页',s[:50])
 assert sum(t.count(parts[0]) for t in texts)==32
 g=(S/'先猜.txt').read_text().splitlines()
 assert len(g)==30==html.count('class="predict"')==paper.count('class="predict"')
 assert all(sum(a.startswith(str(i)+'.') for a in g) in (2,3) for i in range(13))
 for row in g:
  sec,q,l,r,key,reason=row.split('|')
  z=[t for t in texts if compact(q) in t]
  assert len(z)==1 and compact(reason) in z[0] and '先猜一猜' in z[0],(sec,q)
 tests=json.loads((A/'先猜实测.json').read_text())
 assert len(tests)==3 and all(z['questions']==30 and z['choices']==60 and z['worked']==32 for z in tests)
 allMore=re.findall(r'<details class="extend" id="([^"]+)"><summary>.*?</summary>(.*?)</details>',html,re.S)
 short=[key for key,body in allMore if len(re.sub(r'<[^>]*>|\s+','',body))<250 and not re.search(r'<(?:figure|svg|img|video|table)\b|data-lab=',body)]
 assert short and all(f'data-read="{key}"' in paper and 'id="from-'+key+'"' not in paper for key in short)
 points=rev.resolve_names()
 stems=[s.split('|') for s in (S/'面试.txt').read_text().splitlines()]
 assert len(set(x[2] for x in stems))==len(stems)==49
 slides=[n-1 for lev,t,n in rev.get_toc() if t.startswith('面试口述　')]
 assert len(slides)==13
 for i,n in enumerate(slides):
  z=compact(rev[n].get_text())
  q=[x[1] for x in stems if int(x[0])==i]
  assert len(q) in (3,4) and z.count('追问')==len(q) and all(compact(t) in z for t in q),(n,q,z[:70])
  assert n==points['c'+str(i)]['page']+1 and '合书复述' in compact(rev[n-1].get_text()),(i,n)
 seq=[points[k]['page'] for k in ['formula1','formula2','formula3','formula4','plan0','plan1','plan2','plan3']]
 assert seq==list(range(len(rev)-8,len(rev))),seq
 for n in seq[:4]:
  z=compact(rev[n].get_text())
  assert '核心选式速查总表' in z and '§' in z
 sets=data('复习清单映射');targets=data('复习清单起页')
 assert len(plans)==len(sets)==len(targets)==83
 assert [r[0] for r in targets]==[x[2] for x in sets]
 assert len(set(v[1] for v in sets if v[0]=='plan0'))==3
 assert len(set(v[1] for v in sets if v[0]!='plan0'))==30
 cnt=[0,0]
 for (key,day,txt,code,span),(label,k,m,n,x,y),link in zip(sets,targets,plans):
  assert label==txt and k==code and k==link[2] and m==link[1] and n==link[4] and link[3]=='练习册'
  assert all(tag in ids for tag in span.split())
  cnt[key!='plan0']+=len(span.split())
  assert points[key]['page']==int(m)-1 and pages['练习册'][code][0]==int(n)
  p=rev[int(m)-1];x=float(x);y=float(y)
  assert compact(p.get_text(clip=fitz.Rect(x-1,y-13,x+37,y+4)))=='p.'+n,(key,x,y)
  assert len([v for v in p.get_links() if v['kind']==fitz.LINK_GOTOR and v['page']==int(n)-1 and fitz.Point(x+1,y-3) in v['from']])==1
 assert len(data('手册关系复核'))>=105
 report={'速查复核':len(data('手册关系复核')),'四步例':32,'数值回查':len(ex),'先猜后验':30,'选读':len(allMore),'短选读就地':len(short),'口述与追问':len(stems),'速查与清单页':[p+1 for p in seq],'清单题组':len(plans),'两套题次':cnt}
 print('纸电教学验收',report)
 (A/'教学实测.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
 return report
