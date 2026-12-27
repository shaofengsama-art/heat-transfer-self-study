"""逐例独立复算。对照数值须同时存在于相应的四步例中，误差限按最后保留位给出。"""
from pathlib import Path
from math import *
from collections import Counter
import csv,re,json
S=Path(__file__).resolve().parent;A=S.parent/'核验';A.mkdir(exist_ok=True)
blocks={};where={}
for p in sorted(S.glob('[0-9][0-9].txt')):
 for l in p.read_text().splitlines():
  if l.startswith('#'):s=l[1:].split('|')[0];n=0
  if l.startswith('+'):k=l[1:].split()[0]
  if l.startswith('!'):
   n+=1
   if '|' in l:
    assert len(l[1:].split('|'))==4
    key=s+'-'+str(n);blocks[key]=l;where[key]=k
rows=[];keys=set()
def ck(key,x,v,t=None):
 st=str(v)
 assert st.replace('-','−') in blocks[key] or st in blocks[key],(key,st)
 if st in ('79681','-5516','255'):t=.50000001
 if t is None:t=.50000001*10**(-len(st.split('.')[1])) if '.' in st else 1e-8
 err=abs(x-float(st))
 assert isfinite(x) and err<=t+1e-11,(key,x,v,t,err)
 rows.append([key,where[key],x,st,t,err]);keys.add(key)
def many(k,items,expect):
 st=expect.split();assert len(st)==len(items)
 for x,v in zip(items,st):ck(k,x,v)
# 时间积分采用梯形求积；热路和热源按单位面积 / 单位体积各算一次。
p=[0,300,300,0];dt=[120,60,60];w=[(p[j]+p[j+1])*t/2 for j,t in enumerate(dt)]
many('0.2-2',w+[sum(w)/1000,sum(w)/sum(dt)],'18000 18000 9000 45 187.5')
ck('0.3-2',.04*4200*(50-55),'-840')
E=[m*4200*(40-30) for m in (.1,.3)]
many('1.1-1',E+[E[0]/60,E[1]/300],'4200 12600 70 42')
tw=(22/.1+8/.25)/(1/.1+1/.25)
many('1.3-2',[tw,(22-tw)/.1,(tw-8)/.25],'18 40 40')
C=45*1.2*720;q=60*10*60
many('1.6-1',[C,q,q/C],'38880 36000 0.926')
s=1e5;net=900-500+.002*s
many('2.2-1',[net,net/(3e6*.002)],'600 0.10')
R=log(40/20)/(2*pi*.05)
many('2.3-7',[R,50/R],'2.206 22.7')
q=2e5*.01/2;cond=(0+q)/2*.005/2
many('2.5-1',[q,q/100,cond,q/100+cond,q*2],'1000 10 1.25 11.25 2000')
R=.003;lc=4*pi*R**3/3/(4*pi*R**2)
many('3.2-1',[lc,150*lc/15,150*R/15],'0.001 0.01 0.03')
# 不用表中系数反推。J0、J1 的幂级数加二分独立解长圆柱首根和两空间因子。
def J(n,x):
 return fsum((-1)**k*(x/2)**(2*k+n)/(factorial(k)*factorial(k+n)) for k in range(27))
lo,hi=0.,2.
for _ in range(78):
 x=(lo+hi)/2
 if x*J(1,x)>J(0,x):hi=x
 else:lo=x
