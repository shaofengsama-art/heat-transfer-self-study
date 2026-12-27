"""自学版第5–8章独立复算。仅 Python 标准库，全部输入来自书内给定工况。
输出列中“对照”指示教案例约定值或另一路数值解，绝非实测。"""
from pathlib import Path
from math import *
import csv,json
S=Path(__file__).resolve().parent
D=S/'物理图版'/'工况'
Q=S.parent/'核验'
rows=[]
def use(name):return json.loads((D/(name+'.json')).read_text())
def check(key,calc,ref,atol=1e-8):
 err=abs(calc-ref)
 assert isfinite(calc) and err<=atol,(key,calc,ref,err,atol)
 rows.append([key,calc,ref,atol,err])
def save():
 Q.mkdir(exist_ok=True)
 with (Q/'第五至八章独立数值复算.csv').open('w',encoding='utf-8-sig',newline='') as fp:
  w=csv.writer(fp);w.writerow(['位置及验证项','独立计算值','对照','绝对差上限','绝对差']);w.writerows(rows)
 print('第五至八章复算',len(rows),'项通过')
def bisect(func,left,right,n=58):
 fl=func(left)
 assert fl*func(right)<=0
 for _ in range(n):
  mid=.5*(left+right)
  if func(mid)*fl>0:left=mid
  else:right=mid
 return .5*(left+right)
def simpson(func,a,b,n=2000):
 assert n%2==0
 step=(b-a)/n
 return step/3*(func(a)+func(b)+fsum((4 if i%2 else 2)*func(a+i*step) for i in range(1,n)))
# 不调用 MATLAB ODE45，也不使用其初值缩放。等步长 RK4 试射定 f''(0)。
def plate():
 d=use('windplate')
 def rk4(b,pr=.703,h=.01,n=1600,full=False):
  y=(0.,0.,b,0.,1.)
  def deriv(z):
   f,v,s,t,q=z
   return(v,s,-.5*f*s,q,-.5*pr*f*q)
  def comb(z,r,j):return tuple(x+j*u for x,u in zip(z,r))
  if full:out=[y]
  for i in range(n):
   a=deriv(y);k=deriv(comb(y,a,.5*h));l=deriv(comb(y,k,.5*h));m=deriv(comb(y,l,h))
   y=tuple(x+h*(z+2*(u+v)+w)/6 for x,z,u,v,w in zip(y,a,k,l,m))
   if full:out.append(y)
  return out if full else y[1]
 b=bisect(lambda x:rk4(x)-1,.30,.37,n=40)
 check('5.4 速度方程壁面曲率，两种方法',b,d['f2'],1e-9)
 for k,pr in enumerate((.703,1.,6.13,.01)):
  a=rk4(b,pr,.005,22000 if pr==.01 else 4000,True)
  scale=1/a[-1][3]
  check('5.4 热壁斜率 Pr='+str(pr),scale,d['slope'][k],1e-9)
  check('5.4 立方根近似偏差 % Pr='+str(pr),100*(.332*pr**(1/3)/scale-1),d['bias'][k],1e-6)
  m=next(m for m,r in enumerate(a) if r[3]*scale>.99)
  xi=.005*(m-1+(.99/scale-a[m-1][3])/(a[m][3]-a[m-1][3]))
  check('5.4 温度 99% 位置 Pr='+str(pr),xi,d['eta99'][k],2e-5)
  check('5.4 温度全剖面最大差 Pr='+str(pr),max(abs(r[3]*scale-a2) for r,a2 in zip(a[::10],d['theta'][k])),0,1e-8)
  if pr==1:check('5.4 速度与温度重合',max(abs(v[1]-v[3]*scale) for v in a),0,1e-8)
  if k==0:
   for i,x in enumerate((.075,.15,.3)):
    label='5.3 '+'ABC'[i]+' '
    ell=sqrt(15.06e-6*x/4)
    def interp(z,idx):
     f=z/.005;j=int(f)
     return a[j][idx]+(a[j+1][idx]-a[j][idx])*(f-j)
    check(label+'流速 m/s',4*interp(.001/ell,1),d['flow'][i][20],4e-6)
    check(label+'温度 °C',30-20*scale*interp(.001/ell,3),d['airT'][i][20],1.5e-5)
    check(label+'热层 mm',ell*xi*1000,d['dt'][i]*1000,1e-5)
    check(label+'速度层 mm',ell*4.90999*1000,d['dv'][i]*1000,1e-6)
    check(label+'局部 Nu',x*scale/ell,d['Nu'][i],1e-7)
    check(label+'局部热流 W/m²',20*scale*.0259/ell,d['q'][i],1e-6)
    check(label+'没有轴向速度超调',max(d['flow'][i]),4,.0001)
   check('5.4 总功率 W，换元 x=t² 消去奇点',simpson(lambda t:2*scale*.0259*sqrt(4/15.06e-6)*20*.2,0,sqrt(.30)),17.14,.005)
 check('5.1 壁面热流 W/m²',.0276*12000,331.2)
 check('5.1 混合温度 °C',(.25*60+.75*20),30)
 check('5.1 三点斜率求 h',-(-150+184-43)/.001*.028/20,12.6)
 check('5.2 平行板中心 m/s',200*.001**2/(2*.001),.1)
 check('5.3 中点逆压梯度 Pa/m',.5*1.2*(6**2-4**2)/.1,120)
 check('5.4 空气约式平均 h',.664*sqrt(1.2/15.06e-6)*.703**(1/3)*.0259/.3,14.39,.005)
 check('5.4 多项式积分动量厚度',simpson(lambda x:(2*x-x*x)*(1-x)**2,0,1),2/15)
 check('5.4 湍流局部 Nu',.0592/2*1e6**.8*.703**(1/3),1661,.5)
 for rc,pr,ref in [(5e5,.703,1301.05),(5e5,1,1463.22),(3e5,1,1807.19)]:
  z=(.664*sqrt(rc)+simpson(lambda x:.0296*x**(-.2),rc,1e6))*pr**(1/3)
  check('5.4 分段积分 Re转='+str(rc)+' Pr='+str(pr),z,ref,.005)
 check('5.4 原书(5-35a)校核减项',.037*5e5**.8-.664*sqrt(5e5),871.32,.005)
 for v,t in [(4,.012),(.45,.97),(.1,19.6)]:check('5.5 Ri 风速'+str(v),9.81*20/300*.3/v**2,t,.025)
 check('5.6 标准不确定度',24*hypot(.03,.02,.01),.9,.005)
 check('5.6 模型功率 W',12*2*.30*.20*20,28.8)
 A,B,C=87.916,201.978,153.071
 m=log(B/A,4);n=log(C/A,4)
 check('5.6 参数 m',m,.6,1e-5);check('5.6 参数 n',n,.4,1e-5)
 check('5.6 留出核对 Nu',A*2**(m+n),175.83,.005)
 check('5.6 交叉核对 Nu',B*C/A,351.664,.002)
