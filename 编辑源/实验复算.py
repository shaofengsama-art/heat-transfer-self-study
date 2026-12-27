"""对课文、示教工况和计算视频独立代入。标准库，读取 MAT­LAB 导出和纸本表格。
避免将同一求解器的加密误差误写成实测误差。"""
from pathlib import Path
from math import *
import csv,json,re,subprocess,sys
from 非稳态复算 import series,triple,value
from 实验图 import films,specs
from 实验对照 import captions,readings
S=Path(__file__).resolve().parent;B=S.parent;A=B/'核验';M=S/'物理图版'
def read(k):return json.loads((M/'工况'/(k+'.json')).read_text())
def put(f,header,rows):
 with (A/(f+'.csv')).open('w',newline='',encoding='utf-8-sig') as fp:
  writer=csv.writer(fp);writer.writerow(header);writer.writerows(rows)
records=[]
def test(name,a,b,tol=1.e-9):
 err=abs(a-b);records.append([name,a,b,err,tol,'通过' if err<=tol else '偏差'])
def tabnum(key):
 line=next(t for t in (S/('0'+key[0]+'.txt')).read_text().splitlines() if t.startswith('%表 '+key+'　'))
 return [r.split('~') for r in line.split('|')[2:]]
def compare_row(tag,row,numbers):
 assert len(row)==len(numbers),(tag,row,numbers)
 for j,(x,y) in enumerate(zip(row,numbers),1):
  if x=='—' or y is None:continue
  n=len(x.split('.')[1]) if '.' in x else 0
  test(tag+' 列'+str(j),y,float(x),0.50001*10**-n)
def bysec(label,f,reference,tol):
 test(label,f,reference,tol)
def solve(f,l,r):
 a=f(l)
 assert a*f(r)<0
 for _ in range(72):
  x=(l+r)/2
  if f(x)*a<0:r=x
  else:l=x
 return (l+r)/2
oven=read('oven')
for t,row in enumerate(oven['T']):
 for j in range(2):test(f'0.2 温度梯度 {t} min 区间{j+1} K/m',(row[j+1]-row[j])/.01,oven['grad'][t][j])
 if t<2:
  for j in range(3):test(f'0.2 时间变化率 {t} min 位置{j+1} K/s',(oven['T'][t+1][j]-row[j])/60,oven['rate'][t][j])
test('0.2 变号净功率积分 J',120*60+(120-60)*120/2,10800)
test('0.2 单独向外 J',.5*40*60,1200)
d=read('cup')
for l,T,E in zip(d['loss'],d['final'],d['stored']):
 test(f'0.3 漏热 {l} W 末温 °C',20+(90-l)*120/(4200*.2+60),T)
 test(f'0.3 漏热 {l} W 储能 J',(T-20)*900,E)
test('0.3 稳流热水功率 W',.02*4200*25+80,2180)
test('0.4 泵功率 W',25000*12e-3/60/.5,10)
test('0.4 风道出口速度 m/s',1.2*.02*2/.01,4.8)
test('0.5 双曲函数 m⁻¹',-2*sinh(1),-2.35,.005)
test('0.5 割线斜率 m⁻¹',(cosh(.98)-cosh(1))/.01,-2.32,.005)
d=read('touch')
for i,t in enumerate(d['sample']):
 for j,v in enumerate([20000,400]):test(f'1.1 接触 {t} °C 热渗透率{v}',(33*1200+t*v)/(1200+v),d['interface'][i][j])
d=read('vacuum');sigma=5.670374419e-8
for i,h in enumerate([6,0,6]):
 P=.5*(h*(320-[300,300,330][i])+.8*sigma*(320**4-300**4))
 test(f'1.2 气体工况{i+1} 所需功率 W',P,d['required'][i])
w=read('wall')
for j,h in enumerate(w['h']):
 inside,hot,cold,outside=w['temps'][j]
 for part,q in enumerate([10*(inside-hot),.8*(hot-cold)/.2,h*(cold-outside)],1):test(f'1.3 外侧h={h} 段{part} W/m²',q,w['q'][j])
 test(f'1.3 外侧h={h} 总功率 W',w['power'][j],8*w['q'][j])
