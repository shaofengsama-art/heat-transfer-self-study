"""装置旁的多工况数据。保留模型输出精度，最后才按版面舍入。"""
import json
from pathlib import Path
from html import escape
S=Path(__file__).resolve().parent
captions={};films={};media={}
for segment in (S/'物理图版'/'分镜.txt').read_text().split('#')[1:]:
 head,*parts=segment.strip().splitlines()
 k,name,total,poster,title,sec=head.split('|')
 marks=[r.split('|') for r in parts]
 assert all(len(r)==4 and all(r) for r in marks)
 captions[k]=[(int(t),text) for t,_,_,text in marks]
 films[k]=(int(total),int(poster),[(int(t),label) for t,label,_,_ in marks])
 media[k]=name+'.mp4'
def readings(k):
 d=json.loads((S/'物理图版'/'工况'/(k+'.json')).read_text())
 fmt=lambda x:f'{x:.2f}'
 if k=='oven':
  return ['时刻 / min','受热面 / °C','深 1 cm / °C','深 2 cm / °C'],[[i,*row] for i,row in enumerate(d['T'])],'同一行横向求温度梯度，同一列纵向求时间变化率。表中为教学设定值。'
 if k=='cup':
  return ['漏热 / W','储能增量 / J','温升 / K','终温 / °C'],list(zip(d['loss'],d['stored'],d['rise'],d['final'])),'电源均输入 10800 J。漏热越大，留在杯与水中的能量越少。'
 if k=='touch':
  return ['样品初温 / °C','金属接触处 / °C','木料接触处 / °C'],[[t,*map(fmt,v)] for t,v in zip(d['sample'],d['interface'])],'界面温度介于两侧初温之间。模拟皮肤初温均为 33 °C，短时理想接触。'
 if k=='vacuum':
  return ['气体工况','对流 / W','净辐射 / W','所需电功率 / W'],[[s,q,fmt(d['rad']),fmt(p)] for s,q,p in zip(['空气 300 K','高真空','空气 330 K'],d['conv'],d['required'])],'向外为正，负值表示气体在给板供热。电源只需补足净损失。'
 if k=='wall':
  return ['室外 h₂','内壁 / °C','外壁 / °C','q / (W/m²)','整墙 / W'],[[h,fmt(t[1]),fmt(t[2]),fmt(q),fmt(p)] for h,t,q,p in zip(d['h'],d['temps'],d['q'],d['power'])],'h₂ 的单位为 W/(m²·K)。两股空气保持 24 °C、4 °C。核对整墙功率是否为 q 的数值乘 8。'
 if k=='wire':
  return ['包层厚度 / mm','外半径 / mm','散热 / (W/m)'],[[round(d['radius'][j]-2,3),d['radius'][j],fmt(d['q'][j])] for j in [0,2,3,4,5]],'厚 2 mm 附近散热最大。厚约 7.843 mm 才回到裸线水平。图中只有裸线、2 mm 与 10 mm 三根，其他行是计算对照。'
 if k=='fin':
  return ['肋片数','裸底 / W','各肋合计 / W','总功率 / W'],[[n,fmt(p-q),fmt(q),fmt(p)]for n,p,q in zip(d['count'],d['power'],d['side'])],'裸底面积随肋片数改变。每装一片肋，新增肋面散热，还要从裸板功率中减去肋根占地原本的散热。'
 if k=='square':
  return ['距左边 / cm','距底边 / cm','网格值 / °C','解析值 / °C'],[[int(x*20),int(y*20),f'{t:.4f}',f'{r:.4f}']for x,y,t,r in zip(d['cx'],d['cy'],d['T'],d['ref'])],'坐标从左下角量。保持二维边界不变。此表多保留两位小数，以便区分有限网格结果和解析参照。'
 if k=='bath':
  return ['时刻 / s','表面 / °C','板心 / °C','平均 / °C'],[[t,*[fmt(d[v][i])for v in ['skin','core','mean']]] for i,t in enumerate(d['t']) if t in (0,20,80,200,400)],'两大面同时受冷，板心是最后达到 70 °C 的位置。最高温度和体积平均温度适用于不同问题。'
 if k=='rod':
  return ['发热状态','3 cm / °C','6 cm / °C','9 cm / °C'],[[n,*[f'{t:.4f}'.rstrip('0').rstrip('.')for t in v[1:4]]] for n,v in zip(['开启前','45 s','90 s','新稳态'],[*d['steps'][:3],d['T']])],'两端始终是 80 °C 和 20 °C。中间两行是五节点显式时间推进的教学近似。请比较三个内点的温升。'
 if k=='annular':
  return ['半径 / mm','距管壁 / mm','环肋温度 / °C'],[[round(r),round(r-10),fmt(t)]for r,t in zip(d['rmm'],d['T'])],'四段粗网格便于手算。128 段加密后外缘温度约为 72.18 °C。比较每隔 5 mm 的温降。'
 if k=='windplate':
  return ['x / mm','u / (m/s)','T / °C','速度层 / mm','热层 / mm'],[[round(d['x'][j]*1000),fmt(d['flow'][j][20]),fmt(d['airT'][j][20]),fmt(d['dv'][j]*1000),fmt(d['dt'][j]*1000)] for j in range(3)],'速度、温度都读离壁 1 mm 处。末两列分别按速度恢复 99% 和温差衰减 99% 定义。'
 if k=='tubebank':
  return ['布置','纵距 / mm','通宽 / mm','流速 / (m/s)','Re'],[[n,round(d['S2'][j]*1000),fmt(d['free'][j]*1000),fmt(d['maxU'][j]),round(d['Re'][j])] for j,n in enumerate(['顺排','叉排','叉排'])],'通宽为每个横向节距中的最窄总宽。按 20 °C 空气 ν = 15.06×10⁻⁶ m²/s 和外径计算 Re。'
 if k=='condense':
  return ['距顶部 / mm','膜厚 / μm','局部 q / (kW/m²)','流过 / (g/min)'],[[round(d['x'][j-1]*1000,1),fmt(d['delta'][j-1]*1e6),fmt(d['q'][j-1]*.001),f"{d['minute'][j-1]:.3f}"] for j in d['ix']],'最后一列按 40 mm 的整块宽度。下方收集皿累计接到的水来自整块壁面。'
 if k=='spectrometer':
  return ['温度 / K','峰位 / μm','全谱 / (W/m²)','带内 / (W/m²)','占比'],[[t,fmt(d['peak'][j]),fmt(d['total'][j]),fmt(d['band'][j]),fmt(d['bandFraction'][j]*100)+'%'] for j,t in enumerate(d['T'])],'带内指 8–13 μm。每列看绝对值，最后一列是同一温度下的面积比。全谱积分包括图中 25 μm 以外的长波尾部。'
 if k=='shield':
  return ['屏的发射率','屏温 / K','热流密度 / (W/m²)','功率 / W'],[['无屏','—',fmt(d['q0']),fmt(d['area']*d['q0'])]]+[[f"{e:.2f}",fmt(t),fmt(q),fmt(q*d['area'])]for e,t,q in zip(d['em'],d['Ts'],d['q'])],'屏温由两边热平衡决定。本例两面发射率始终相同。'
 if k=='exchanger':
  return ['工况','热出口 / °C','冷出口 / °C','功率 / kW','平均温差 / K'],[[n,fmt(v['hotOut']),fmt(v['coldOut']),fmt(v['power']),fmt(v['lm'])]for n,v in zip(['顺流','逆流','积垢逆流','积垢顺流'],d['run'])],'洁净和积垢时的总热导分别为 2.5 和 2.0 kW/K。两侧入口和热容量流率不变。'
 if k=='diffusion':
  return ['高度 / mm','A 摩尔分数','A 扩散','A 搬运','A 合计'],[[j/10,f"{d['y'][j]:.5f}",f"{d['JA'][j]*1000:.3f}",f"{d['Aadv'][j]*1000:.3f}",f"{d['N']*1000:.3f}"] for j in [0,25,50,75,100]],'后三列均为 mmol/(m²·s)。B 的扩散项与 A 等值反向，B 的总通量始终为零。'
 if k=='layout':
  return ['上排 / 下排','平均 / °C','峰值 / °C','排热 / W'],[[('● A ' if i+1==d['A'][0] else '■ B ' if i+1==d['B'][0] else '')+v['name'],fmt(v['mean'][3]),fmt(v['peak'][3]),fmt(v['out'][3])]for i,v in enumerate(d['design'])],'每块划 8 × 8 个计算格。1 是高导热，0 是低导热，逐行从左往右读。峰值取计算格中心的最高温度。'
 raise KeyError(k)
def grid(key):
 fields,rows,msg=readings(key)
 def field(v,el):
  label=escape(str(v))
  if key=='layout' and label.startswith(('●','■')):
   c='#a53816' if label[0]=='●' else '#08665f'
   label=f'<strong style="color:{c}">{label}</strong>'
  return f'<{el}>{label}</{el}>'
 def row(a,el):return '<tr>'+''.join(field(v,el) for v in a)+'</tr>'
 body='<div class="tableframe"><table><thead>'+row(fields,'th')+'</thead><tbody>'+''.join(row(t,'td') for t in rows)+'</tbody></table></div>'
 return '<details class="compare"><summary>查看不同工况的读数表</summary>'+body+'<small>'+msg+'</small></details>'