plate()

def chapter6():
 # 恒壁温管流另用定步长微分方程推进，避开书中幂级数递推。
 def yn(nu):
  n=1200;h=1/n
  # Y'' + Y'/s = -2Nu(1-s²)Y，中心点取解析极限。
  y=1-.5*nu*h*h;z=-nu*h
  def f(s,y,z):return -z/s-2*nu*(1-s*s)*y
  for j in range(1,n):
   s=j*h
   k1=f(s,y,z);a=z+h*k1/2
   k2=f(s+h/2,y+h*z/2,a);b=z+h*k2/2
   k3=f(s+h/2,y+h*a/2,b);c=z+h*k3
   k4=f(s+h,y+h*b,c)
   y+=h*(z+2*a+2*b+c)/6;z+=h*(k1+2*k2+2*k3+k4)/6
  return y
 check('6.1 恒壁温特征根，微分方程试射',bisect(yn,3,4,32),3.65679346,1e-7)
 for nu,w in [(3.6,.01059),(3.7,-.00796)]:check('6.1 壁面余值 '+str(nu),yn(nu),w,.000005)
 check('6.1 均热流，由径向速度与温差积分',2/simpson(lambda r:4*(1-r*r)*r*(.75-r*r+r**4/4),0,1),48/11)
 check('6.1 入口层平均 Nu',1.86*100**(1/3)*1.25**.14,8.91,.005)
 check('6.1 管内等温出口 °C',40-20/exp(1),32.64,.005)
 check('6.1 两种面积比',pi*.010/(pi*.005**2),400)
 check('6.1 水管定物性负荷 W',997.047013*pi*.01**2*4181.44618*4,5239,.5)
 for re,p,ratio,ref in [(22405.632,6.128927,100,160.60),(6500,.71,80,21.57)]:
  v=1/(sqrt(8)*(1.8*log10(re)-1.5))
  check('6.1 Gnielinski Re='+str(re),v*v*(re-1000)*p*(1+ratio**(-2/3))/(1+12.7*v*(p**(2/3)-1)),ref,.005)
 check('6.1 单管液态金属 Nu',4.82+.0185*300**.8,6.59,.005)
 d=use('tubebank')
 for i,(s,c,m) in enumerate([(30,.27,.63),(30,.35*(4/3)**.2,.6),(20,.35*2**.2,.6)]):
  name='6.2 '+['顺排30','叉排30','叉排20'][i]+' '
  g=min(20,2*(hypot(20,s)-20)) if i else 20
  u=120/g;re=u*.02/15.06e-6
  n=c*exp(m*log(re)+.61*log(.703)-.25*log(.699))
  check(name+'净宽 mm',g,d['free'][i]*1000)
  check(name+'流量闭合',d['maxU'][i]*g,120)
  check(name+'Re',re,d['Re'][i])
  check(name+'16 排 Nu',n,d['Nu16'][i])
  check(name+'五排 h',.93*n*.0259/.020,d['h'][i])
 # 反求单管外壁温度，直接在膜温上对热负荷残差二分
 def air(T):
  a=[(15.06,.703,.0259),(16,.701,.0267),(16.96,.699,.0276),(17.95,.698,.0283),(18.97,.696,.029)]
  i=int((T-20)/10);w=T/10-2-i
  return [m*(1-w)+n*w for m,n in zip(a[i],a[i+1])]
 def cylinder(v,d,t):
  nu,p,k=air(t);r=d*v*1e6/nu
  B=.62*sqrt(r)*p**(1/3)/(1+(.4/p)**(2/3))**.25
  return (.3+B*(1+(r/282000)**.625)**.8)*k/d
 check('6.2 孤管每米功率',cylinder(5.02,.03,20)*pi*.03*20,86.9,.1)
 film=bisect(lambda t:2*(t-20)*cylinder(5,.03,t)*pi*.03-200,26.,55.)
 check('6.2 膜温二分求根',film,43.20325,.00001)
 check('6.2 外壁 °C',film*2-20,66.4065,.0001)
 check('6.2 Re 插值',.15e6/air(43)[0],8692,1)
 check('6.2 外掠方柱方向比',.246/.102*(1e4*sqrt(2))**.588/(1e4**.675*sqrt(2)),.9383,.0001)
 check('6.2 近等温球 Nu',2+(.4*sqrt(1e3)+6)*5**.4*1.25**.25,39.54,.005)
 A=.664*sqrt(1000)*.71**(1/3);B=.037*1e3**.8*.71/(1+2.443*1000**-.1*(.71**(2/3)-1))
 check('6.2 填充床 Nu',1.9*(2+hypot(A,B)),43.12,.005)
 Q=[]
 for rad,ref in zip([.025,.050,.075],[5.26,14.66,24.05]):
  val=200*.703**.42*sqrt(1+.005*1e4**.55)*(.01/rad)*(1-.011/rad)
  Q.append(pi*rad*rad*val*2.59*20)
  check('6.3 射流圆盘 W r='+str(rad),Q[-1],ref,.005)
 check('6.3 环带 h',(Q[1]-Q[0])/(pi*(.05**2-.025**2)*20),79.7,.1)
 m=.695-1/(4+3**1.33+3.06)
 check('6.3 狭缝总功率 W',3.06*1e4**m*.7**.42/16.78*2.60*.080*.30*20,52.5,.05)
 G=9.81*20/(293.15*15.06e-6**2)
 check('6.4 竖板功率 W',.59*(G*.4**3*.703)**.25*.0259/.4*.12*20,9.84,.005)
 check('6.4 上向热面 h',.54*(G*.1**3*.703)**.25*.0259/.1,5.31,.005)
 check('6.4 球体自然对流 Nu',2+.589*1e6**.25/(1+(.469/.71)**(9/16))**(4/9),16.37,.005)
 check('6.4 指定热流 h',1.076*(G/20*100*.1**4/.0259*.703)**(1/6)*.0259/.1,5.155,.0005)
 check('6.4 水平下热夹层 Nu',.212*70000**.25,3.45,.005)
 check('6.4 混合对流 Nu',(65**3+50**3)**(1/3),73.66,.005)
 # 按对数分解校核黏度修正。水平板大尺寸段另用消去特征长度的 h 复算。
 n0=exp(log(.027)+.8*log(20000)+log(50)/3)
 ratio=exp(.14*log(.010/.0025))
 check('6.1.7 Sieder–Tate 不含黏度比',n0,274.48,.005)
 check('6.1.7 Sieder–Tate 黏度项',ratio,1.214,.0005)
 check('6.1.7 Sieder–Tate Nu',n0*ratio,333.27,.005)
 ra=G*.5**3*.703
 hlarge=.15*.0259*(G*.703)**(1/3)
 assert 1e7<ra<=1e11
 check('6.4.3 尺度放大',ra/(G*.1**3*.703),125)
 check('6.4.3 边长 2 m，Ra',ra,2.593e8,5e4)
 check('6.4.3 高段 Nu',hlarge*.5/.0259,95.65,.005)
 check('6.4.3 高段 h',hlarge,4.95,.005)
 check('6.4.3 单面散热 W',hlarge*20*4,396.39,.005)
 for coef,n,ref in [(.54,.25,30.37),(.15,.25,8.44),(.15,1/3,32.32)]:
  check('6.4.3 交界处 '+str((coef,n)),coef*1e7**n,ref,.005)
 check('6.4 (6-38)扫描本低高两支在交界的比',.54*1e7**.25/(.15*1e7**.25),3.6)
 check('6.5 细管压降 Pa',128*.001*.10*(.2*pi*(.001/2)**2/100)/(pi*.0001**4),64000)
 check('6.5 全组泵功 mW',64000*.2*pi*(.001/2)**2*1000,10.05,.005)
 check('6.5 等泵功温升比',sqrt(1.3)/.96,1.19,.005)
 check('6.6 等阻力 h 比',1.6*8**(-.4),.696,.0005)
 check('6.6 变摩擦系数工作点',bisect(lambda z:2.5*z**(-.25)*z**3-1,.6,1),.71663,.00001)
 check('6.6 变阻力 h 比',1.4*2.5**(-.8/2.75),1.072,.0005)
 check('6.6 热容量流率 W/K',180/(30-180*.08),11.54,.005)
