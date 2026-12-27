"""独立复算 §12.2。默认只核对，--write 才替换留存数据。只在临时目录产生可执行文件。"""
from pathlib import Path
import csv,subprocess,io,hashlib,tempfile,sys,math,shutil
S=Path(__file__).resolve().parent
cpp=S/'板温对算.cpp'
result=S/'板温独立解.csv'
record=S/'板温校验.txt'
def signed():
 return ''.join(hashlib.sha256(x.read_bytes()).hexdigest()+'  '+x.name+'\n' for x in (cpp,result,Path(__file__)))
def verify():
 assert record.read_text()==signed(),'独立求解器或导出表已改，重跑 python3 物理图版/重算板温.py --write'
def read(text):
 out={}
 for row in csv.DictReader(io.StringIO(text)):
  ident=(row['method'],row['pattern'],int(row['n']))
  assert ident not in out
  out[ident]=[float(row[k]) for k in ('mean_rise_K','peak_rise_K','cold_W','max_residual_W')]
 assert len(out)==180
 return out
def main(write):
 compiler=shutil.which('clang++') or shutil.which('g++')
 if not compiler:raise RuntimeError('需要 C++17 编译器，仅独立重算板温时需要')
 with tempfile.TemporaryDirectory() as tmp:
  exe=Path(tmp)/'solve'
  subprocess.run([compiler,'-std=c++17','-O3',str(cpp),'-o',str(exe)],check=True)
  text=subprocess.check_output([str(exe)],text=True)
 vals=read(text)
 if write:
  result.write_text(text)
  record.write_text(signed())
 else:
  verify()
  old=read(result.read_text())
  assert vals.keys()==old.keys()
  assert all(abs(a-b)<1.e-8 for k in vals for a,b in zip(vals[k],old[k]))
 print('180 次求解，冷端功率最大偏差 %.3g W，节点残差最大 %.3g W。'%(max(abs(r[2]-1.) for r in vals.values()),max(abs(r[3]) for r in vals.values())))
if __name__=='__main__':main('--write' in sys.argv)
