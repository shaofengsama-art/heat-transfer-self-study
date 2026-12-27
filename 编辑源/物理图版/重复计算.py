"""本机 MATLAB 空目录复算。输出一致才替换核验记录。"""
from pathlib import Path
import tempfile,shutil,os,datetime,hashlib,subprocess
base=Path(__file__).resolve().parent
inputs=['heatLab.m','transportLab.m','equipmentLab.m']
expected=[p.relative_to(base) for p in sorted((base/'工况').glob('*')) if p.suffix in ('.csv','.json')]
assert [sum(p.suffix==e for p in expected) for e in ('.json','.csv')]==[19,4]
matlab=os.environ.get('MATLAB_BIN') or shutil.which('matlab') or '/Applications/MATLAB_R2026b.app/bin/matlab'
with tempfile.TemporaryDirectory(prefix='heat-recompute-') as d:
 work=Path(d)
 for file in inputs:shutil.copy2(base/file,work/file)
 # 个别版本的后台服务会沿用标准输出描述符。写临时日志，等待计算进程退出即可。
 log=work/'matlab-batch.log'
 with log.open('wb') as out:
  run=subprocess.run([matlab,'-batch','disp(version);heatLab;transportLab;equipmentLab'],cwd=d,stdout=out,stderr=subprocess.STDOUT)
 output=log.read_text(encoding='utf-8',errors='replace')
 print(output);run.check_returncode()
 assert set(work.glob('工况/*'))=={work/p for p in expected}
 lines=[]
 for p in [*inputs,*expected]:
  data=(work/p).read_bytes()
  assert data==(base/p).read_bytes(),p
  lines.append(hashlib.sha256(data).hexdigest()+'  '+str(p))
 report=f'{datetime.date.today()} 本机 MATLAB 空目录重复计算。三份 m 文件及输出的 19 份 JSON、4 份 CSV 逐字节相同。'
 (base/'MATLAB重算记录.txt').write_text(report+'\n'+output+'\n\n'+'\n'.join(lines)+'\n')
 print(report)