chapter6()

def chapter7():
 d=use('condense');g=9.81;r=2256400;rho=959.09;rv=.5982;k=.6786;mu=.00028486;W=.04
 check('7.1 水滴 R=0.50 mm 压差 Pa',2*.072/.0005,288)
 check('7.1 变膜厚并联平均热流 kW/m²',sum(.6*4/x/2 for x in (.1,.4)),15.)
 check('7.1 去过热显热份额 %',100*300/20300,1.48,.005)
 # 以热流积分得到累计功率，积分变量 x=t^4 消除顶部奇性。
 b=g*r*rho*(rho-rv)*k**3/(2*mu)
 for j,ix in enumerate([25,100,200]):
  x=ix*1e-4;hl=(b/(4*x))**.25
  local_delta=k/hl
  # 对抛物线速度逐点积分，不套 Γ=常数乘 δ³
  mass=rho*simpson(lambda y:(rho-rv)*g/mu*(local_delta*y-y*y/2),0,local_delta)
  heat=simpson(lambda t:2*W*4*(b/4)**.25*t**2,0,x**.25)
  name='7.2 截面'+'ABC'[j]+' '
  check(name+'截面位置 mm',1e3*x,d['x'][ix-1]*1e3)
  check(name+'液膜厚度 μm',local_delta*1e6,d['delta'][ix-1]*1e6)
  check(name+'当地热流 kW/m²',2*hl/1000,d['q'][ix-1]/1e3)
  check(name+'液流积分 g/min',60000*W*mass,d['minute'][ix-1])
  check(name+'流出潜热与沿程积分 W',mass*r*W,heat)
  check(name+'沿程积分与 MATLAB W',heat,d['release'][ix-1])
  check(name+'底端雷诺数',4*mass/mu,d['re'][ix-1])
  check(name+'累计平均 h',heat/(2*W*x),d['meanH'][ix-1])
 h=.729*(b/.02)**.25
 check('7.2 单管 h',h,19925,.5)
 check('7.2 单管 kg/h',h*2*pi*.02/r*3600,3.995,.0005)
 check('7.2 横管整周 Re',h*8*pi*.02/(mu*r),15.58,.005)
 check('7.2 等直径球 h',h*.826/.729,22576,.5)
 check('7.2 20 cm 板光滑膜 h',4/3*(b/.8)**.25,14491,.5)
 check('7.2 20 cm 板水蒸气工程修正 h',1.13*(b/.2*rho/(rho-rv))**.25,17371,.5)
 a=58/sqrt(1.748)*(2.218/1.748)**.25
 c=(g*27/(.294e-6)**2)**(1/3)
 h=bisect(lambda h: .679/3*c*(4*h*3*20/(281.6e-6*r))/(a*((4*h*3*20/(281.6e-6*r))**.75-253)+9200)-h,5000,8000)
 check('7.2 湍流膜直接在 h 上求根',h,5846,.51)
 check('7.2 湍流膜 Re',4*h*3*20/(281.6e-6*r),2208,.5)
 check('7.3 管束两组二排 kW',5*2**.75,8.41,.005)
 check('7.3 液膜过冷 h 增量 %',100*((1+.68*4200*20/r)**.25-1),.63,.005)
 check('7.3 管内质量流速',.020/(pi*.005**2),255,.5)
 check('7.4 降支扰动 K',.2*exp(1),.544,.0005)
 check('7.4 10 μm 汽泡所需过热 K',2*.05891*373.15/(r*rv*1e-5),3.26,.005)
 rho=958.4;mu=281.6e-6;cp=4216;pr=1.748;sig=.05891
 ell=sqrt(sig/((rho-rv)*g))
 check('7.5 毛细长度 mm',ell*1000,2.504,.0005)
 def dt(q,p=.33):return r*.013*pr/cp*(q*ell/(mu*r))**p
 check('7.5 抛光铜 100 kW/m² 过热度',dt(1e5),8.944,.0005)
 check('7.5 抛光铜 h kW/(m²·K)',100/dt(1e5),11.18,.005)
 check('7.5 正反解 0.33',bisect(lambda q:dt(q)-10,1e4,1e6),140233,.5)
 check('7.5 改为 1/3 的对照',bisect(lambda q:dt(q,1/3)-10,1e4,1e6),141067,.5)
 m=.12-.21*log10(.35)
 check('7.5 Cooper h',90*2e4**.67*.1**m/sqrt(102),4129,.5)
 check('7.5 饱和水平面 CHF MW/m²',.149*r*sqrt(rv)*(sig*g*(rho-rv))**.25/1e6,1.26127,.000005)
 s=5.670374419e-8;v=.314;tw=1026.85;ts=373.15
 hc=.62*(g*r*v*(rho-v)*.0505**3/(.0243e-3*.02*(tw-ts)))**.25
 hr=.8*s*(tw+ts)*(tw**2+ts**2)
 h=bisect(lambda h:h**(4/3)-hc**(4/3)-hr**(4/3),max(hc,hr),hc+hr)
 check('7.5 汽膜 h',hc,141.32,.005);check('7.5 净辐射 h',hr,75.81,.005)
 check('7.5 耦合 h',h,185.37,.005);check('7.5 耦合 q W/m²',h*(tw-ts),121177,.5)
 check('7.5 练习 50 kW/m² 温差',12.3*(5e4/254000)**.33,7.19,.005)
 check('7.6 有孔基底过热 K',1e5*(.0002/4+1/2e4),10)
 check('7.6 饱和管流出口干度',.1+2e4*pi*.01*2/(.02*2e5),.414,.0005)
 check('7.7 最大回液高度 cm',(2*.06*cos(pi/6)/.00004-1800)/(960*g)*100,8.47,.005)
 check('7.7 热管总功率 W',30/fsum((1/(.025*500),.003,.008,.002,.005,.002,1/(.1*50))),100)
 check('7.8 冰层5至10 mm用时 s',simpson(lambda b:3e8*b/(2*5),.005,.01),1125)
 check('7.8 冰层10至15 mm用时 s',simpson(lambda b:3e8*b/(2*5),.01,.015),1875)
 a=1.5e-7;ste=.2;t=900
 # 积分求 erf，不用书中插值权重
 def ef(x):return 2/sqrt(pi)*simpson(lambda u:exp(-u*u),0,x,200)
 def f(x):return sqrt(pi)*x*exp(x*x)*ef(x)
 for x,goal in zip([.3,.306,.307,.31],[.191199,.199412,.200801,.205000]):check('7.8 求根表 F('+str(x)+')',f(x),goal,.0000005)
 z=bisect(lambda z:f(z)-ste,.3,.31)
 check('7.8 求根 ξ',z,.3064239054,1e-10)
 check('7.8 液层中点无量纲温度',1-ef(z*.5)/ef(z),.488311,.0000005)
 check('7.8 900 s 界面 mm',2*z*sqrt(a*t)*1e3,7.121,.0005)
 check('7.8 准稳态厚度 mm',sqrt(2*ste*a*t)*1e3,7.348,.0005)
 # 单位密度下 0 至 t 的热壁供能，等于液相显热积分与熔化潜热之和
 L=2e5;cp=2000;delta=20;xm=2*z*sqrt(a*t)
 Q=2*cp*delta*sqrt(a*t/pi)/ef(z)
 Qm=xm*L;Qs=simpson(lambda x:cp*delta*(1-erf(x/(2*sqrt(a*t)))/erf(z)),0,xm)
 check('7.8 熔化全过程能量闭合，按密度归一',Q,Qm+Qs,1e-7)
