"""运行真实 JS 计算模块，用独立的标准库算法作基准，不依赖联网、NumPy 或浏览器。"""
import math as m,json,subprocess,csv
from pathlib import Path
from functools import lru_cache
from itertools import product
S=Path(__file__).resolve().parent
A=S.parent/'核验'
def integrate(f,x,y,n=360):
    if x==y:return 0.
    dx=(y-x)/n
    return dx/3*m.fsum([f(x),f(y)]+[(4 if i%2 else 2)*f(x+i*dx) for i in range(1,n)])
def zero(f,l,r):
    a=f(l);assert a*f(r)<=0
    for _ in range(80):
        x=(l+r)/2
        if a*f(x)>0:l=x
        else:r=x
    return (l+r)/2
# 辐射积分：从普朗克常数等积分得到 σ，累计量不采用读者版的级数展开。
hp=6.62607015e-34;kb=1.380649e-23;c=299792458
sigma=2*m.pi**5*kb**4/(15*hp**3*c**2)
c2=hp*c/kb*1e6
def x(u):return min(110,c2/u) if u else 110
def part(a,b):
    return 15/m.pi**4*integrate(lambda t:t**3/m.expm1(t) if t else 0,x(b),x(a),9000)
def band(t,lo,hi):
    q=part(t*lo,t*hi)
    return dict(f1=part(0,t*lo),f2=part(0,t*hi),part=q,power=q*sigma*t**4)
def screen(hot,cold,e1,e2,left,right,free,h=0):
    # 在 q 上二分，分别从冷端逆推两段温差。不使用 JS 中的屏温权重表达式。
    def solve(use):
        r=1/e1+1/e2-1
        if use:r+=1/left+1/right-1
        def residual(q):return (cold+(q/h if free else 0))**4+r*q/sigma-hot**4
        q=zero(residual,0,2*sigma*hot**4)
        return q,cold+(q/h if free else 0)
    q0,t0=solve(False);q,t=solve(True)
    ts=(t**4+(1/right+1/e2-1)*q/sigma)**.25
    return dict(bare=t0,shielded=t,drop=t0-t,q0=q0,q=q,ts=ts,cut=(q0-q)/q0)
# 由第一定律和流型正算反推设计点。可逆上限、顺流/逆流等温差、Cr→0/1 均另算。
def effect(flow,n,c):
    if not c:return 1-m.exp(-n)
    if flow==0:
        if c==1:return n/(1+n)
        # 近 1 处对 (exp((1−c)n)−1)/(1−c) 展开。
        y=1-c
        w=m.expm1(n*y)/y
        return w/(1+w)
    if flow==1:return -m.expm1(n**.22*m.expm1(-c*n**.78)/c)
    if flow==2:return 1-m.exp((m.exp(-n*c)-1)/c)
    if flow==3:return (1-m.exp(c*(m.exp(-n)-1)))/c
    if flow==4:
        z=m.sqrt(1+c*c)
        v=m.exp(-n*z)
        return 2*(1-v)/((1+c)*(1-v)+z*(1+v))
    assert flow==5
    return (1-m.exp(-(1+c)*n))/(1+c)
def heat(mode,phase,th,tc,ch,cc,m,ua=0,oh=0,oc=0,target=0):
    flow=m
    if phase==1:ch=float('inf');oh=th
    elif phase==2:cc=float('inf');oc=tc
    if mode==1 and not phase:ch=cc*(oc-tc)/(th-oh)
    cm=min(ch,cc);cr=cm/max(ch,cc)
    if mode==0:n=ua/cm
    if mode==1:target=(ch*(th-oh) if phase==2 else cc*(oc-tc))/(cm*(th-tc))
    if mode!=0:n=zero(lambda v:effect(flow,v,cr)-target,1e-10,80.)
    e=effect(flow,n,cr);q=e*cm*(th-tc)
    oh=th-q/ch;oc=tc+q/cc
    a,b=(th-tc,oh-oc) if flow==5 else (th-oc,oh-tc)
    # 对数平均也等于 ∫ a^x b^(1−x) dx，避免两数接近时直接相减。
    lm=integrate(lambda x:a**x*b**(1-x),0,1,1200)
    mean=q/(n*cm);f=mean/lm
    if not cr:limit=1
    else:
        from math import exp,sqrt
        limit=[1,1,1-exp(-1/cr),(1-exp(-cr))/cr,2/(1+cr+sqrt(1+cr*cr)),1/(1+cr)][flow]
    return dict(oh=oh,oc=oc,q=q,ua=n*cm,cm=cm,cr=cr,e=e,limit=limit,n=n,a=a,b=b,lm=lm,f=f,mean=mean)
