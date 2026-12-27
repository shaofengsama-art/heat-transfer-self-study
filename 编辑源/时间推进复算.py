"""独立于网页的周期网格复算。两种欧拉法按离散模态求和，时间精确值用泊松加权随机游走。"""
from pathlib import Path
import math,subprocess,json,csv
S=Path(__file__).resolve().parent
out=S.parent/'核验'
N=12
def ref(initial,z):
 # exp[z(P+P⁻¹−2I)] 的级数，P 为循环移位。仅保留相对 50 °C 的温差。
 w=math.exp(-2*z)
 a=initial[:];r=[0.]*N;weights=0
 for k in range(96):
  for i in range(N):r[i]+=w*a[i]
  weights+=w
  a=[(a[j-1]+a[(j+1)%N])/2 for j in range(N)]
  w*=2*z/(k+1)
 assert abs(weights-1)<4e-15
 return [50+v for v in r]
def modal(initial,F,n,implicit):
 # 初值先按余弦和正弦两组实系数投影。平移不变的循环差分矩阵被同时对角化。
 vals=[50.]*N
 for k in range(N):
  phi=2*math.pi*k/N
  z=4*F*math.sin(phi/2)**2
  g=(1+z)**(-n) if implicit else (1-z)**n
  for f in [math.cos,math.sin]:
   coef=sum(v*f(phi*i) for i,v in enumerate(initial))/N
   for i in range(N):vals[i]+=coef*f(phi*i)*g
 return vals
def main():
 js="""const run=require('./时间推进.js');let out={}
for(const f of [.25,.5,.6])for(const p of ['wave','spot'])out[p+f]=run(f,p)
for(const [f,p] of [[-1,'wave'],[NaN,'spot'],[.25,''],[0,'wave']]){
 try{run(f,p);throw Error('未拒绝越界参数')}catch(e){if(!(e instanceof RangeError))throw e}
}
console.log(JSON.stringify(out))"""
 book=json.loads(subprocess.check_output(['node','-e',js],cwd=S,text=True))
 assert len(book)==6
 rows=[];maxerr=0;maxres=0;maxbal=0;truth={}
 for mode in ('wave','spot'):
  v=[1 if (mode=='wave' and i%2==0) or i==0 else -1 if mode=='wave' else 0 for i in range(N)]
  last=[]
  for f in (.25,.5,.6):
   tag=mode+str(f);calc=book[tag]
   step=f*.01**2/1e-5
   assert len(calc)==1+round(60/step) and calc[-1]['t']==60
   truth[tag]=[]
   for n,state in enumerate(calc):
    t=n*step;z=1e-5*t/.01**2
    assert state['n']==n and abs(t-state['t'])<2e-13
    data={'explicit':modal(v,f,n,False),'implicit':modal(v,f,n,True),'exact':ref(v,z)}
    truth[tag].append(dict(n=n,t=round(t,3),**data))
    for name,vals in data.items():
     T=state[name]
     assert len(T)==N and all(math.isfinite(x) for x in T)
     maxbal=max(maxbal,abs(sum(T)-600-sum(v)))
     if name!='explicit' or f<=.5:
      assert min(T)>=50+min(v)-1e-11 and max(T)<=50+max(v)+1e-11
     for i,x in enumerate(T):
      diff=abs(x-vals[i])
      if mode=='wave':
       factor={'explicit':(1-4*f)**n,'implicit':(1+4*f)**(-n),'exact':math.exp(-4*z)}[name]
       assert abs(x-(50+v[i]*factor))<2e-11
      if n and name!='exact':
       w=T if name=='implicit' else calc[n-1][name]
       res=x-calc[n-1][name][i]-f*(w[i-1]-2*w[i]+w[(i+1)%N])
       maxres=max(maxres,abs(res))
      maxerr=max(maxerr,diff)
      rows.append([mode,f,n,round(t,3),i,name,'%.15g'%vals[i],'%.15g'%x,'%.4g'%diff])
   last.append(calc[-1]['exact'])
  assert all(max(abs(a-b) for a,b in zip(s,last[0]))<1e-12 for s in last)
 assert max(maxerr,maxbal,maxres)<2e-11
 assert len(rows)==3528
 with (out/'时间推进复算.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(['初温','F','步数','秒','节点','方法','独立温度°C','网页温度°C','绝对差K']);w.writerows(rows)
 (out/'时间推进基准.json').write_text(json.dumps(truth,separators=(',',':')))
 stat={'工况':len(book),'时间层':sum(map(len,book.values())),'温度值':len(rows),'最大差K':maxerr,'最大离散残差K':maxres,'节点温度和最大漂移K':maxbal}
 (out/'时间推进复核.json').write_text(json.dumps(stat,ensure_ascii=False,indent=2))
 print(stat)
if __name__=='__main__':main()