chapter7()

# 8.1–8.6　波长谱、角度权重和辐射收支
check('8.1 薄膜辐射净得热 J',(800-120-480-160)*.5*60,1200)
check('8.1 不透明板两侧算法',.2*(200+.7*500-500),.2*(200-.3*500))
check('8.1 小孔吸收几何级数',sum(.6*(.4*.99)**n for n in range(80)),.9934,5.1e-5)
b=use('spectrometer')
hp,kb,c0=6.62607015e-34,1.380649e-23,299792458.
C2=1e6*hp*c0/kb
C1=2*pi*hp*c0**2*1e24
sig=C1/C2**4*pi**4/15
check('8.2 第一辐射常数 μm 制',C1,b['c1'],1e-6)
check('8.2 第二辐射常数 μm·K',C2,b['c2'],1e-9)
check('8.2 全谱常数与 NIST 舍入值',sig,5.670374419e-8,3e-18)
bp=C2/bisect(lambda x:5*(-expm1(-x))-x,4,6)
check('8.2 波长谱峰常数 μm·K',bp,b['wien'],1e-9)
def cumulative(u):
 # 1/(e^z-1) 展开后逐项积分，独立于 MATLAB 的数值积分
 x=C2/u
 return 15/pi**4*fsum(exp(-n*x)*(x**3/n+3*x*x/(n*n)+6*x/n**3+6/n**4) for n in range(1,1+int(65/x)))