test('1.3 外表面 °C',4+(16-4)/(.25+.05)/20,6)
test('1.3 保温层后 W/m²',20/1.4,w['insQ'])
test('1.4 热阻预算极限 W',(83-41)/3.8,11.05,.005)
test('1.5 留出点偏差 W/m²',100+(170-100)/2-150,-15)
test('1.6 初期储能 kJ',38880*2*(1-exp(-600/1296))/1000,28.8,.05)
test('1.6 30 min 温升 K',2*(1-exp(-1800/1296)),1.50,.005)
test('1.7 h 标准不确定度 W/(m²·K)',hypot(4/20,200*.6/400),.361,.001)
test('2.1 梯度模 K/m',hypot(3,-4),5)
test('2.3 球壳 K/W',(1/.05-1/.10)/(4*pi*.04),19.89,.005)
z=read('wire')
def wire_power(mm):
 radius=mm/1000
 return 60*2*pi/(log(radius/.002)/.06+1/(15*radius))
for i,r in enumerate(z['radius']):test(f'2.3 芯线外半径 {r} mm 的 W/m',wire_power(r),z['q'][i])
test('2.3 临界外半径 mm',1000*.06/15,z['rCrit'])
test('2.3 回到裸线 W/m 的非零包层 mm',solve(lambda x:wire_power(x)-wire_power(2),4.,18.)-2,z['rEqual']-2,1.e-8)
f=read('fin');m=sqrt(40*.104/(200*.0001))
exactfin=lambda x:25+50*cosh(m*(.05-x))/cosh(m*.05)
test('2.4 轴向 201 点最大误差 K',max(abs(t-exactfin(x/1000)) for x,t in zip(f['mm'],f['curve'])),0,1.e-5)
eta=tanh(.05*m)/(.05*m)
test('2.4 肋片效率',eta,f['eta'])
# 对单片的空间误差先按网格加密检查。N 等长时离散解的形状指数为 acosh(1+(m dx)²/2)。
def discrete_fin(N):
 dx=.05/N;gamma=acosh(1+(m*dx)**2/2)
 return .02/dx*50*(1-cosh((N-1)*gamma)/cosh(N*gamma))+.5*40*.104*dx*50
one=eta*40*.104*.05*50
test('2.4 离散闭式单片功率 W',discrete_fin(200),f['heat'],5e-9)
test('2.4 单片空间误差减小倍数',(discrete_fin(100)-one)/(discrete_fin(200)-one),4,.001)
for n,p in zip(f['count'],f['power']):
 exact=40*50*(.01-.0001*n)+n*one
 test('2.4 装 '+str(n)+' 片时总功率 W',exact,p,1.e-9+n*1.2e-5)
 test('2.4 装 '+str(n)+' 片时显示功率 W',round(exact,2),round(p,2))
test('2.4 肋端温度 °C',exactfin(.05),64.32,.005)
test('2.5 均匀发热板两侧 W/m²',2*2e5*.005,2000)
peak=.01+2*20/(1.e6*.02)
test('2.5 非对称发热板峰值 °C',20+20*peak/.02+1.e6/(2*2)*peak*(.02-peak),56)
d=read('square')
for x,y,temp in zip(d['cx'],d['cy'],d['T']):
 test(f'2.6 方板坐标({x},{y}) 网格对解析 °C',temp,20+50*sin(pi*x)*sinh(pi*y)/sinh(pi),.0015)
test('2.6 埋管散热 W',1.2*2*pi*10*30/log(40),613,.5)
test('2.6 加深后散热 W',1.2*2*pi*10*30/log(80),516,.5)
d=read('bath')
test('3.1 400/200 格板心差 K',d['deltaGrid'],0,.00003)
test('3.1 MATLAB 归一化能量差',d['energyCheck'],0,3.e-11)
for t in [20,80,200,400]:
 idx=d['t'].index(t);s=t/400;ctr,face,ave=triple(1,1,s)
 for k,u in [('core',ctr),('skin',face),('mean',ave)]:
  test(f'3.1 {t} 秒 {k} °C',20+80*u,d[k][idx],.00020)
 test(f'3.1 {t} 秒 剖面41点最大偏差 K',max(abs(20+80*value(1,1,s,x/20)-y) for x,y in zip(d['xmm'],d['field'][idx])),0,.00020)
 test(f'3.1 {t} 秒 每平方米累计显热 kJ',80*(100-d['mean'][idx]),d['outkJ'][idx],3.e-7)
