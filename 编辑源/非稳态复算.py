"""第3章及第4章的独立数值校核，仅使用 Python 标准库。
长圆柱贝塞尔函数优先调用系统数学库，缺失时改用 Decimal 幂级数。
不读取正文给出的数表作为输入。"""
import math as m, csv, ctypes, ctypes.util
from decimal import Decimal, localcontext
from pathlib import Path
from functools import lru_cache
A=Path(__file__).resolve().parents[1]/'核验'
A.mkdir(exist_ok=True)
def bessel_series(n,x):
 with localcontext() as ctx:
  ctx.prec=65
  y=Decimal(str(x))/2
  value=term=Decimal(1) if n==0 else y
  for j in range(1,300):
   term *= -y*y/Decimal(j*(j+n))
   value+=term
   if abs(term)<Decimal('1e-43'):return float(value)
  raise ArithmeticError(x)
try:
 lib=ctypes.CDLL(ctypes.util.find_library('m'))
 J0,J1=lib.j0,lib.j1
 for func in (J0,J1):
  func.restype=ctypes.c_double
  func.argtypes=[ctypes.c_double]
except (OSError,AttributeError):
 J0=lambda x:bessel_series(0,x)
 J1=lambda x:bessel_series(1,x)
def root(f,a,b):
 fa=f(a)
 if fa==0:return a
 assert fa*f(b)<=0,(a,b)
 for _ in range(55):
  x=(a+b)/2
  fx=f(x)
  if fx==0:return x
  if fa*fx<=0:b=x
  else:a=x;fa=fx
 return (a+b)/2
@lru_cache(None)
def series(g,bi,n=20):
 assert bi>0 and g in (1,2,3)
 def f(b):
  if g==1:return b*m.sin(b)-bi*m.cos(b)
  if g==2:return b*J1(b)-bi*J0(b)
  return (1-bi)*m.sin(b)-b*m.cos(b)
 if g==1:
  roots=[root(f,j*m.pi,(j+.5)*m.pi) for j in range(n)]
 else:
  roots=[];x=1.e-7
  while len(roots)<n:
   if f(x)*f(x+.1)<0:roots.append(root(f,x,x+.1))
   x+=.1
   if x>(n+1)*m.pi:raise ValueError((g,bi,n))
 out=[]
 for b in roots:
  if g==1:
   C=4*m.sin(b)/(2*b+m.sin(2*b));W=m.sin(b)/b
  elif g==2:
   C=2*J1(b)/(b*(J0(b)**2+J1(b)**2));W=2*J1(b)/b
  else:
   H=m.sin(b)-b*m.cos(b)
   C=4*H/(2*b-m.sin(2*b));W=3*H/b**3
  assert abs(f(b))<1e-10
  out.append((b,C,W))
 return out
def shape(g,v):
 if g==1:return m.cos(v)
 if g==2:return J0(v)
 return m.sin(v)/v if v else 1.
def value(g,bi,fo,x=0,n=20):
 return sum(C*m.exp(-b*b*fo)*(W if x=='mean' else shape(g,b*x)) for b,C,W in series(g,bi,n))
def triple(g,bi,fo,n=20):return [value(g,bi,fo,x,n) for x in [0,1,'mean']]
def export(name,rows):
 with (A/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as file:csv.writer(file).writerows(rows)
def run_finite_volume(M,step,bi=1):
 """半平板，表面和中心各为半格。隐式欧拉，三对角前消元只用几何和时间步。"""
 F=step*M*M
 lo=[0]+[-F]*(M-1)+[-2*F]
 diag=[1+2*F]*M+[1+2*F*(1+bi/M)]
 up=[-2*F]+[-F]*(M-1)+[0]
 inv=[1/diag[0]];cp=[up[0]*inv[0]]
 for i in range(1,M+1):
  inv.append(1/(diag[i]-lo[i]*cp[i-1]));cp.append(up[i]*inv[i])
 u=[1.]*(M+1);heat=0.;out=[]
 for fo in [.05,.20,.50]:
  begin=0 if not out else round(out[-1][2]/step)
  for _ in range(begin,round(fo/step)):
   u[0]*=inv[0]
   for i in range(1,M+1):u[i]=(u[i]-lo[i]*u[i-1])*inv[i]
   for i in range(M-1,-1,-1):u[i]-=cp[i]*u[i+1]
   heat+=bi*step*u[M]
  mean=(sum(u)-.5*(u[0]+u[M]))/M
  vals=[u[0],u[M],mean];exact=triple(1,bi,fo)
  errors=[abs(v-e) for v,e in zip(vals,exact)]
  out.append([M,step,fo]+vals+errors+[abs(1-mean-heat)])
  assert out[-1][-1]<1e-8, out[-1]
  assert max(errors)<4.e-5, out[-1]
 return out
def check_roots():
 for x in [0,.25,1,2.5,4.2,25,61]:
  for j,fn in enumerate((J0,J1)):assert abs(fn(x)-bessel_series(j,x))<4e-14
 roots=[['维数','几何','Bi','序号','β','系数C','表面形状因子','平均因子W']]
 values=[['几何','Bi','Fo','项数','中心比','表面比','均温比','放热比']]
 curves=[['X','Fo=0.05','Fo=0.20','Fo=0.50']]
 for g,name in enumerate(['平壁','长圆柱','球'],1):
  for bi in [.05,.1,.5,.75,m.pi/4,.8,1,1.2,1.5,2,5,10]:
   for j,(b,C,W) in enumerate(series(g,bi),1):
    roots.append([g,name,bi,j,b,C,shape(g,b),W])
   for fo in [.05,.20,.21,.25,.5,1,2]:
    for n in [1,2,20]:
     center,surface,mean=triple(g,bi,fo,n)
     values.append([name,bi,fo,n,center,surface,mean,1-mean])
     if n==20:
      assert 1>=center>=mean>=surface>=0
      slope=sum(C*W*b*b*m.exp(-b*b*fo) for b,C,W in series(g,bi))
      assert abs(slope-g*bi*surface)<2e-12,(g,bi,fo)
  for b,C,W in series(g,1,3):
   N=4000
   x=[i/N for i in range(N+1)]
   def integ(order):
    return sum((1 if i in [0,N] else (4 if i%2 else 2))*v**(g-1)*shape(g,b*v)**order for i,v in enumerate(x))/(3*N)
   assert abs(C-integ(1)/integ(2))<1e-10
   assert abs(W-g*integ(1))<1e-10
 for j in range(101):curves.append([j/100]+[value(1,1,f,j/100) for f in [.05,.20,.5]])
 export('三几何特征根',roots);export('三几何级数与能量',values);export('三时刻温度剖面',curves)
 print('三种几何、12 组 Bi、7 个 Fo、1/2/20 项结果。前三模态独立 Simpson 投影及 dū/dFo 守恒校核通过。')
 for j in [1,2,3]:
  print(j,series(j,1,3))
  for f in [.05,.20,.21,.25,.50]:
   print(j,f,*[[round(z,8) for z in triple(j,1,f,k)] for k in (1,20)])
def run():
 check_roots()
 rows=[['半厚网格数','ΔFo','Fo','中心','表面','均温','中心绝对差','表面绝对差','均温绝对差','积分能量残差']]
 for M,step in [(200,1e-5),(400,2.5e-6)]:
  vals=run_finite_volume(M,step);rows.extend(vals)
  for r in vals:print('隐式控制体',r,flush=True)
 export('中心温度独立网格校核',rows)
if __name__=='__main__':run()