def per_um(lm,t):
 x=C2/(lm*t)
 return C1/lm**5*(0 if x>700 else 1/expm1(x))
for u,v in zip(b['table'],b['F']):check(f'8.2-B F({u:g})',cumulative(u),v,1e-10)
check('8.2 F(2450) 直接积分',cumulative(2450),.150711,6e-7)
for j,T in enumerate(b['T']):
 total=sig*T**4
 part=simpson(lambda l:per_um(l,T),8,13,400)
 check(f'8.2 {T}K 谱曲线最大绝对差',max(abs(per_um(l,T)-v) for l,v in zip(b['lam'],b['emission'][j])),0,1e-8)
 check(f'8.2 {T}K 累计差与带内积分',total*(cumulative(13*T)-cumulative(8*T)),part,2e-8)
 for kind,val in [('peak',bp/T),('total',total),('bandFraction',part/total),('band',part)]:
  check(f'8.2 {T}K {kind}',val,b[kind][j],4e-8)
check('8.2 300K 10μm 谱密度',per_um(10,300),31.18,.005)
check('8.2 600K 10μm 谱密度',per_um(10,600),374.15,.005)
check('8.2 正对小探头带内 μW',b['band'][0]/pi*1e-8/.5**2*1e6,1.884,.0005)
check('8.2 漫射锥角份额',simpson(lambda t:sin(2*t),0,pi/4),.5)
check('8.3 角度加权',simpson(lambda t:.8*sin(2*t),0,pi/3)+simpson(lambda t:.2*sin(2*t),pi/3,pi/2),.65)
for T,v in [(300,96.0),(600,2875.3)]:
 check(f'8.3 {T}K 选择性涂层辐射力',(.2+.7*cumulative(T*5))*sig*T**4,v,.055)