test('3.2 探头等待时间 s',12*log(60)/log(4),35.44,.005)
root,cf,W=series(1,1,1)[0]
for j,label,k in [(0,'表面','skin'),(1,'体均','mean'),(2,'板心','core')]:
 i={'core':0,'skin':1,'mean':2}[k]
 t=solve(lambda t:triple(1,1,t/400)[i]-.625,32,400)
 tp=400*log(cf*[1,cos(root),W][i]/.625)/root**2
 crossings=next(a for a,T in enumerate(d[k]) if T<=70)
 u=crossings-1;fraction=(d[k][u]-70)/(d[k][u]-d[k][u+1])
 t400=d['t'][u]+fraction*(d['t'][u+1]-d['t'][u])
 test('3.3 '+label+'达标秒数 级数与网格',t,t400,.005)
 compare_row('3.3-E '+label,tabnum('3.3-E')[j][1:],[tp,t400,d['core'][u]*(1-fraction)+d['core'][u+1]*fraction])
root2,c2,W2=series(1,2,1)[0]
test('3.3 中心线算图',c2*exp(-root2**2*.50),.65993,.000005)
test('3.3 位置线算图',cos(root2/2),.85851,.000005)
test('3.3 放热线算图',1-W2*c2*exp(-root2**2*.5),.46043,.000006)
test('3.4 恒壁温表面 W/m²',2*80/sqrt(pi*1.e-6*100),9027,.5)
test('3.4 恒热流深 10 mm 的温升 K',500*(.02*exp(-.25)/sqrt(pi)-.01*erfc(.5)),1.996,.0005)
test('3.4 第三类表温 °C',20+80*(1-exp(1)*erfc(1)),65.79,.005)
test('3.4 反推热渗透率',2000/(sqrt(pi)*.5642),2000,.1)
p,r=triple(1,1,.50,1),triple(2,1,.50,1)
for row,(i,j) in zip(tabnum('3.5-A'),[(0,0),(1,0),(0,1),(1,1)]):
 ur,uz=r[i],p[j]
 compare_row('3.5-A '+row[0],row[1:],[ur,uz,ur*uz,20+80*ur*uz])
u=triple(1,1,.50)[2]*triple(2,1,.50)[2]
test('3.5 圆柱累计放热 J',2.e6*pi*.02**2*.04*80*(1-u),5591.8,.05)

d=read('rod')
def steady(x):return 80-60*x/.12+40000*x*(.12-x)/24
for j,t in enumerate(d['T']):test('4.1 发热棒节点'+str(j)+' °C',steady(j*.03),t)
test('4.1 左输入 W',12*.01*(500-40000*.12/24),d['leftIn'])
test('4.1 右输出 W',12*.01*(500+40000*.12/24),d['rightOut'])
test('4.2 接触热阻传热功率 W',.020*30/(.005/.50+.003+.005/2.5),40)
test('4.3 凸角 °C',(.01*60+.01*40+.01*20)/.03,40)
jac=gs=[80,65,50,35,20];flags=[]
for j in range(11):
 rows=[r for r in tabnum('4.3-A') if r[0]==str(j)]
 if rows:compare_row(f'4.3-A 第{j}轮',rows[0][1:],[jac[2],*gs[1:-1]])
 old=gs.copy();gs=gs.copy()
 jac=[80]+[(jac[k-1]+jac[k+1]+3)/2 for k in [1,2,3]]+[20]
 for k in range(1,4):gs[k]=(gs[k-1]+gs[k+1]+3)/2
 res=[4*(gs[k-1]-2*gs[k]+gs[k+1])+12 for k in range(1,4)]
 delta=max(abs(x-y) for x,y in zip(old,gs))
 if max(map(abs,res))<.05 and delta<.01:flags.append(j+1)
 if j==0:
  for i,q in enumerate(res):test('4.3 首轮赛德尔残差 '+str(i+1)+' W',q,[9,10.5,0][i])
 if j==9:
  test('4.3 第十轮最大改变量 K',delta,.00732,.000005)
  test('4.3 第十轮最大残差 W',max(map(abs,res)),.02930,.000005)