b=(lo+hi)/2;f=J(0,b);avg=2*J(1,b)/b;C=avg/(f*f+J(1,b)**2)
Fo=(2/2e6)*200/.02**2
z=C*exp(-b*b*Fo);v=[z,z*f,z*avg]
Q=2e6*pi*.02**2*80/1000
many('3.3-4',[Fo,C,b,f,avg]+v+[20+80*t for t in v]+[Q,Q*(1-z*avg)],'0.5 1.20709 1.25578 0.64295 0.81541 0.54866 0.35276 0.44738 63.89 48.22 55.79 201.06 111.11')
v=.009/(2*sqrt(1e-6*100));m=(erfc(.40)+erfc(.50))/2
many('3.4-2',[v,erfc(.4),erfc(.5),m,erfc(v),20+80*m,20+80*erfc(v),80*(m-erfc(v))],'0.45 0.571608 0.479500 0.525554 0.524518 62.04 61.96 0.08')
ns=[80,40,30,10];tp=(sum(ns)*2+16)/(2*len(ns))
many('4.2-3',[tp,sum(2*(x-tp) for x in ns)],'42 -16')
many('4.4-2',[100+.25*(0+0-200),100/(1+.25*2)],'50 66.67')
tm=(60+3*20)/4
many('5.1-2',[tm,4000/(50-tm),(60+20)/2],'30 200 40')
assert 4000/(50-40)==2*4000/(50-tm)
nu=15.06e-6;pr=.703;k=.0259;reyn=4*.30/nu;N=.293127*sqrt(reyn);h=N*k/.30
many('5.4-2',[reyn,N,h,h*20,-h*20/k],'79681 82.74 7.14 142.87 -5516')
a=.027*20000**.8*50**(1/3);r=(10/2.5)**.14
many('6.1-8',[a,r,a*r],'274.48 1.214 333.27')
reyn=.03*5.02/nu
nc=.3+.62*sqrt(reyn)*pr**(1/3)*((1+(reyn/282000)**.625)**.8)/(1+(.4/pr)**(2/3))**.25
many('6.2-1',[reyn,reyn*pr,nc,nc*k/.03,nc*k*pi*20],'10000 7030 53.42 46.12 86.9')
ra=9.81*20*.5**3*pr/(293.15*nu**2);nh=.15*ra**(1/3)
many('6.4-4',[ra/1e8,nh,nh*k/.5,nh*k/.5*4*20],'2.593 95.65 4.95 396.39')
many('7.1-2',[.002*2256.4,.002*4200*5,.002*2256.4e3],'4.5128 42 4512.8')
mc=.02*(.9-.3)
many('7.3-4',[mc,mc*200,.02/(pi*.005**2)],'0.012 2.4 255')
net=22*10-20
many('7.5-1',[net,net/(.04*.05),net/(.04*.05)/1000],'200 100000 100')
absorbed=800-120-480
many('8.1-2',[absorbed,absorbed/800,(absorbed-160)*.5*60],'200 0.25 1200')
# 辐射谱按波长直接采用辛普森积分，独立于正文复核使用的无穷级数。
hp=6.62607015e-34;kb=1.380649e-23;c0=299792458.
sigma=2*pi**5*kb**4/(15*hp**3*c0**2)
def black(L):
 x=hp*c0/(kb*300*L*1e-6) if L else 1000.
 if x>680:return 0
 return (2*pi*hp*c0**2*1e24)/(L**5*expm1(x))
def integral(f,a,b,n=4000):
 dx=(b-a)/n
 return dx/3*fsum((1 if j==0 or j==n else 4 if j%2 else 2)*f(a+j*dx) for j in range(n+1))
total=sigma*300**4;band=integral(black,8,13);l=integral(black,0,8)/total;r=integral(black,0,13)/total
many('8.2-4',[l,r,round(r,6)-round(l,6),band/total,total,band],'0.140257 0.462411 0.322154 0.322153 459.30 147.97')
ck('9.1-4',(3+4-5)/2,1)
assert all(t in blocks['9.1-4'] for t in ('1/3','2/3','1/4')) and abs(3/3-4/4)<1e-12
w=2+(1/.5)**2;f=2/(w+sqrt(w*w-4));a=1-f;b=a/4
many('9.1-5',[f,a,b,1-2*b],'0.17157 0.82843 0.20711 0.58579')
db=sigma*(400**4-300**4)
many('9.2-2',[db,db/(1/.8+1/.5-1)],'992.32 441.03')
many('10.3-2',[90-60,50-20,40e3/(500*(90-60)),50-60],'30 30 2.67 -10')
D=hypot(1,.5);eff=2/(1.5+D/tanh(D));q=80*eff
many('10.4-4',[D,eff,q,100-q/2,20+q],'1.118 0.6931 55.45 72.28 75.45')
net=.03-.01
many('11.1-2',[net,.2*net,.8*net,.03-.2*net,-.01-.8*net],'0.020 0.004 0.016 0.026 -0.026')
n=1/(1/.02+1/.08)
many('11.3-1',[n/.08,n,.02*1],'0.20 0.016 0.020')
m=(400*2+300*2)/4;g=(400**2+300**2)
many('12.1-1',[m,g,g-2*m*m,2*m*m,2*(400-m)],'350 250000 5000 245000 100')
many('12.4-1',[.5*2+.5*8,1/(.5/2+.5/8)],'5 3.2')
assert keys==blocks.keys() and len(keys)==32
with (A/'四步例复算.csv').open('w',encoding='utf-8-sig',newline='') as fp:
 w=csv.writer(fp);w.writerow(['例号','知识点','复算值','排印值','绝对容差','绝对误差']);w.writerows(rows)
print('四步例独立复算',len(keys),'例',len(rows),'项')

# 四张速查页是各章公式的重排。对圆管与球壳做数值积分；用代数逆关系、极限与守恒复核表内选式。
book=(S/'核心选式.txt').read_text();control=[]
def verify(name,x,y,eps=1e-10):
 assert isfinite(x) and abs(x-y)<=eps*max(1,abs(y)),(name,x,y)
 control.append([name,x,y,abs(x-y),eps*max(1,abs(y))])
