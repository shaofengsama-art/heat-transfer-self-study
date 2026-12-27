"""标准库复核编辑源、纸电两端实际表格与模型关系。数据源重算另见 物性取数.py。
经验量级是来源给定值，通过核对底表、单位、范围与导出实现验收，不当成理论常数。"""
import math as m, csv, hashlib, json, re
from 附录表 import S, data, solid, surfaces, fouling, kvals
B=S.parent;A=B/'核验'
results=[]
def check(k,calc,y,limit):
 assert m.isfinite(calc) and abs(calc-y)<=limit,(k,calc,y,limit)
 results.append([k,repr(calc),repr(y),limit,abs(calc-y)])
def number(k,x,t):
 v=float(t)
 e=len(t.split('.')[-1]) if '.' in t else 0
 check(k,x,v,.5000001*10**(-e))
def table_source(k):
 html=(B/'开始学习.html').read_text()
 draft=(B/'印刷底稿/主教材.html').read_text()
 def block(h):
  a=h.index('<div class="apage" id="ref-b'+str(k)+'">')
  b=h.index('</section>',a)
  if k<6:b=h.index('<div class="apage" id="ref-b'+str(k+1)+'">',a)
  return h[a:b]
 one=block(html)
 assert one==block(draft)
 clean=lambda txt:re.sub(r'<[^>]+>|\s+','',txt)
 return [[[clean(cell) for cell in re.findall(r'<td>(.*?)</td>',tr,re.S)] for tr in re.findall('<tr>(.*?)</tr>',body,re.S)] for body in re.findall('<tbody>(.*?)</tbody>',one,re.S)]
def checkset(k,x,vals):
 assert len(x)==len(vals),(k,x,vals)
 for j,(a,b) in enumerate(zip(x,vals)):number(k+' · '+str(j+1),a,b)
def simpson(f,a,b,n=480):
 h=(b-a)/n
 return (h/3)*(f(a)+f(b)+m.fsum((4 if j%2 else 2)*f(a+j*h) for j in range(1,n)))