test('4.3 首次双条件满足',flags[0],10)
v=[80.,65.,50.,35.,20.]
for j in range(41):
 for row in tabnum('4.4-A'):
  if row[0]==str(j):compare_row('4.4-A 步'+row[0],row[1:],[45*j,*v[1:-1]])
 test('4.4 显式守恒推进步'+str(j),max(abs(a-b) for a,b in zip(v,d['steps'][j])),0,2.e-11)
 v=[80]+[v[i]+45*(4*(v[i+1]-2*v[i]+v[i-1])+12)/720 for i in range(1,4)]+[20]
test('4.4 一维对流端点 °C',.4*40+.4*60+.2*10,42)
test('4.4 梯形格式越界 °C',100*(1-1.5)/(1+1.5),-20)
test('4.5 对流角点步长上限 s',10/5,2)
for row in tabnum('4.5-B'):
 j=int(row[0]);compare_row('4.5-B '+row[0],row[1:],[100*(1-.5/j)**j,100/(1+.5/j)**j,100*exp(-.5)])
last=None
for row in tabnum('4.5-C'):
 j=int(row[0]);t=100*exp(-.2*j*j*(1-cos(pi/j)));err=t-100*exp(-pi*pi/10)
 compare_row('4.5-C '+row[0],row[1:],[t,err,last/err if last else None]);last=err
numbers=list(csv.DictReader((A/'中心温度独立网格校核.csv').open(encoding='utf-8-sig')))
for row in tabnum('4.5-D'):
 fo=float(row[0]);vals=[float(r['中心']) for r in numbers if float(r['Fo'])==fo]
 compare_row('4.5-D '+row[0],row[1:],[triple(1,1,fo,1)[0],triple(1,1,fo)[0],*vals])
# 以外缘过余温度为 1，从绝热外缘向内作四阶 Runge–Kutta 积分，不用贝塞尔公式或 MATLAB 差分矩阵。
def ring():
 n=4096;dx=-.020/n
 def f(r,y,z):return z,500*y-z/r
 x,y,z=.030,1.,0.
 for j in range(n):
  A,B=f(x,y,z);C,D=f(x+dx/2,y+dx*A/2,z+dx*B/2)
  E,F=f(x+dx/2,y+dx*C/2,z+dx*D/2);G,H=f(x+dx,y+dx*E,z+dx*F)
  y+=dx/6*(A+2*C+2*E+G);z+=dx/6*(B+2*D+2*F+H);x+=dx
 return 20+60/y,-200*2*pi*.010*.001*60*z/y
d=read('annular');tip,Q=ring()
test('4.6 环肋外缘 °C',tip,d['tipRef'],2e-9)
test('4.6 环肋功率 W',Q,d['ref'],2e-9)
test('4.6 加密环肋功率 W',Q,d['power'][-1],4.e-5)
for row in tabnum('4.6-B'):
 j=d['N'].index(int(row[0]));compare_row('4.6-B '+row[0],row[1:],[d[k][j] for k in ['tip','power','eta']])
test('4.6 四段格能量闭合 W',sum(h*(t-20) for h,t in zip(d['H'],d['T'])),d['power'][1])
test('4.6 孪生的预测 °C',40-10*exp(-.6),34.51,.005)
test('4.6 过一次状态修正后 °C',40-5*exp(-.6),37.26,.005)
test('4.2 极坐标控制体平衡 W',(70-145/3)*5/6+(30-145/3)*7/6+2*(50-145/3),0,1e-10)
test('4.2 轴线温升率 K/s',4*2e-6*(70-80)/.02**2,-.2)
test('4.2 显式轴心极限 s',.01**2/(4*1e-6),25.)
test('3.5 轴向缩短后中心 °C',20+80*.548661*1.07013*exp(-.65327119**2*2),40.01,.006)
put('模型与算例交叉核算',['知识点及单位','复算','对照','绝对差','容差','结果'],records)
bad=[r for r in records if r[-1]!='通过']
print('模型、纸本表格及极限检查',len(records),'偏差项',bad)
assert not bad