# 圆柱的贝塞尔函数用角积分计算，三种几何的系数均从初始场正交投影积分得到。
@lru_cache(None)
def cyl(j,z):
    return integrate(lambda u:m.cos(j*u-z*m.sin(u)),0,m.pi,80)/m.pi
@lru_cache(None)
def rootcoef(g,b):
    if g==0:fun=lambda y:y*m.tan(y)-b
    if g==1:fun=lambda y:y*cyl(1,y)/cyl(0,y)-b
    if g==2:fun=lambda y:1-y/m.tan(y)-b
    z=zero(fun,1e-10,[m.pi/2,2.40482555769577,m.pi][g]-1e-10)
    def phi(x):
        if g==0:return m.cos(z*x)
        if g==1:return cyl(0,z*x)
        return m.sin(z*x)/(z*x) if x else 1
    u=integrate(lambda y:y**g*phi(y),0,1,640)
    v=integrate(lambda y:y**g*phi(y)**2,0,1,640)
    return z,u/v,phi(1),(g+1)*u
def transient(g,h,k,L,L2,a,time,initial,air):
    def unit(kind,r):
        bi=h*r/k;fo=a*time/r**2
        lc=r/(kind+1)
        d=dict(bi=bi,fo=fo,lc=lc,bic=bi/(kind+1))
        if time==0 or initial==air:return dict(d,method=0,uc=1,um=1,us=1)
        if bi<=.1+1e-14:
            u=m.exp(-(kind+1)*bi*fo)
            return dict(d,method=1,uc=u,us=u,um=u,t0=k*r/(a*h*(kind+1)))
        if fo<=.2+1e-14:return dict(d,method=3)
        z,c,s,av=rootcoef(kind,bi)
        u=c*m.exp(-z*z*fo)
        if u>1:return dict(d,method=3)
        return dict(d,method=2,beta=z,coef=c,uc=u,us=u*s,um=u*av)
    factors=[unit(1,L),unit(0,L2)] if g==3 else [unit(g,L)]
    if any(o['method']==3 for o in factors):return dict(parts=factors)
    def value(k):
        t=initial
        for f in factors:t=air+(t-air)*f[k]
        return t
    return dict(parts=factors,center=value('uc'),mean=value('um'),surface=value('us'),ratio=m.prod(f['uc'] for f in factors))
jobs=[]
def add(name,params,ok=True):
    jobs.append(dict(fn=name,input=params,ref=globals()[name](**params) if ok else None))
for t,lo,hi in [(300,8,13),(600,8,13),(5778,.38,.76),(1000,0,3),(1300,.8,1.8),(320,20,350),(300,250,600),(300,1000,1010),(100,.1,1),(1000,5,5.0001),(2500,0,8000),(430,0,10)]:
    add('band',dict(t=t,lo=lo,hi=hi))
for free,ends,faces in product([0,1],[(1.,1.),(.84,.47)],[(1.,1.),(.1,.1),(.1,.5),(.5,.1),(.025,.045)]):
    add('screen',dict(free=free,hot=500,cold=300,e1=ends[0],e2=ends[1],left=faces[0],right=faces[1],h=10))
