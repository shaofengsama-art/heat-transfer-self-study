"""在本地重建全部正式成果。复用已保存的模型数据、渲染图和短片，读者无需开发环境。"""
from pathlib import Path
from 实验对照 import media
import subprocess,sys,shutil,zipfile,hashlib,csv,os,tempfile,datetime
S=Path(__file__).resolve().parent;B=S.parent;A=B/'核验'
for p in (A,A/'图版',A/'短片',B/'实验室'):p.mkdir(exist_ok=True)
for n in ['node','ffmpeg','ffprobe','pdffonts','pdftoppm']:
 if not shutil.which(n):raise RuntimeError('未找到 '+n)
env={**os.environ,'PYTHON':sys.executable,'PYTHONDONTWRITEBYTECODE':'1'}
for var in ['WEBONLY','BOOK_TEST_ROOT','MEDIATEST','TYPE_PROBE','PROOF_DIR','SHORT_SCREEN','FIG_PROOF']:env.pop(var,None)
def digest(data):return hashlib.sha256(data).hexdigest()
def run(name,log,options={}):
 print('开始',name,flush=True)
 res=subprocess.run([('node' if name.endswith('cjs') else sys.executable),str(S/name)],capture_output=True,text=True,cwd=S,env={**env,**options})
 print(res.stdout,res.stderr,flush=True)
 print(name,res.stdout,res.stderr,file=log,flush=True)
 res.check_returncode()
with (A/'构建记录.txt').open('w') as log:
 print('本地排印',datetime.datetime.now().astimezone().isoformat(timespec='seconds'),file=log)
 for name in ['生成.py','印刷.cjs','页码.py','四册合订.py','目录检查.py','核算.py','非稳态复算.py','实验复算.py','对流与辐射复算.py','辐射与设备复算.py','工程表复算.py','教学复算.py','随堂复算.py','时间推进复算.py','推进实测.cjs','主题实测.cjs','共享图复核.cjs','学习实测.cjs','计算实测.cjs','跟算检查.cjs','主线复核.cjs','精简对照.py','精简检查.cjs','阅读链接.cjs','查题复核.cjs','简排预览.cjs','阅读尺寸.cjs','标题定位与对比度.cjs','整书抽查.cjs','纸本字号.py','实验检查.cjs','全图实测.cjs','图线复核.cjs','放大复核.cjs','专题图检查.cjs','操作复核.cjs','离线实验.cjs','短片核验.py','语音复核.py','验收.py']:
  run(name,log)
 files=[B/n for n in ['开始学习.html','主教材.pdf','练习册.pdf','解析册.pdf','考试复习手册.pdf','四册合订本.pdf','阅读说明.md','实验室/实验图解.html',]]
 files.extend(B/'实验室'/sub/name for sub in ('','竖屏') for name in media.values())
 art=B/'实验室'/'图'
 files+=[B/'实验室'/'装置数据.js']
 for ext,n in [('webp',26),('jpg',22)]:
  pics=sorted(art.glob('*.'+ext))
  assert len(pics)==n
  files+=pics
 assert len(files)==79 and len(set(files))==79
 with (A/'成品校验.csv').open('w',newline='',encoding='utf-8-sig') as fp:
  w=csv.writer(fp);w.writerow(['文件','字节','SHA256'])
  for p in files:w.writerow([p.relative_to(B),p.stat().st_size,digest(p.read_bytes())])
 z=B/'传热学自学版_离线阅读包.zip';tmp=z.with_suffix('.partial')
 def arc(p):return '传热学自学版/'+p.relative_to(B).as_posix()
 with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as out:
  for p in files:out.write(p,arc(p))
 with zipfile.ZipFile(tmp) as out:
  assert not out.testzip() and out.namelist()==[arc(p) for p in files]
  with tempfile.TemporaryDirectory(prefix='heat-test-') as folder:
   out.extractall(folder)
   for p in files:assert (Path(folder)/arc(p)).read_bytes()==p.read_bytes()
   print('解压到独立临时目录，复测 file:// 两入口与播放',file=log,flush=True)
   for name in ['共享图复核.cjs','学习实测.cjs','计算实测.cjs','主题实测.cjs','推进实测.cjs']:
    run(name,log,{'BOOK_TEST_ROOT':str(Path(folder)/'传热学自学版')})
   run('阅读链接.cjs',log,{'BOOK_TEST_ROOT':str(Path(folder)/'传热学自学版')})
   run('查题复核.cjs',log,{'BOOK_TEST_ROOT':str(Path(folder)/'传热学自学版')})
   run('跟算检查.cjs',log,{'BOOK_TEST_ROOT':str(Path(folder)/'传热学自学版')})
   run('操作复核.cjs',log,{'BOOK_TEST_ROOT':str(Path(folder)/'传热学自学版')})
   run('离线实验.cjs',log,{'BOOK_TEST_ROOT':str(Path(folder)/'传热学自学版')})
 os.replace(tmp,z)
 msg=f'{z.name}　{z.stat().st_size} 字节\nCRC 通过，{len(files)} 文件解压后逐字节相同。独立副本以 file:// 通过离线入口、共用图解码、进度备份、错题复刷、随堂计算、相对路径、装置、主题词检索、时间推进、讲解控制和短片定位复测。\nSHA256 {digest(z.read_bytes())}\n'
 (A/'打包核验.txt').write_text(msg)
 print(msg,file=log)
 print(msg)
 run('核验报告.py',log)
