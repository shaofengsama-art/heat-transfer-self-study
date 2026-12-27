"""自学版第9–12章独立复算。仅 Python 标准库，全部输入来自书内给定工况。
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
 with (Q/'第九至十二章独立数值复算.csv').open('w',encoding='utf-8-sig',newline='') as fp:
  w=csv.writer(fp);w.writerow(['位置及验证项','独立计算值','对照','绝对差上限','绝对差']);w.writerows(rows)
 print('第九至十二章复算',len(rows),'项通过')
def bisect(func,left,right,n=58):
 fl=func(left)
 assert fl*func(right)<=0
 for _ in range(n):
  mid=.5*(left+right)
  if func(mid)*fl>0:left=mid
  else:right=mid
 return .5*(left+right)
from 物理图版 import 重算板温 as board
def rounded(key,x,target):
    last=len(target.split('.')[-1]) if '.' in target else 0
    check(key,x,float(target),.500000001*10**(-last))
def series(key,x,y,tol=1e-9):
    p,q=list(x),list(y)
    assert len(p)==len(q)>0
    check(key+'（%d 点最大偏差）'%len(p),max(abs(a-b) for a,b in zip(p,q)),0.,tol)
sig=5.670374419e-8
def radiation():
    d=use('shield')
    # 正对等大方板闭式，与 MATLAB 的相对坐标二重积分比较。
    def F(s):
        x=1/s
        return 2/(pi*x*x)*(log1p(x*x)-.5*log1p(2*x*x)+2*x*sqrt(1+x*x)*atan(x/sqrt(1+x*x))-2*x*atan(x))
    for s,y in zip(d['gap'],d['F']):check(f'9.1.4 方板间距比 {s}',F(s),y,1e-11)
    for j,y in enumerate(['0.6320','0.4153','0.1998','0.1107','0.0686']):
        rounded(f'9.1.4 表列 {j+1}',F(d['gap'][j]),y)
    rounded('9.1.3 交叉线条带',(2*hypot(4,3)-6)/8,'0.50')
    rounded('9.1 等宽等距条带',sqrt(2)-1,'0.414')
    rounded('9.1 方形板首次吸收 W',.7*6*F(.5),'1.744')
    delta=lambda a,b:sig*(a-b)*(a+b)*(a*a+b*b)
    gray=lambda h,c,e,f:delta(h,c)/(1/e+1/f-1)
    rounded('9.2.3 黑板 W/m²',delta(400,300),'992.32')
    rounded('9.2.3 灰板 W/m²',gray(400,300,.8,.5),'441.03')
    rounded('9.2.4 夹层黑体差 W/m²',delta(305,290),'89.64')
    for e,t in [(.84,'64.91'),(.10,'8.80')]:rounded(f'9.2.4 夹层 ε₂={e} W/m²',gray(305,290,.84,e),t)
    # MATLAB 联立 3 个 J。这里先消去重辐射节点，用串并联复算。
    q=(1000-300)/(.25+1/(.5+1/(2+2))+1.)
    J=[1000-.25*q,300+q]
    J.append(sum(J)*.5)
    G=[(sum(J)-j)/2 for j in J]
    series('9.3.3 J',J,d['J'])
    series('9.3.3 净出 q',[a-b for a,b in zip(J,G)],d['net'])
    check('9.3.3 等面积腔净功率和 W',sum(J)-sum(G),0.)
    check('9.3.3 重辐射面温度 K',(J[2]/sig)**.25,d['T3'])
    rounded('9.3 重辐射面另一温度 K',(800/sig)**.25,'344.6')
    rounded('9.4.1 气体辐射净得 kW/m²',sig*(.4*1000**4-.3*700**4)/1000,'18.60')
    j1=1000*.5+.5*(.5*400+.5*600)
    check('9.4.2 灰壁夹气层气体消耗 W/m²',.5*(j1+400)-600,-25)
    check('9.5.1 无屏 q W/m²',delta(500,300),d['q0'])
    assert d['em']==[1,.5,.2,.1,.05] and d['area']==.25
    for i,e in enumerate(d['em']):
        q=e*delta(500,300)/2
        Ts=bisect(lambda t:gray(500,t,1,e)-gray(t,300,e,1),300.,500.)
        for name,x in [('Ts',Ts),('q',q),('Jhot',sig*500**4-q),('Jcold',sig*300**4+q)]:
            check(f'9.5.1 屏 ε={e} '+name,x,d[name][i])
    rounded('9.5.1 无屏功率 W',delta(500,300)*.25,'771.17')
    rounded('9.5.1 双面 ε=0.1 功率 W',delta(500,300)/20*.25,'38.56')
    rounded('9.5.1 屏温 K',((500**4+300**4)/2)**.25,'433.5')
    for x,q in [(.05,'40.28'),(.15,'-29.72')]:rounded(f'9.5.3 吸收比 {x} 净冷量 W/m²',.9*delta(295,270)-700*x-8*(300-295),q)
    check('9.6.1 薄桥 q W/m²',2*50*.001*30/.010**2,30000)
    rounded('9.6.2 管壁辐射 W/m²',.8*delta(500,400),'1673.89')
    rounded('9.6.2 气体温度 K',500+.8*delta(500,400)/100,'516.74')
    for h,p1,p2,d1,d2 in [(100,'502.82676','502.65424','-21.23',.0025),(200,'510.44193','510.41230','-6.64',.001)]:
        f=lambda t:h*(520-t)-.8*delta(t,400)
        exact=bisect(f,400,520)
        t=520.
        for k,target in enumerate([p1,p2]):
            t+=f(t)/(h+3.2*sig*t**3)
            rounded(f'9.6.3 h={h} 第{k+1}步 K',t,target)
            if k==0:rounded(f'9.6.3 h={h} 首步残差 W/m²',f(t),d1)
        check(f'9.6.3 h={h} 两步残差 W/m²',abs(f(t)),0.,d2)
        check(f'9.6.3 h={h} 牛顿法两步与平分法之差 K',t,exact,d2/h)
        assert f(460)>0

def extraRadiation():
    def test(key,value,target):
        rounded('9.'+key,value,target)
    def simp(f,a,b,n=80):
        h=(b-a)/n
        return h/3*(f(a)+f(b)+sum((2 if i%2==0 else 4)*f(a+i*h) for i in range(1,n)))
    Eb=lambda t:sig*t**4
    # 任意三边三角形，交叉线法独立算三个份额，再核对互易性与完整性。
    for k,(a,b,c) in enumerate([(3.,4.,5.),(4.,5.,3.),(5.,3.,4.)]):
        u=(a+b-c)/(2*a);v=(a+c-b)/(2*a)
        series('9.1.5 三段视野 '+str(k+1),[u,v,u+v],[[1/3,2/3,1],[3/4,1/4,1],[2/5,3/5,1]][k])
        check('9.1.5 交换面积 '+str(k+1),a*u,[1,3,2][k])
    # 正对圆盘的投影积分，间距为1，先解析积去方位角，再做双重求积。
    r=.5
    def ring(u,v):
        s=1+u*u+v*v
        return 4*u*v*s/(r*r*(s*s-4*u*u*v*v)**1.5)
    f=simp(lambda u:simp(lambda v:ring(u,v),0,r),0,r)
    check('9.1.6 圆盘二重积分与闭式',f,3-sqrt(8),1e-9)
    for k,t,y in [('12',f,'0.17157'),('13',1-f,'0.82843'),('31',(1-f)/4,'0.20711'),('33',(1+f)/2,'0.58579')]:test('1.6 F'+k,t,y)
    for y in [1.,4.]:
        angle=atan(y/2)
        check('9.1.7 圆盘锥内投影 '+str(y),simp(lambda u:sin(2*u),0,angle,240),y*y/(4+y*y),1e-9)
    check('9.1.7 圆环功率 W',10*simp(lambda a:sin(2*a),atan(.5),atan(2)),6,1e-7)
    # 直接按两块半板坐标差积分，错位时横向的重叠权为三角形。
    def panel(x):return simp(lambda v:2*(1-v)/(pi*(1+x*x+v*v)**2),0,1)
    straight=simp(lambda x:2*(.5-x)*panel(x),0,.5)
    shifted=simp(lambda x:x*panel(x),0,.5)+simp(lambda x:(1-x)*panel(x),.5,1)
    for label,v,w in [('正对交换面积',straight,'0.058327'),('正对角系数',2*straight,'0.116654'),('整板角系数',2*(straight+shifted),'0.199825'),('错位角系数',2*shifted,'0.08317')]:test('1.7 '+label,v,w)
    def iteration(mat,e,t):
        J=[0.]*len(t)
        for k in range(400):
            G=[sum(a*b for a,b in zip(row,J)) for row in mat]
            J2=[a*Eb(b)+(1-a)*g for a,b,g in zip(e,t,G)]
            if max(abs(x-y) for x,y in zip(J,J2))<1e-10:return J2,G,[j-g for j,g in zip(J2,G)]
            J=J2
        raise ValueError('辐射反射迭代未收敛')
    for e2 in [.10,.50,1.,2/7]:
        J,G,Q=iteration([[0,1],[.01,.99]],[.8,e2],[400,300])
        check('9.2.5 两边净功率之和 '+str(e2),Q[0]+100*Q[1],0,1e-7)
        bias=.8*(Eb(400)-Eb(300))/Q[0]-1
        check('9.2.5 忽略反射的偏差 '+str(e2),bias,.008*(1/e2-1))
        if e2==.1:test('2.5 球面 q',Q[0],'740.53')
        if e2==1:test('2.5 大壳近似',Q[0],'793.85')
        if e2==2/7:check('9.2.5 下限校验',bias,.02)
    e=[.8,.6,.4];t=[700,500,400]
    mat=[[0,.5,.5],[.5,0,.5],[.5,.5,0]]
    J,G,q=iteration(mat,e,t)
    test('3.4 J 和',sum(J),'23688.12')
    check('9.3.4 净功率平衡',sum(q),0.)
    # 等边三角空间阻 R=2，转星形每支 2/3
    a=[2/3+(1-v)/v for v in e];star=sum(Eb(x)/y for x,y in zip(t,a))/sum(1/y for y in a)
    test('3.4 星形虚节点',star,'7896.04')
    series('9.3.4 独立多次反射与星形法',q,[(Eb(x)-star)/y for x,y in zip(t,a)])
    series('9.3.4 含表面阻的等效星形',a,[11/12,4/3,13/6])
    for title,z,w in [('自发射',[u*Eb(v) for u,v in zip(e,t)],'10891.66 2126.39 580.65'),('J',J,'12054.97 5720.01 5913.14'),('G',G,'5816.58 8984.06 8887.49'),('净出',q,'6238.39 -3264.04 -2974.35')]:
        for n,(x,y) in enumerate(zip(z,w.split()),1):test('3.4 '+title+str(n),x,y)
    _,_,Q=iteration([[.9,.1],[1,0]],[.6,1],[900,300])
    test('3.5 开口 kW',-Q[1]/1000,'34.45')
    check('9.3.5 互易后总功率',Q[0]*10+Q[1],0)
    test('3.5 黑体极限 kW',(Eb(900)-Eb(300))/1000,'36.74')
    J=[900,300,600+120]
    series('9.3.5 热流边界三壁净功率',[x-(sum(J)-x)/2 for x in J],[390,-510,120])
    test('3.5 电加热面温度',((600+120/.6)/sig)**.25,'344.6')
    # 气体、壁面双向传播反复迭代，独立于闭式
    for g in [.01,.4,.99,1]:
        for w in [.2,.8,10/11,1]:
            j=Eb(700)
            for i in range(300):j=w*Eb(700)+(1-w)*(g*Eb(1000)+(1-g)*j)
            q=(g*Eb(1000)+(1-g)*j-j)/1000
            b=g*(Eb(1000)-Eb(700))/1000; approx=b*(1+w)/2
            check(f'9.4.3 反复传播灰气{g}灰壁{w}',q,b/(1+g*(1/w-1)))
            assert abs(approx/q-1)<=(1-w)/(2*w)+1e-12
            if (g,w)==(.4,.8):
                for label,x,y in [('黑壁',b,'17.236'),('灰壁',q,'15.669'),('近似',approx,'15.512'),('相对差 %',(approx/q-1)*100,'-1.00')]:test('4.3 '+label,x,y)
    check('9.4.3 中点法最不利上限',(1-10/11)/(2*10/11),.05)
    # 同心圆筒用方向系数与两个独立的灰表面方程，变屏温至两段功率相等。
    def screen(t):
        _,_,qin=iteration([[0,1],[.5,.5]],[1,.2],[500,t])
        _,_,qout=iteration([[0,1],[2/3,1/3]],[.2,1],[t,300])
        return qin[0]*.1*pi,-qout[1]*.3*pi
    t=bisect(lambda t:screen(t)[0]-screen(t)[1],300.,500.)
    a,b=screen(t)
    check('9.5.4 屏稳态',a,b)
    for label,x,y in [('筒内 q',a/(.1*pi),'560.85'),('筒外 q',b/(.3*pi),'186.95'),('每米有屏',a,'176.20'),('每米无屏',.1*pi*(Eb(500)-Eb(300)),'969.08'),('屏温',t,'425.66')]:test('5.4 '+label,x,y)
    # 联立牛顿法，直接解两个残差；教材先夹住探头，再外层二分试罩温。
    p,z=520.,500.
    def qps(p,z):return (Eb(p)-Eb(z))/1.35
    def residual(p,z):return 100*(520-p)-qps(p,z),60*(520-z)+.1*qps(p,z)-.2*(Eb(z)-Eb(400))
    for _ in range(8):
        u,v=residual(p,z)
        x,y=4*sig*p**3/1.35,4*sig*z**3/1.35
        a,b,c,d=-100-x,y,.1*x,-60-.1*y-.8*sig*z**3
        p,z=p-(u*d-b*v)/(a*d-c*b),z-(a*v-u*c)/(a*d-c*b)
    series('9.6.4 探头与罩残差',residual(p,z),[0,0])
    for label,x,y in [('探头温度',p,'518.52'),('罩温',z,'512.09'),('罩对流',60*(520-z),'474.75'),('罩收探头',.1*qps(p,z),'14.79'),('罩发往壁',.2*(Eb(z)-Eb(400)),'489.54'),('有罩低读',520-p,'1.48'),('无罩低读',520-bisect(lambda p:100*(520-p)-.8*(Eb(p)-Eb(400)),400.,520.),'17.35')]:test('6.4 '+label,x,y)
    for z,pv,res in [(500,'516.39','817.67'),(510,'518.14','141.68'),(520,'520.00','-538.87')]:
        p=bisect(lambda p:residual(p,z)[0],400.,530.)
        test('6.4 试罩温 '+str(z)+' 探头',p,pv);test('6.4 试罩温 '+str(z)+' 罩残差',residual(p,z)[1],res)

def effectiveness(ua,ch,cc,direction):
    a=min(ch,cc)
    ntu=ua/a
    r=a/max(ch,cc)
    if direction==1:return -expm1(-ntu*(1+r))/(1+r)
    if r==1:return ntu/(1+ntu)
    em1=expm1(-ntu*(1-r))
    return -em1/(1-r-r*em1)
def lm(a,b):
    assert min(a,b)>0
    return a if a==b else (a-b)/log1p((a-b)/b)
def exchanger():
    ai,ao=pi*.02*10,pi*.024*10
    R=1/(1000*ai)+log(1.2)/(2*pi*15*10)+1/(500*ao)
    for label,y,val in [('管热阻 K/W',R,'0.004438'),('总热导 W/K',1/R,'225.35'),('内侧系数',1/(R*ai),'358.65'),('外侧系数',1/(R*ao),'298.88'),('积垢后总热导 W/K',1/(R+.000176/ai+.0001/ao),'206.17')]:
        rounded('10.1.2 '+label,y,val)
    check('10.1.3 肋壁外侧热导 W/K',25*(.4+1.6*.75),40)
    check('10.2.3 紧凑度 m²/m³',12/.04,300)
    check('10.2.3 管内平均速度 m/s',.006/.003,2.)
    d=use('exchanger')
    assert (d['hotIn'],d['coldIn'],d['Ch'],d['Cc'])==(100,20,2,1)
    series('10.3 面积比例',d['s'],(j/100 for j in range(101)))
    # 独立用 ε–NTU 求出口，再以局部温差的解析指数解求出 101 个截面。
    for i,(ua,g) in enumerate([(2.5,1),(2.5,-1),(2,-1),(2,1)]):
        r=d['run'][i]
        assert r['UA']==ua and r['sign']==g
        k='10.3–4 '+('顺流' if g==1 else '逆流')+f' UA={ua} '
        eps=effectiveness(ua,2,1,g)
        power=80*eps
        left=20 if g>0 else 20+power
        b=-.5-g
        P=[(100-left)*expm1(ua*b*s)/b for s in d['s']]
        h=[100-p/2 for p in P]
        c=[left+g*p for p in P]
        assert min(x-y for x,y in zip(h,c))>0
        series(k+'热侧温度 °C',h,r['hot'],1e-8)
        series(k+'冷侧温度 °C',c,r['cold'],1e-8)
        series(k+'各截面两侧功率差 kW',((100-t)*2-g*(u-left) for t,u in zip(r['hot'],r['cold'])),[0]*101,1e-8)
        for key,x in [('hotOut',h[-1]),('coldOut',20+power),('power',power),('eff',eps),('lm',lm(h[0]-c[0],h[-1]-c[-1]))]:
            check(k+key,x,r[key],1e-8)
        check(k+'温差法 kW',power,ua*r['lm'],1e-8)
    # 以单壳程效能方程倒推总热导，换算与同端温逆流的温差修正系数。
    def correction(p,r):
        u=sqrt(1+r*r)
        z=(2/p-1-r)/u
        assert z>1
        ntu=log((z+1)/(z-1))/u
        return (p/ntu)/lm(1-p,1-p*r)
    for p,y in [(.3,'0.987'),(.4,'0.972'),(.5,'0.942'),(.6,'0.883'),(.7,'0.740')]:
        rounded(f'10.3.3 P={p} 单壳程 F',correction(p,.5),y)
    rounded('10.3.3 单壳两管程校正温差 K',lm(40,60)*correction(.5,.5),'46.47')
    rounded('10.3.3 校正后所需面积 m²',32/(.5*lm(48,64)*correction(.4,.5)),'1.18')
    rounded('10.4.3 练习出口功率 kW',60*effectiveness(1,2,1,-1),'33.88')
    rounded('10.4.4 同热容量流率顺流 kW',60*effectiveness(2,1,1,1),'29.45')
    check('10.4.4 逆流 Cr=1 功率 kW',60*effectiveness(2,1,1,-1),40)
    for g in [1,-1]:rounded(f'10.4.4 恒温相变 {g} 功率 kW',200*effectiveness(2,2,inf,g),'126.42')
    rounded('10.5.1 泵轴功率 W',38000*.003/.7,'163')
    rounded('10.5.2 目标 60 kW 所需面积 m²',60/(.4*lm(20,50)),'4.58')
    rounded('10.5.2 目标 64 kW 所需面积 m²',64/(.4*lm(16,48)),'5.493')
    rounded('10.5.2 面积 5.5 m² 功率 kW',80*effectiveness(2.2,2,1,-1),'64.027')
    check('10.5.2 简单回收期 年',3000/(.25*6000*.80),2.5)
    rounded('10.6.1 外侧强化增幅 %',(.05/.0325-1)*100,'53.8')
    rounded('10.6.1 内侧强化增幅 %',(.05/.045-1)*100,'11.1')
    check('10.6.2 热阻分离截距 K/W',2*.06-.08,.04)
    check('10.6.3 管段保温效率 %',100*(1-(36+8)/400),89)
def diffusion():
    d=use('diffusion')
    assert (d['L'],d['D'],d['c'],d['lo'],d['hi'])==(.01,2e-5,40,.3,.1)
    a=40*2e-5/.010
    N=a*log(.9/.7)
    z=[i/100 for i in range(101)]
    y=[1-.7**(1-x)*.9**x for x in z]
    check('11.1.1 A 质量分数',.3*18/(.3*18+.7*28),.216)
    check('11.1.2 摩尔扩散通量和',(.03-.2*.02)+(-.01-.8*.02),0)
    check('11.1.3 等摩尔反向 mol/(m²·s)',a*(.3-.1),d['counter'])
    check('11.1.4 停滞膜 mol/(m²·s)',N,d['N'])
    series('11.1.4 归一化位置',z,d['z'])
    series('11.1.4 线性 yA',(.30-.20*t for t in z),d['line'])
    series('11.1.4 停滞膜 yA',y,d['y'])
    for key,x in [('JA',[(1-v)*N for v in y]),('JB',[(v-1)*N for v in y]),('Aadv',[v*N for v in y]),('Badv',[(1-v)*N for v in y])]:
        series('11.1.4 通量 '+key,x,d[key])
    for k,expected in [('A',N),('B',0)]:
        series(f'11.1.4 {k} 总通量',map(sum,zip(d['J'+k],d[k+'adv'])),[expected]*101)
    for key,x,val in [('中点 yA',y[50],'0.20627'),('中点 JA',N*(1-y[50]),'0.015958'),('中点整体搬运',N*y[50],'0.004147'),('液面下降 min',(20**2-10**2)/4,'75')]:
        rounded('11.1.4 '+key,x,val)
    DK=1e-8/3*sqrt(8*8.31446*300/(pi*.028))
    rounded('11.1.5 克努森 D (10⁻⁶ m²/s)',DK*1e6,'1.59')
    rounded('11.1.5 孔内 D (10⁻⁶ m²/s)',1e6/(1/DK+1/2e-5),'1.47')
    rounded('11.2.1 水蒸发潜热 W/m²',.02*.5*.018*2453500,'442')
    rounded('11.2.2 恒浓度圆管 m/s',3.66*2e-5/.02,'0.00366')
    rounded('11.2.2 恒通量圆管 m/s',4.36*1.5e-5/.01,'0.00654')
    rounded('11.2.2 刘易斯关系因子',.8**(2/3),'0.862')
    # 仅复核扫描两种印数，不将指数差异当成适用条件或勘误结论。
    for expn,goal in [(.33,'0.0162941'),(.44,'0.0174659')]:
        rounded(f'11.2 印刷 pp.487–488 指数 {expn} 代算 m/s',8.26e-6/.0305*.023*10200**.83*(15.53/8.26)**expn,goal)
    # 由湿面热、质平衡对相对湿度作平分，与直接推算比较。
    rv=461.5
    rho=2339/(rv*293.15)
    residual=lambda phi:24*10-.020*2453500*(rho-phi*4247/(rv*303.15))
    phi=bisect(residual,0,1)
    rounded('11.2.3 绝对湿度 kg/m³',phi*4247/(rv*303.15),'0.01240')
    rounded('11.2.3 分压 Pa',phi*4247,'1734.5')
    rounded('11.2.3 相对湿度 %',100*phi,'40.8')
    check('11.2.3 湿面能量余项 W/m²',residual(phi),0)
    check('11.3.1 表面反应通量 mol/(m²·s)',1/(1/.02+1/.08),.016)
    # 反应板以 cosh 的指数表达式计算，用中点积分检查整板消耗和表面通量。
    th=.001*sqrt(4/1e-6)
    eta=(exp(2*th)-1)/(exp(2*th)+1)/th
    ki=.001*4*eta
    cs=.005/(.005+ki)
    rounded('11.3.2 反应有效因子',eta,'0.482')
    rounded('11.3.3 表观反应系数 m/s',ki,'0.001928')
    rounded('11.3.3 表面浓度 mol/m³',cs,'0.722')
    rounded('11.3.3 中面浓度 mol/m³',cs/cosh(th),'0.192')
    rounded('11.3.3 总通量 mol/(m²·s)',ki*cs,'0.001391')
    rounded('11.3.3 电流密度 A/m²',4*96485*ki*cs,'537')
    n=10000
    mass=.004*cs/cosh(th)*fsum(cosh(th*(i+.5)/n) for i in range(n))/n
    check('11.3.3 反应积分与外膜通量',mass,.005*(1-cs),1e-11)
    check('11.3.3 电子计量练习 A/m²',2*96485*.003,578.91)

def layout():
    # 独立 C++ 有限体积及有限元结果，含全部候选与六档网格。每次构建检查来源签名。
    board.verify()
    native=board.read(board.result.read_text())
    d=use('layout')
    places={r['name']:r for r in d['design']}
    assert len(places)==15 and d['n']==[1,2,4,8,16,32] and d['power']==[[0,.6,0],[0,0,.4]]
    assert (d['wall'],d['high'],d['low'],d['w'],d['b'])==(20,10,1,.01,.01)
    with (D/'散热设计复核.csv').open() as f:
        raw={(r['pattern'],int(r['n'])):r for r in csv.DictReader(f)}
    assert len(raw)==90
    A='110/110'
    B='010/111'
    # 对 MATLAB 的实际显示温度场逐格重建守恒。用坐标邻居循环，独立于稀疏矩阵求解。
    def spatial(key,n,temp):
        assert len(temp)==2*n and all(len(row)==3*n for row in temp)
        wall=0.
        residual=[]
        def conduct(y,x):return .1 if key[y//n][x//n]=='1' else .01
        for j,row in enumerate(temp):
            for i,t in enumerate(row):
                c=conduct(j,i)
                p=2*c*(t-20) if i==0 else 0.
                wall+=p
                for u,v in ((j-1,i),(j,i+1),(j+1,i),(j,i-1)):
                    if 0<=u<2*n and 0<=v<3*n:
                        k=conduct(u,v)
                        p+=(t-temp[u][v])*2*c*k/(c+k)
                supply=(.6 if (j//n,i//n)==(0,1) else .4 if (j//n,i//n)==(1,2) else 0.)/n**2
                residual.append(abs(p-supply))
        return wall,max(residual)
    sol={}
    for j,n in enumerate(d['n']):
        values={k:[] for k in ['mean','peak','cold','trace','resid','cell','wall','peakcell','avgcell']}
        for key,p in places.items():
            assert sum(map(sum,p['high']))==4 and '/'.join(''.join(map(str,row)) for row in p['high'])==key
            form=native['FVM',key,n]
            item=raw[key,n]
            values['mean'].append(abs(p['mean'][j]-20-form[0]))
            values['peak'].append(abs(p['peak'][j]-20-form[1]))
            values['cold'].extend([abs(p['out'][j]-1.),abs(form[2]-1.),abs(native['Q1',key,n][2]-1.)])
            values['resid'].extend([abs(float(item['residual_W'])),form[3],native['Q1',key,n][3]])
            for field,s in [('mean_C','mean'),('max_cell_C','peak'),('heat_removed_W','out')]:
                values['trace'].append(abs(p[s][j]-float(item[field])))
            if n in (1,8):
                temp=p['base' if n==1 else 'temp']
                loss,err=spatial(key.split('/'),n,temp)
                values['cell'].append(err)
                values['wall'].append(abs(loss-1.))
                values['peakcell'].append(abs(max(map(max,temp))-p['peak'][j]))
                values['avgcell'].append(abs(fsum(map(fsum,temp))/(6*n*n)-p['mean'][j]))
                if n==8:
                    y,x=p['peakCell']
                    assert abs(temp[y-1][x-1]-p['peak'][j])<1e-10
        for method in ('FVM','Q1'):
            win=tuple(min(places,key=lambda k:native[method,k,n][f]) for f in (0,1))
            sol[method,n]=win
            assert win==(A,B if method=='FVM' or n>1 else '110/011'),(n,method,win)
        assert d['design'][d['A'][j]-1]['name']==A and d['design'][d['B'][j]-1]['name']==B
        desc={'mean':'平均温度差 K','peak':'峰值温度差 K','cold':'三路排热偏差 W','resid':'求解器残差 W','trace':'MATLAB CSV 与 JSON','cell':'逐单元残差 W','wall':'逐面冷端收支 W','peakcell':'场图峰值差 K','avgcell':'场图均温差 K'}
        for k,v in values.items():
            if v:check('12.2 n=%d 15 种最大 '%n+desc[k],max(v),0,1e-8 if k in ('mean','peak') else 2e-10)
    for n,expected in [(1,['29.50','43.40','32.25','36.70','35.72','35.40']),(8,['28.24','44.28','31.23','36.01','35.94','36.24']),(32,['28.22','44.29','31.19','35.97','35.96','36.28'])]:
        numbers=[*native['FVM',A,n][:2],*native['FVM',B,n][:2],native['Q1',B,n][1],native['Q1','110/011',n][1]]
        for t,(v,p) in enumerate(zip(numbers,expected)):
            rounded('12.2.3 n=%d '%n+['A 均值','A 峰值','B 均值','B 峰值','Q1 B 峰值','Q1 110/011 峰值'][t]+' °C',v+20,p)
    for name,delta in [(A,'22.64 28.21 33.60 22.36 26.79 43.40'),(B,'26.78 36.70 36.62 24.32 32.52 36.53')]:
        for j,(t,p) in enumerate(zip(sum(places[name]['base'],[]),delta.split())):
            rounded('12.2.2 '+name+' 格心 %d °C'%(j+1),t,p)
    with (Q/'散热板网格与排法.csv').open('w',encoding='utf-8-sig',newline='') as fp:
        w=csv.writer(fp)
        w.writerow(['独立方法','每块单向格数','平均最低排法','平均温度 °C','峰值最低排法','峰值温度 °C','15 种冷端最大偏差 W'])
        for (method,n),(a,b) in sol.items():
            w.writerow([method,n,a,20+native[method,a,n][0],b,20+native[method,b,n][1],max(abs(native[method,k,n][2]-1) for k in places)])
def special():
    check('12.1.1 两块火积降幅 J·K',400**2+300**2-2*350**2,5000)
    check('12.1.1 两块能量变化 J',2*(350-400)+2*(350-300),0)
    check('12.1.2 火积耗散率 W·K',100*(400-300),10000)
    check('12.1.2 㶲损失率 W',300*100*(1/300-1/400),25)
    check('12.1.3 对流项 K/s',2*10*cos(pi/3),10)
    layout()
    f=lambda x:3*x-.2*x*x
    series('12.3.1 教学关系',[f(t) for t in range(1,7)],[2.8,5.2,7.2,8.8,10.,10.8])
    xs=[1,3,5]
    # 法方程直接消元，核对正文中离均差计算。
    a=(3*sum(x*f(x) for x in xs)-sum(xs)*sum(map(f,xs)))/(3*sum(x*x for x in xs)-sum(xs)**2)
    b=(sum(map(f,xs))-a*sum(xs))/3
    err=lambda x:a*x+b-f(x)
    check('12.3.2 斜率 K/W',a,1.8)
    check('12.3.2 截距 K',b,19/15)
    check('12.3.2 训练残差和',sum(map(err,xs)),0.)
    check('12.3.2 训练加权残差和',sum(x*err(x) for x in xs),0.)
    rounded('12.3.2 验证平均绝对误差 K',(abs(err(2))+abs(err(4)))/2,'0.333')
    rounded('12.3.2 测试误差 K',err(6),'1.267')
    check('12.3.2 基准验证 MAE K',sum(abs(2*t-f(t)) for t in [2,4])/2.,1.)
    loss=lambda w:(max(0.,2*w-1)-1)**2/2
    derivative=(loss(.800001)-loss(.799999))/2e-6
    check('12.3.3 单神经元梯度',derivative,-.80)
    check('12.3.3 一步后输出',2*(.8-.1*derivative)-1,.76)
    u=lambda x:.2+.6*x
    series('12.3.4 线性场边界残差',[u(0),u(1)-1],[.2,-.2])
    v=lambda x:x+.1*x*(1-x)
    check('12.3.4 边界满足但方程失配',(v(0)-2*v(.5)+v(1))/.25,-.2)
    along,cross=(2+8)*.5,2/(1/2+1/8)
    series('12.4.1 主值 W/(m·K)',[along,cross],[5.,3.2])
    rounded('12.4.2 热流偏角 °',degrees(atan(cross/along)),'32.6')
    series('12.4.3 坐标拉伸',[4*2**2/2,4/2],[8.,2.])
    r1,r2,rp=10.,30.,20.
    stretch=(r2-r1)/r2
    circum=rp/((rp-r1)/stretch)
    series('12.4.4 径向和周向主值',[4*stretch/circum,4*circum/stretch],[2.,8.])
    for k,T in [(along,'43.00'),(cross,'44.125')]:
        rounded(f'12.4 跨章任务 λ={k} 温度 °C',20+10*(1/(50*.01)+.01/(k*.01)+.10),T)
    hmin=1/(.01*((43.5-20)/10-.10-.20))
    check('12.4 h 取 0.1 档向上圆整',ceil(hmin*10)/10,48.8)
    assert 20+10*(1/(.01*48.8)+.1+.2)<=43.5<20+10*(1/(.01*48.7)+.1+.2)
    rounded('12.4 h 下限 W/(m²·K)',1/(.01*((43.5-20)/10-.10-.20)),'48.78')
def extraDevice():
    import subprocess
    def test(k,x,y):rounded('10.'+k,x,y)
    def seq(k,a,b):
        b=b.split();assert len(a)==len(b)
        for n,(u,v) in enumerate(zip(a,b),1):test(k+' · '+str(n),u,v)
    ri=(1/500+.0002)/.5
    ho=1/(1/25+.0004);ro=1/(ho*2*.8)
    r=ri+.0006+ro;ideal=1/(ri+.0006+1/(2*ho))
    seq('1.4 污垢肋管',[ri,ro,r,1/r,1/(2*r),2/r,ideal,100*(ideal*r-1),100*ro/r],'0.0044 0.02525 0.03025 33.06 16.53 66.12 39.68 20 83')
    assert 1/1200 < 1/600
    seq('2.4 横流速度与动压比',[.024/.020,.024/.012,(.020/.012)**2],'1.2 2.0 2.78')
    # 从单壳程效能独立反解 kA，再由能量守恒与纯逆流端差重建 F。
    # 令冷侧 C = 1、入口温差 = 1。热侧 C = 1/R，负荷数值等于 P。
    def corr(p,r):
        if not p or not r:return 1.
        c=min(r,1/r);e=p*max(r,1);d=hypot(1,c)
        n=2*atanh(d*e/(2-(1+c)*e))/d
        lm0=1-p if r==1 else (p*(1-r)/log((1-p*r)/(1-p)))
        return e/(n*lm0)
    rs=[.2,.5,1,1.5,2,4]
    data=['0.998 0.990 0.981 0.842 0.901','0.995 0.972 0.942 0.670 0.764','0.989 0.921 0.802 0.501 0.586','0.982 0.803 0.401 0.465','0.972 0.335 0.382','0.813 0.202 0.219']
    pmax=lambda r:(1+r-hypot(1,r))/r
    for r,table in zip(rs,data):
        m=pmax(r)
        p8=bisect(lambda p:corr(p,r)-.8,.1*m,.9999*m)
        seq('3.3 单壳程 R='+str(r),[corr(p,r) for p in [.2,.4,.5] if p<m]+[p8,m],table)
    f=corr(.5,1);assert .6>pmax(1)
    seq('3.4 等热容量流率',[f,40*f,40000/(500*40*f)],'0.8023 32.09 2.49')
    # 独立用 exp、双曲函数计算，和正文 JavaScript 的 log1p/expm1 对齐。
    def effective(m,n,c):
        if n==0:return 0
        if c==0:return 1-exp(-n)
        if m==0:
            if c==1:return n/(1+n)
            return 2/((1+c)+(1-c)/tanh(.5*n*(1-c)))
        if m==1:return 1-exp((exp(-c*n**.78)-1)*n**.22/c)
        if m==2:return 1-exp((exp(-c*n)-1)/c)
        if m==3:return (1-exp((exp(-n)-1)*c))/c
        if m==4:
            d=hypot(1,c);b=exp(-d*n)
            return 2*(1-b)/((1+c)*(1-b)+d*(1+b))
        return (1-exp(-(1+c)*n))/(1+c)
    def exactCross(n,c):
        # 两方向连续能量平衡的积分解。I0 用幂级数，积分用复合 Simpson。
        def at(v):
            t=v*v/(4*c*n)
            g=sum((v/2)**(2*j)/factorial(j)**2 for j in range(24))
            return (1+n-t)*exp(-t)*v*g
        h=2*n*sqrt(c)/512
        s=h/3*sum(w*at(i*h) for i,w in enumerate([1]+[4 if j%2 else 2 for j in range(1,512)]+[1]))
        return 1/c-exp(-c*n)*s/(2*(c*n)**2)
    inv=lambda m,e,c:bisect(lambda x:effective(m,x,c)-e,0,20)
    n=inv(1,.5,.5);dt=20/log(1.5)
    seq('3.5 叉流两侧不混合',[n,40/n,40/n/dt],'0.8583 46.60 0.945')
    es=[effective(j,2,.5) for j in range(6)];e=es[4];q=80*e
    seq('4.6 一壳两管程',[hypot(1,.5),e,q,100-q/2,20+q],'1.118 0.6931 55.45 72.28 75.45')
    seq('4.6 两种混合侧',[1-exp(-2),es[3],es[3]*80,es[2],es[2]*80],'0.8647 0.7020 56.16 0.7175 57.40')
    ex=exactCross(2,.5)
    seq('4.6 双不混合近似',[es[1],ex,es[1]-ex],'0.7388 0.7324 0.00635')
    for c,t in [(.5,'1 1 0.8647 0.7869 0.7639 0.6667'),(1.,'1 1 0.6321 0.6321 0.5858 0.5000')]:
        seq('4.6 上限 c='+str(c),[effective(i,1e14,c) for i in range(6)],t)
    seq('4.7 反算',[inv(0,.6,.5),2*inv(0,.6,.5),2/.6-1.5,inv(4,.6,.5),2*inv(4,.6,.5),effective(1,1,.5),es[1],inv(1,.6,.5),2*inv(1,.6,.5)],'1.1192 2.24 1.8333 1.2677 2.54 0.545 0.739 1.2070 2.41')
    # 同源 JS 只给出曲线坐标与反算值，预期值由上面的 Python 物理关系独立计算。
    js=(S/'设备关系.js').read_text()+"""
