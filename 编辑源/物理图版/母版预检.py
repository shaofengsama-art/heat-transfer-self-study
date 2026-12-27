"""将排片.cjs --check 的原始 TSV 与同批静音 MP4 关联，供音画合成和复查。"""
from pathlib import Path
from 音画合成 import sha,probe,films,media,P
import csv,sys
def write(src,clips,out):
 assert not out.exists()
 items=list(csv.DictReader(src.open(encoding='utf-8-sig'),delimiter='\t'))
 assert len(items)==22
 rows=[];seen=set()
 scripts=['排片.cjs','双屏影片.js','设备与设计影片.js','分镜.txt']
 for r in items:
  k=r['片名标识']
  phone=r['画面']=='竖屏'
  assert r['画面'] in ('宽屏','竖屏') and k in media and (k,phone) not in seen
  seen.add((k,phone))
  f=clips/('竖屏' if phone else '')/media[k]
  vs,=probe(f)
  assert vs['codec_name']=='h264' and int(vs['nb_frames'])==int(r['编码帧'])==films[k][0]*24
  assert vs['width']==(1080 if phone else 1920)
  assert float(r['最小边距'])>=8 and float(r['最低设计字级'])>=(59 if phone else 39)
  assert int(r['文字框'])>=int(r['去重时刻'])>0
  rows.append([*r.values(),f.relative_to(clips).as_posix(),sha(f),*[sha(P/s) for s in scripts]])
 with out.open('x',encoding='utf-8-sig',newline='') as file:
  w=csv.writer(file);w.writerow([*items[0].keys(),'视频','SHA256',*scripts]);w.writerows(rows)
if __name__=='__main__':write(*map(Path,sys.argv[1:]))
