"""附录 B 的可选离线源重算，不属于日常构建依赖。
编辑环境版本 CoolProp 8.1.0、iapws 1.5.5、SciPy。运行 python 物性取数.py 核对随书数据。
--update 才会更新本地 CSV。压力 Pa、温度 °C、其余 SI。0 °C 行仅为液汽共存线极短延拓。
"""
import sys, csv, math
from pathlib import Path
from CoolProp.CoolProp import PropsSI
import CoolProp
from iapws import IAPWS95
from scipy.special import j0,j1
from scipy.optimize import brentq
from scipy.integrate import quad
S=Path(__file__).resolve().parent
max_dev={}
def compare(k,v,w,lim):
 err=abs(v/w-1) if w!=0 else abs(v)
 assert err<=lim,(k,v,w,err,lim)
 max_dev[k]=max(max_dev.get(k,0),err)
def emit(name,header,rows):
 p=S/'追溯'/(name+'.csv')
 if '--update' in sys.argv:
  with p.open('w',encoding='utf-8',newline='') as f:
   out=csv.writer(f);out.writerow(header.split())
   for row in rows:out.writerow([format(x,'.14g') for x in row])
 with p.open() as f:
  src=list(csv.reader(f))
  assert src.pop(0)==header.split() and len(src)==len(rows)
  for a,b in zip(src,rows):
   assert len(a)==len(b)
   for j,v in enumerate(a):compare(name,float(v),b[j],1e-10)
print('CoolProp',CoolProp.__version__)
air=[]
for t in [0,20,40,60,80,100,150,200,300,400]:
 f=lambda name:PropsSI(name,'T',t+273.15,'P',101325.,'Air')
 d,c,k,mu,pr=[f(code) for code in ['D','C','L','V','Prandtl']]
 compare('干空气 Pr',pr,c*mu/k,1e-10)
 air.append((t,d,c,k,mu,pr))
emit('常压干空气','t rho cp k mu Pr',air)
water=[]
for t in [0,20,40,60,80,100]:
 T=t+273.15
 f=lambda code,q:PropsSI(code,'T',T,'Q',q,'Water')
 a,b=[[f(n,x) for n in ['P','D','C','L','V','H']] for x in [0.,1.]]
 # 三相点以下 0.01 K 的端点使用 CoolProp 液汽线延拓，另比较三相点两侧连续性。
 for x,y in enumerate([a,b]):
  ref=IAPWS95(T=max(273.16,T),x=x)
  for j,(v,w) in enumerate(zip(y[:5],[ref.P*1e6,ref.rho,ref.cp*1000,ref.k,ref.mu])):
   compare('三相点邻值' if t==0 else '水汽两库',v,w,.001 if t==0 else 5e-9)
  if x:compare('潜热邻值' if t==0 else '相变焓差',b[-1]-a[-1],(ref.h-IAPWS95(T=max(T,273.16),x=0).h)*1e3,.00002 if t==0 else 5e-9)
 z=1-T/647.096
 sigma=.2358*z**1.256*(1-.625*z)
 if t:compare('表面张力 IAPWS',sigma,ref.sigma,1e-10)
 compare('表面张力不同拟合',f('surface_tension',0),sigma,.002)
 water.append((t,*a[:5],b[-1]-a[-1],sigma,*b[1:5]))
emit('液汽共存','t p rho cp k mu hfg sigma rhoG cpG kG muG',water)
maths=[]
C2=6.62607015e-34*299792458/1.380649e-23*1e6
for eta,u in [(0,1000),(.25,1500),(.4,2000),(.5,2400),(.6,2500),(.75,3000),(1,3500),(1.25,3600),(1.5,3900),(2,4000),(2.5,5850),(3,6000), (3.5,7800),(4,8000)]:
 z=C2/u
 f=quad(lambda x:x**3/math.expm1(x),z,80,epsabs=1e-14)[0]*15/math.pi**4
 maths.append((eta,math.erf(eta),u,f))
emit('函数与辐射','eta erf u f',maths)
roots=[]
for bi in [.01,.05,.1,.2,.5,.8,1,2,5,10,100]:
 roots.append([bi,brentq(lambda x:x*math.tan(x)-bi,0,math.pi/2-1e-6),brentq(lambda x:x*j1(x)/j0(x)-bi,0,2.40482),brentq(lambda x:1-x/math.tan(x)-bi,1e-8,math.pi-1e-6)])
emit('三几何首根','Bi plate cylinder sphere',roots)
for k,v in max_dev.items():print(k,'最大相对差',format(v,'.4g'))