for ep,Te in [(.2,312.04),(.8,341.65)]:
 J=sig*(ep*350**4+(1-ep)*300**4)
 check(f'8.3 ε={ep} 示温 K',bisect(lambda t:sig*t**4-J,300,350),Te,.006)
for I,ref in [(80,46.96),(5,13.26)]:
 check('8.4 等温气层出射 '+str(I),I*exp(-.8)+simpson(lambda s:20*.4*exp(-.4*(2-s)),0,2),ref,.005)
for T,ref in [(1200,.297),(600,.654)]:
 f=cumulative(5*T)
 check(f'8.4 {T}K 两谱带加权',1-exp(-.1)*f-exp(-2)*(1-f),ref,.00051)
from math import *
p=1;T=1000;L=120
def fit(a,T,lp,verbose=False):
 w=a=='w';u=T/1000;x=log10(lp)
 if w:
  a0=-2.2118-1.1987*u+.035596*u*u
  a1=.85667+.93048*u-.14391*u*u
  a2=-.10838-.17156*u+.045915*u*u
 else:
  a0=-3.9893+2.7669*u-2.1081*u*u+.39103*u**3
  a1=1.2710-1.1090*u+1.0195*u*u-.21897*u**3
  a2=-.23678+.19731*u-.19544*u*u+.044644*u**3
 res=exp(a0+a1*x+a2*x*x)
 if verbose:print('a',a0,a1,a2,'ln',a0+a1*x+a2*x*x,'e',res)
 return res