def check_tables():
 sigs=json.loads((S/'追溯/物性数据标识.json').read_text())
 for i,seq in [(1,solid),(4,surfaces),(6,fouling+kvals)]:
  assert sigs['表'+str(i)]==hashlib.sha256(json.dumps(seq,ensure_ascii=False).encode()).hexdigest()
 for sn in ['常压干空气','液汽共存','函数与辐射','三几何首根']:
  assert hashlib.sha256((S/'追溯'/(sn+'.csv')).read_bytes()).hexdigest()==sigs[sn]
 b1,=table_source(1)
 assert len(b1)==len(solid)==15
 for row,(mat,d,cp,k) in zip(b1,solid):
  assert row[0]==mat.replace(" ","")
  checkset('B1 '+mat,[d,cp,k],row[1:4])
  # 以 1 cm 厚平壁的导热与储能时间尺度反算 a（单位 mm²/s）。
  time=(d*cp*.01)*(.01/k)
  value=1e2/time
  check('B1 '+mat+' 扩散率',value,float(row[4]),.5001*10**(m.floor(m.log10(value))-3))
 b2,legacy=table_source(2)
 assert len(b2)==10 and len(legacy)==9
 for row,(t,d,cp,k,mu,pr) in zip(b2,data('常压干空气')):
  T=t+273.15
  checkset('B2 空气 '+str(t),[t,d,cp,k*1e3,mu*1e6,mu*1e6/d,k*1e6/(d*cp),cp*mu/k],row)
  check('B2 原始 Pr '+str(t),pr,cp*mu/k,1e-12)
  check('B2 理想气体 ρ 相对偏差 '+str(t),d*T*287.05/101325,1.,.002)
  check('B2 萨瑟兰 μ 相对偏差 '+str(t),mu*(T+110.4)/(1.458e-6*T**1.5),1.,.035)
 for row,base in zip(legacy,[(20,25),(101325,100000),(1.205,997.047013),(1005,4181.44618),(.0259,.607198237),(18.1,889.996774),(15.06,.8926),(21.4,.14564),(.703,6.129)]):
  checkset('B2 原题设 '+row[0],base,row[1:])
 b3,g=table_source(3)
 assert len(b3)==len(g)==6
 for l,v,row in zip(b3,g,data('液汽共存')):
  t,p,d,cp,k,mu,h,s,dg,cg,kg,mg=row;tag='B3 '+str(t)+' °C'
  checkset(tag+' 水',[t,p/1e3,d,cp,k,mu*1e6,cp*mu/k],l)
  checkset(tag+' 潜热、表面张力和蒸气',[t,h/1e3,s*1e3,dg,cg,kg*1e3,mg*1e6],v)
  T=t+273.15
  # IAPWS SR1-86(1992) 饱和线辅助方程和 Clapeyron，不调用取数时的 Water 模型。
  def sat(T):
   z=1-T/647.096
   power=lambda aa,nn:m.fsum(a*z**n for a,n in zip(aa,nn))
   p=22.064e6*m.exp(647.096/T*power([-7.85951783,1.84408259,-11.7866497,22.6807411,-15.9618719,1.80122502],[1,1.5,3,3.5,4,7.5]))
   dl=322*(1+power([1.99274064,1.09965342,-.510839303,-1.75493479,-45.5170352,-6.74694450e5],[1/3,2/3,5/3,16/3,43/3,110/3]))
   dv=322*m.exp(power([-2.0315024,-2.68302940,-5.38626492,-17.2991605,-44.7586581,-63.9201063],[2/6,4/6,8/6,18/6,37/6,71/6]))
   return p,dl,dv
  pr,dl,dv=sat(T)
  for a,b,k0 in [(p,pr,'饱和压'),(d,dl,'液体密度'),(dg,dv,'蒸气密度')]:
   check(tag+k0+' 辅助式相对偏差',a/b,1.,.0003)
  law=T*(1/dg-1/d)*(sat(T+.001)[0]-sat(T-.001)[0])/.002
  check(tag+' 克拉珀龙潜热相对偏差',law/h,1.,.0008)
  check(tag+' 张力',s,.2358*(1-T/647.096)**1.256*(1-.625*(1-T/647.096)),1e-12)
 b4,=table_source(4)
 assert len(b4)==len(surfaces)==10
 for row,original in zip(b4,surfaces):
  assert row==[s.replace(' ','') for s in original],row
  for rr in row[1:3]:
   v=[float(x) for x in rr.split('–')]
   assert v==sorted(v) and 0<=min(v)<=max(v)<=1
 checkset('B4 水面吸收比',[1-.10,1-.03],b4[-1][2].split('–'))
 b5,root=table_source(5)
 assert len(b5)==7 and len(root)==11
 c2=6.62607015e-34*299792458/1.380649e-23*1e6
 for i,(eta,ev,u,f) in enumerate(data('函数与辐射')):
  check('B5 误差函数积分 '+str(eta),2/m.sqrt(m.pi)*simpson(lambda x:m.exp(-x*x),0,eta,2048),ev,1e-11)
  low=c2/u
  # 展开 1/(e^x−1) 后逐项求解析积分，不用取数的数值积分算法。
  j=m.fsum(m.exp(-n*low)*(low**3/n+3*low**2/n**2+6*low/n**3+6/n**4) for n in range(1,40))*15/m.pi**4
  check('B5 黑体累积 '+str(u),j,f,2e-12)
  v=b5[i%7];z=2*(i//7)
  checkset('B5 函数行 '+str(i+1),[eta,ev,u,f],v[z:z+2]+v[4+z:6+z])
 for d,row in zip(data('三几何首根'),root):
  B0,p,c,b=d;checkset('B5 首根 '+str(B0),d,row)
  assert 0<p<m.pi/2 and 0<c<2.40483 and 0<b<m.pi
  j0=simpson(lambda x:m.cos(c*m.sin(x)),0,m.pi)/m.pi
  j1=simpson(lambda x:m.sin(c*m.sin(x))*m.sin(x),0,m.pi)/m.pi
  for name,e in [('平板',p*m.sin(p)-B0*m.cos(p)),('长柱',c*j1-B0*j0),('球',(1-B0)*m.sin(b)-b*m.cos(b))]:
   check('B5 '+name+' 首根残差 '+str(B0),e,0,2e-9)
 ftab,ktab=table_source(6)
 assert len(ftab)==len(ktab)==6
 for row,(title,x,y) in zip(ftab+ktab,fouling+kvals):
  assert row[0]==title and y>x>0
  checkset('B6 '+title,[x,y],row[1:])
 for name,x,y in kvals:assert f'{name}~{x}–{y}' in (S/'10.txt').read_text()
def save():
 with (A/'工程简表复算.csv').open('w',encoding='utf-8-sig',newline='') as f:
  writer=csv.writer(f)
  writer.writerow(['内容','计算值','表值或对照','绝对容差','绝对差'])
  writer.writerows(results)
 print('附录 B 六组表，纸电底稿同值，复算及对照',len(results),'项')
if __name__=='__main__':
 check_tables()
 save()
