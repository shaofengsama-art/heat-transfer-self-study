"""另启干净目录从最低输入重建。原版文件只读，校验报告写到标准输出。"""
import hashlib,sys,tempfile,shutil,subprocess,os,fitz
from pathlib import Path
here=Path(__file__).resolve().parent
book=here.parent
def dig(p):
 return hashlib.sha256(p.read_bytes()).hexdigest()
def compare(working):
 def samples(src):
  folder=src/'核验'
  return {p.relative_to(folder).as_posix() for p in folder.rglob('*.png') if p.relative_to(folder).parts[0]!='短片'}
 before,after=samples(book),samples(working)
 print('比较排印页、屏幕取样和成片抽帧的文件清单，工作版',len(before),'张，重建',len(after),'张。')
 assert after==before,('当前独有',sorted(before-after),'重建独有',sorted(after-before))

 items=['开始学习.html','实验室/实验图解.html']
 items+=['实验室/装置数据.js']+[p.relative_to(book).as_posix() for p in sorted((book/'实验室/图').iterdir()) if p.suffix in ('.webp','.jpg')]
 items+=['核验/'+name for name in ('中英文主题定位.csv','主题词检索.json','讲解音轨.csv','逐段音量.csv','讲解时间.csv','音画合成记录.csv','时间推进复算.csv','时间推进复核.json','时间推进基准.json','推进实测.json','短片全解码.csv','短片片段核对.csv','共用资源复核.json','进度与目录实测.json','计算器实测.json','随堂计算复算.csv','随堂基准.json','教学实测.json','四步例复算.csv','手册关系复核.csv','先猜实测.json','复习清单起页.csv','节末练习起页.csv')]
 items+=['印刷底稿/'+name+'.html' for name in ('主教材','练习册','解析册','考试复习手册')]
 items+=['核验/'+name for name in ('成书统计.json','目录与正文定位.csv','跨册跳转.csv','训练映射.csv','逐节台账.csv','模型与算例交叉核算.csv','第五至八章独立数值复算.csv','第九至十二章独立数值复算.csv','散热板网格与排法.csv','逐项内容定位.csv','原书习题逐题定位.csv','原书复习题逐题定位.csv','复习题.csv','查题测试.json','短片文字预检.csv','精简/按章对照.csv','精简/逐节对照.csv','精简/逐节查看.html','精简/精简统计.json','全书原理图逐状态.json','图线复核.json','本地链接与检索.json','纸本字号统计.json','纸本小字复核.csv')]
 for rel in items:
  assert dig(book/rel)==dig(working/rel),rel
 print('网页、印刷稿、书签目录、训练与复算等',len(items),'个文件逐字节相同。')
 for title in ('主教材','练习册','解析册','考试复习手册'):
  file=title+'.pdf'
  with fitz.open(book/file) as old,fitz.open(working/file) as new:
   assert len(old)==len(new) and old.get_toc()==new.get_toc(),title
   for ix,(a,b) in enumerate(zip(old,new),1):
    assert a.get_text()==b.get_text(),(title,ix,'字句')
    assert a.get_pixmap().samples==b.get_pixmap().samples,(title,ix,'渲染')
   print(title,len(old),'页，目录、逐页文本与 72 dpi 渲染相同。')
 import json
 def combined(base):
  obj=json.loads((base/'核验/合订核验.json').read_text())
  assert obj.pop('SHA256')==dig(base/'四册合订本.pdf')
  return obj
 assert combined(working)==combined(book)
 print('两次合订均逐页比对四册正文和画面，内部链接、书签、页标和分册起页核对相同。')
 print('本版阅读包 SHA256',dig(book/'传热学自学版_离线阅读包.zip'))
 print('独立重建包 SHA256',dig(working/'传热学自学版_离线阅读包.zip'))
 print('PDF 文件内部时间戳和 ZIP 的文件时间可能不同，未要求压缩包字节一致。')
with tempfile.TemporaryDirectory(prefix='heat-rebuild-') as folder:
 work=Path(folder)/'热学 验证'
 src=work/'编辑源'
 shutil.copytree(here,src,ignore=shutil.ignore_patterns('__pycache__','*.pyc','.DS_Store'))
 shutil.copy2(book/'阅读说明.md',work)
 films=list((book/'实验室').rglob('*.mp4'))
 assert len(films)==22
 for f in films:
  copy=work/f.relative_to(book)
  copy.parent.mkdir(parents=True,exist_ok=True)
  shutil.copy2(f,copy)
 assert set(x.name for x in work.iterdir())=={'编辑源','阅读说明.md','实验室'}
 print('输入仅含编辑源、阅读说明和 22 份视频，无原书、既有成品网页、PDF 和核验目录。',flush=True)
 r=subprocess.run([sys.executable,'编辑源/构建.py'],cwd=work,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'},text=True,capture_output=True)
 if r.returncode:
  print(r.stdout[-3500:],r.stderr[-2500:],file=sys.stderr)
  r.check_returncode()
 print('重建及新包解压测试结束。')
 compare(work)