def cor(gas,p,T,p_i,L,verbose=False):
 u=T/1000;x=log10(p_i*L)
 if gas=='w':
  PE=p+4.9*p_i*sqrt(273/T);m=13.2*u*u
  a=2.14 if u<=.75 else 1.888-2.053*log10(u);b=1.1/u**1.4;c=.5
 else:
  PE=p+.28*p_i;m=.225*u*u if u>.7 else .054/u**2
  a=1+.1/u**1.45;b=.23;c=1.47
 C=1-(a-1)*(1-PE)/(a+b-1+PE)*exp(-c*(log10(m)-x)**2)
 if verbose:print('P, m,a,b,c,C',PE,m,a,b,c,C)
 return C
def overlap(w,c):
 z=w/(w+c);return (z/(10.7+101*z)-.0089*z**10.4)*log10(w+c)**2.76
pw=.1;pc=.05

def furnace(T,p,L,pw,pc):
 v=[fit(k,T,x*L)*cor(k,p,T,x,L) for k,x in [('w',pw),('c',pc)]]
 return v[0],v[1],overlap(pw*L,pc*L)
ew,ec,ov=furnace(1000,1,120,.10,.05)
check('8.4 水汽贡献',ew,.16424,.0000051)
check('8.4 二氧化碳贡献',ec,.09970,.0000051)
check('8.4 重叠量',ov,.01576,.0000051)
check('8.4 立方炉总发射率',ew+ec-ov,.2481808848,1e-9)
check('8.4 立方炉对包壁 kW/m²',(ew+ec-ov)*sig*1e9,14.07,.0051)
ew,ec,ov=furnace(1200,2.0265,300,.08*2.0265,.05*2.0265)
check('8.4 原书例算工作点按表系数复算',ew+ec-ov,.421071,.000001)
check('8.4 CO₂ 按讲稿外因子及原例代入',1.0001*.090818*(1300/800)**.65,.12453,.000005)
check('8.4 CO₂ 反向温比对照，仅用于核查印数',1.0001*.090818*(800/1300)**.65,.06625,.000005)
for w,y in [(.9,.865),(.01,.1085)]:check('8.5 两权重 '+str(w),w*.95+(1-w)*.1,y)
check('8.6 行星等效温度',(1361*.7/4/sig)**.25,254.6,.05)
check('8.6 板面太阳吸热 W',2*.70*(800*cos(pi/3)+80+20),700)
def qroof(T):return .9*sig*(T**4-270**4)+6*(T-295)
check('8.6 屋顶净出 W/m²',qroof(290),59.74,.0051)
check('8.6 车顶稳态 K',bisect(qroof,275,295),284.49,.005)
for a,e,ref in [(.21,.96,19.66),(.97,.97,474.56)]:
 check('8.6 涂层净得热 '+str(a),a*600-e*sig*(300**4-280**4),ref,.005)

save()