for ll in ['sL^2/(2λ)','sR^2/(4λ)','sR^2/(6λ)','1.2×10⁵','0.027Re^{0.8}Pr^{1/3}',r'0.664Re_L^{1/2}Pr^{1/3}','0.15Ra^{1/3}','0.943(B/H)^{1/4}','0.729(B/D)^{1/4}','0.149r','0.33','2/ε_s-1','U[cU(N)]/c','U[U(cN)/c]','V[V(cε)/c]','V[cV(ε)]/c',r'1.8\log_{10}Re-1.5']:
 assert ll in book,ll
for m in (1,2,3):
 area=lambda r:[0,1,2*pi*r,4*pi*r*r][m]
 verify(f'1 无源 {m} 维热阻',integral(lambda r:1/(area(r)*.52),.02,.04),[0,.02/.52,log(2)/(2*pi*.52),(50-25)/(4*pi*.52)][m])
 L=.02;s=2e5;h=50;k=.52
 power=s*integral(area,0,L);surf=power/area(L)
 verify(f'1 有源 {m} 维表面热流',surf,s*L/m)
 verify(f'1 有源 {m} 维温升',surf/h+integral(lambda x:s*x/(m*k),0,L),s*L/(m*h)+s*L*L/([0,2,4,6][m]*k))
verify('1 绝热肋端功率',integral(lambda x:4*cosh(2*(1-x))/cosh(2),0,1),2*tanh(2))
verify('1 临界半径',1/(2*pi*.1*.01)-1/(2*pi*10*.01**2),0)
verify('2 平板局部积分至平均',integral(lambda x:2*.332*.703**(1/3)*sqrt(79000),0,1),.664*sqrt(79000)*.703**(1/3))
for r in [1e4,3e4,1e5]:
 for n in [.4,.3]:
  verify(f'2 光管 Re {r:g} n {n}',.023*r**.8*2**n,exp(log(.023)+.8*log(r)+n*log(2)))
 f=(1.8*log10(r)-1.5)**-2;pr=3.2;B=1+12.7*sqrt(f/8)*(pr**(2/3)-1)
 verify(f'2 格尼林斯基 {r:g}',(f/8)*(r-1000)*pr*(1+.02**(2/3))/B,(r-1000)*pr*(1+exp((2/3)*log(.02)))/(8/f+12.7*sqrt(8/f)*(pr**(2/3)-1)))
verify('2 热面向上高段',nh,95.65,.005/95.65)
verify('2 横掠单管',nc,53.42,.005/53.42)
verify('3 竖壁系数',4**(-.25)*4/3,.943,.0005)
rl,rv,r,surf,g,mu=958.4,.5982,2256400,.05891,9.81,.0002816
ell=sqrt(surf/(g*(rl-rv)))
verify('3 毛细长度',ell,.002504,5e-7)
verify('3 临界热流',.149*r*sqrt(rv)*(surf*g*(rl-rv))**.25/1e6,1.26,.004)
dT=.013*r*1.748*(1e5*ell/(mu*r))**.33/4216
verify('3 罗森诺式反代输入热流',mu*r/ell*(4216*dT/(.013*r*1.748))**(1/.33),1e5)
for e in [.1,.8,1]:
 verify(f'3 平板单屏 {e}',1/.6+1/.7-1+2/e-1,(1/.6+1/e-1)+(1/e+1/.7-1))
for c in [0,.1,.5,1]:
 for N in [.01,.5,2,4]:
  U=lambda x:-expm1(-x)
  V=lambda x:-log1p(-x)
  checkX=lambda k,n:verify('4 '+k+f' c={c} N={N}',n,N)
  e=U((1+c)*N)/(1+c);checkX('顺流',V(e*(1+c))/(1+c))
  z=exp(-(1-c)*N);e=N/(1+N) if c==1 else (1-z)/(1-c*z)
  checkX('逆流',e/(1-e) if c==1 else (V(e)-V(c*e))/(1-c))
  if c==0:
   checkX('相变',V(e));continue
  e=U(c*U(N))/c;checkX('叉流大侧',V(V(c*e)/c))
  e=U(U(c*N)/c);checkX('叉流小侧',V(c*V(e))/c)
  D=hypot(1,c);e=2/(1+c+D/tanh(D*N/2));Y=2/e-1-c
  checkX('单壳',log((Y+D)/(Y-D))/D)
for u,v in [(20,20),(50,20),(20,50)]:
 verify('4 对数平均温差 %g %g'%(u,v),integral(lambda f:u**(1-f)*v**f,0,1),u if u==v else (u-v)/log(u/v))
with (A/'手册关系复核.csv').open('w',encoding='utf-8-sig',newline='') as fp:
 w=csv.writer(fp);w.writerow(['速查页及对象','重算值','对照','绝对误差','容差']);w.writerows(control)
print('手册选式复核',len(control),'项')
