import fitz,re
from pathlib import Path
from collections import Counter
D=Path(__file__).resolve().parent.parent/'核验/简排'
d=fitz.open(D/'四节抽样.pdf')
from 推导页码 import insert_related
print('进阶双向页码',insert_related(d))
d.save(D/'四节待替换.pdf',garbage=1,deflate=True)
d.close()
(D/'四节待替换.pdf').replace(D/'四节抽样.pdf')
d=fitz.open(D/'四节抽样.pdf')
out={}
for level,title,n in d.get_toc():
 m=re.match(r'^(1\.1|2\.1|3\.1|7\.2|7\.2\.4|7\.2\.3)\s',title)
 if m:
  out[m[1]]=n
  d[n-1].get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False).save(D/f'纸本{m[1]}.png')
c=Counter()
for p in d:
 txt=p.get_text()
 print(p.number+1,txt[:22].replace('\n',' '),len(txt),txt[-45:].replace('\n',' '))
 for line in p.get_texttrace():
  for ch,gid,origin,bbox in line['chars']:
   if 0x4e00<=ch<=0x9fff:c[round(line['size'],2)]+=1
print(out,sorted(c.items()))
(D/'字号与页码.txt').write_text(str(out)+'\n'+str(sorted(c.items())))