const out={fc:HX.ratios.map(r=>HX.chart(r)),curves:[],inv:[],checks:[]};
for(let m=0;m<6;m++){
 for(let c of [.5,1])out.curves.push([m,c,HX.ntu(m,c)])
 for(let c of [0,.1,.5,1-1e-11,1])for(let k of [.01,.5,.91]){
  let e=k*HX.top(m,c);out.inv.push([m,c,e,HX.inv(m,e,c)])}
}
for(let r of [0,1-1e-12,1,1+1e-12])out.checks.push(HX.f(.5,r))
console.log(JSON.stringify(out))"""
    doc=json.loads(subprocess.check_output(['node','-e',js],text=True))
    assert len(doc['fc'])==6 and len(doc['curves'])==12 and len(doc['inv'])==90
    series('10.3 近等热容量流率连续性',doc['checks'],[1,f,f,f])
    for r,a in zip(rs,doc['fc']):
        assert len(a)==181 and all(0<=x<pmax(r) for x,y in a)
        series('10.3 曲线 R='+str(r),[y for x,y in a],[corr(x,r) for x,y in a],5e-8)
        assert all(a[j][0]<a[j+1][0] and a[j][1]>a[j+1][1] for j in range(180))
    for m,c,a in doc['curves']:
        assert len(a)==151 and a[0][0]==0 and a[-1][0]==6
        series(f'10.4 曲线 {m} · c={c}',[y for x,y in a],[effective(m,x,c) for x,y in a],2e-12)
        assert all(a[j][0]<a[j+1][0] and a[j][1]<a[j+1][1] for j in range(150))
    series('10.4 反算式回代 JS 与独立式',[effective(m,x,c) for m,c,e,x in doc['inv']],[e for m,c,e,x in doc['inv']],1e-11)
    # 线性 cp 的焓积分有独立二次解。校核用 LMTD 余量求根，不靠效能式。
    h=lambda t:(t-20)*(.90+.001*(t-20))
    def area(t):
        q=h(t);a=120-t;b=120-q/2-20
        return 1000*q*log(b/a)/((300+t-20)*(b-a))
    t=20+(sqrt(.9**2+4*.001*60)-.9)/.002
    seq('5.3 独立焓差积分',[t,300+t-20,(t-50)/log(70/(120-t)),area(t)],'82.35 362.35 52.17 3.17')
    u=bisect(lambda t:area(t)-3.5,55,99)
    seq('5.4 由 LMTD 解油出口',[u,h(u),120-h(u)/2,h(u)/(u-20)],'85.56 63.30 88.35 0.96556')
    for mode,tests in [('设计',['80.000 50.000 0.96000 82.500','82.500 51.250 0.96250 82.338','82.338 51.169 0.96234 82.348','82.348 51.174 0.96235 82.347']),('校核',['80.000 360.00 1.3125 62.694 85.306','85.306 365.31 1.3245 63.273 85.547','85.547 365.55 1.3251 63.299 85.558','85.558 365.56 1.3251 63.300 85.558'])]:
        x=80.
        for j,target in enumerate(tests):
            b=(x+20)/2;C=h(x)/(x-20);k=300+2*(b-20)
            N=k*3.5/(C*1000);e=effective(0,N,C/2)
            q=60 if mode=='设计' else e*C*100
            nx=20+q/C
            seq(f'5 {mode} 第 {j+1} 轮',[x,b,C,nx] if mode=='设计' else [x,k,N,q,nx],target)
            if j==0 and mode=='校核':test('5.4 首轮效能',e,'0.6531')
            x=nx
        check('10.5 '+mode+'迭代收敛',x,t if mode=='设计' else u,.001)
    seq('6.4 等泵功与等压降',[2**(-1/3),1.30*2**(-.8/3),2**(-.5),1.30*2**(-.4)],'0.794 1.081 0.707 0.985')
    check('10.6.5 临界半径 mm',1000*.04/10,4.)
    for i,d in enumerate(['50.70 54.70 40.17','34.51 38.51 29.15','28.00 32.00 25.57','24.38 28.38 23.88']):
        b=.04+.02*i
        Ts=bisect(lambda T:2*pi*.04*(180-T)/log(b/.02)-2*pi*b*10*(T-20),20,180)
        q=2*pi*b*10*(Ts-20)
        seq('6.5 独立解外表面温度 '+str(i+1),[q,q+4,Ts],d)
        assert (q+4<=35 and Ts<=40)==(i>=2)

if __name__=='__main__':
    radiation()
    extraRadiation()
    exchanger()
    extraDevice()
    diffusion()
    special()
    save()