for flow,mode,(phase,ch,cc) in product(range(6),range(3),[(0,2,1),(0,1,1),(0,1,2),(0,1.0000000001,1),(1,1,2),(2,2,1)]):
    v=dict(m=flow,phase=phase,mode=mode,th=100,tc=20,ch=ch,cc=cc)
    if mode==0:v['ua']=2.5
    elif mode==1:
        v['oh']=80 if not phase else 65
        v['oc']=20+(100-v['oh'])*ch/cc if not phase else 65
    else:v['target']=.45
    add('heat',v)
for g,b,fo in product(range(4),[.01,.10,.1001,.5,1.,7.,100.],[0.,.05,.2,.21,.5,2.]):
    add('transient',dict(g=g,h=100*b,k=2,L=.02,L2=.01,a=1e-6,time=400*fo,initial=100,air=20))
for g in range(4):
    add('transient',dict(g=g,h=100,k=2,L=.02,L2=.02,a=1e-6,time=200,initial=-10,air=40))
invalid={'transient':[dict(h=0),dict(k=-1),dict(L=0),dict(a=0),dict(time=-1),dict(initial=-300),dict(g=3,L2=0)],'heat':[dict(tc=120),dict(cc=-1),dict(ua=0),dict(mode=2,target=1),dict(mode=2,m=4,target=.95),dict(mode=1,oh=110,oc=60),dict(mode=2,m=5,target=.9)],'screen':[dict(hot=300),dict(cold=-200),dict(left=0),dict(right=1.1),dict(free=1,h=0)],'band':[dict(lo=20),dict(t=-5),dict(lo=8,hi=8),dict(lo=-.1)]}
for name,sets in invalid.items():
    it=next(j['input'] for j in jobs if j['fn']==name)
    for changes in sets:add(name,{**it,**changes},False)
def flatten(item,prefix=''):
    if isinstance(item,(dict,list)):
        for key,value in (item.items() if isinstance(item,dict) else enumerate(item)):
            yield from flatten(value,(prefix+'.' if prefix else '')+str(key))
    else:yield prefix,item
def compare():
    js='\n'.join((S/f).read_text() for f in ['设备关系.js','随堂计算.js'])
    js+="""
const input=JSON.parse(require('fs').readFileSync(0,'utf8'))
console.log(JSON.stringify(input.map(({fn,input})=>{try{return HeatTools[fn](input)}catch(e){if(e instanceof RangeError)return {invalid:e.message};throw e}})))
"""
    out=json.loads(subprocess.run(['node','-e',js],input=json.dumps([dict(fn=q['fn'],input=q['input']) for q in jobs]),text=True,capture_output=True,check=True).stdout)
    assert len(out)==len(jobs)
    counts={};bad=0;maxerr=0
    with (A/'随堂计算复算.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f);writer.writerow('组号 模块 输入 检验量 独立计算 随堂计算 绝对差 允许差'.split())
        for i,(test,result) in enumerate(zip(jobs,out),1):
            name=test['fn'];ref=test['ref']
            if ref is None:
                assert 'invalid' in result,(i,name,test,result)
                bad+=1
                writer.writerow([i,name,json.dumps(test['input']),'输入保护','应拒绝',result['invalid'],0,0])
                continue
            expected=dict(flatten(ref));observed=dict(flatten(result))
            assert set(expected)==set(observed),(i,test,result)
            for k,xv in expected.items():
                y=observed[k];tol=0 if k.endswith('method') else max(2e-9,abs(xv)*1e-8)
                assert y is not None and m.isfinite(y) and abs(xv-y)<=tol,(i,name,test['input'],k,xv,y,tol)
                err=abs(xv-y);maxerr=max(maxerr,err/max(1,abs(xv)))
                writer.writerow([i,name,json.dumps(test['input']) if k==next(iter(expected)) else '',k,xv,y,err,tol])
                counts[name]=counts.get(name,0)+1
    assert bad==sum(map(len,invalid.values()))
    print('随堂计算',len(jobs),'组',counts,'有效数值',sum(counts.values()),'无效输入拒绝',bad,'最大 |差|/max(1,|基准|)',maxerr)
    (A/'随堂基准.json').write_text(json.dumps(jobs,ensure_ascii=False))
if __name__=='__main__':compare()
