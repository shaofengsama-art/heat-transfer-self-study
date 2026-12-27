"""A、B 附录，原始值随编辑源保留。HTML 与纸本使用同一数据集、标题与单位。"""
from pathlib import Path
import csv
S=Path(__file__).resolve().parent
def data(n):
 with (S/'追溯'/(n+'.csv')).open() as f:
  rows=csv.reader(f);next(rows)
  return [list(map(float,x)) for x in rows]
def table(title,cols,rows,cls=''):
 if type(cols)==str:cols=cols.split('|')
 if type(rows)==str:rows=[x.split('|') for x in rows.strip().splitlines()]
 def row(r,h='td'):
  assert len(r)==len(cols),(title,r,cols)
  return '<tr>'+''.join('<'+h+'>'+str(v)+'</'+h+'>' for v in r)+'</tr>'
 return '<div class="tableframe lookup '+cls+'"><table><caption>'+title+'</caption><thead>'+row(cols,'th')+'</thead><tbody>'+''.join(map(row,rows))+'</tbody></table></div>'
def note(text):return '<p>'+text+'</p>'
def group(label,x,key):
 return '<div class="apage" id="'+key+'"><h3>'+label+'</h3>'+x+'</div>'
def symbols():
 parts=[]
 for j,(sub,lines) in enumerate([
 ('基本量、能量与流动',r"""
t、T|摄氏温度、热力学温度|°C、K|0.1
ΔT、θ|温差、过余温度|K|0.1、0.5
τ、Δτ|时间、时间间隔|s|0.1
L、d、δ|长度、直径、厚度|m|0.1、1.2
A、V|面积、体积|m²、m³|0.1、2.2
E、Q|能量、传热量|J|0.1、0.2
P、Φ|功率、热流量|W|0.1、0.2
q|热流密度|W/m²|0.1
p、Δp|压力、压降|Pa|0.1、0.4
m、ρ|质量、密度|kg、kg/m³|0.1、0.4
«\dot m»、«\dot V»|质量流量、体积流量|kg/s、m³/s|0.3、0.4
i|比焓|J/kg|0.3
c、«c_p»|比热容、定压比热容|J/(kg·K)|0.3
C|总热容|J/K|0.3
G|热导，热阻的倒数|W/K|0.5
u、U|流速、截面平均速度|m/s|0.4
μ、ν|动力黏度、运动黏度|Pa·s、m²/s|0.4
Re|雷诺数|1|0.4
Kn|克努森数|1|1.1"""),
 ('导热、对流与相变',r"""
λ、a|导热系数、热扩散率|W/(m·K)、m²/s|0.1、2.2
h、k|表面传热系数、总传热系数|W/(m²·K)|1.2、1.3
R、r|总热阻、单位面积热阻|K/W、m²·K/W|1.3
s|体积热源强度|W/m³|2.2
«η_f»、«η_o»|肋效率、总表面效率|1|2.4
Bi、Fo|毕渥数、傅里叶数|1|3.1
«L_c»|体积除以散热面积|m|3.2
«β_n»、«C_n»|第 n 个特征根、系数|1|3.3
η|半无限体相似变量|1|3.4
Pr、Pe|普朗特数、佩克莱数|1|5.3
Nu、St|努塞尔数、斯坦顿数|1|5.4
Gr、Ra|格拉晓夫数、瑞利数|1|5.5
«d_h»、f|水力直径、达西摩擦因子|m、1|6.1
«T_s»、r|饱和温度、汽化潜热|K、J/kg|7.1
«σ_{lg}»、«σ_s»|液汽表面张力|N/m|7.1、7.4
«q_{临}»|临界热流密度|W/m²|7.4
X、«G_m»|干度、质量流速|1、kg/(m²·s)|7.3"""),
 ('辐射、换热器、传质与优化',r"""
ε、σ|表面发射率、辐射常数|1、W/(m²·K⁴)|1.2
λ、«E_b»|波长、黑体辐射力|m、W/m²|8.1、1.2
α、«ρ_r»、«τ_r»|吸收比、反射比、透射比|1|8.1
G、J|投入辐射、有效辐射|W/m²|8.1
«F(λ T)»|黑体累计辐射份额|1|8.2
«F_{ij}»|从 i 到 j 的角系数|1|9.1
«r_f»|污垢面积热阻|m²·K/W|10.1
C|热容量流率|W/K|6.1
«ΔT_m»、F|平均温差、温差修正系数|K、1|10.3
P、R|冷侧温升份额、温变之比|1|10.3
ε、«C_r»|换热器效能、容量流率比|1|10.3、10.4
NTU|传热单元数|1|10.3
«c_A»、«y_A»|摩尔浓度、摩尔分数|mol/m³、1|11.1
«N_A»、«J_A»|总摩尔通量、摩尔扩散通量|mol/(m²·s)|11.1
«D_{AB}»、«h_m»|扩散系数、表面传质系数|m²/s、m/s|11.1、11.2
Sh、Sc、Le|舍伍德数、施密特数、刘易斯数|1|11.2
«k_s»、«k_v»|一级表面、体反应速率常数|m/s、s⁻¹|11.3
G、«\dot G_d»|火积、火积耗散率|J·K、W·K|12.1""")
 ]):
  rows=[]
  for entry in lines.strip().splitlines():
   *row,refs=entry.split('|')
   row.append('、'.join('<a href="#s'+i+'">'+i+'</a>' for i in refs.split('、')))
   rows.append(row)
  parts.append(group(('附录 A　主要符号及与陶文铨第六版对照表' if not j else '附录 A　'+sub),
    (note('按首次用于该物理量的节号回看。单位 1 表示无量纲。温差用 K 或 °C，温度比与辐射四次方须用 K。') if not j else '')+table('表 A-'+str(j+1)+'　'+sub,'符号|含义|本书单位|首见节',rows,'sym'),'symbols'+str(j)))
 warn=table('表 A-4　一符多义预警','记号|先用单位或下标辨认',r"""
G|热导 W/K，体积驱动力 N/m³，投入辐射 W/m²，火积 J·K。§5.2 的压降梯度 Pa/m 和 §7.2 的净重力都属于第二类
r|径向坐标 m，单位面积热阻 m²·K/W，汽化潜热 J/kg
ε、C|ε 看是辐射发射率还是换热器效能。C 是热容 J/K 或热容量流率 W/K
k、K|小写 k 为总传热系数，K 是开尔文，§12.4 的 K 为导热张量
J|有效辐射 W/m²，«J_A» 是扩散通量 mol/(m²·s)。§12.4 中 J 为雅可比矩阵，单位 J 表示焦耳
λ、F|λ 看单位是导热系数还是波长。F 带面号为角系数，带 λT 为累计份额，第 10 章另指温差修正""")
 comp=table('表 A-5　与陶文铨第六版符号对照','物理量|自学版|陶版第六版|原书页',r"""
体积热源强度|s|«\dot Φ»|30–31
热扩散率|a|a|30
角系数|«F_{ij}»|«X_{i,j}»|364
温差修正系数|F|ψ|437
质量流量|«\dot m»|«q_m»|442
动力黏度|μ|μ|520""")
 parts.append(group('附录 A　重名与记号对照',warn+comp+note('有的资料用 η 表示动力黏度。陶版附录 5 用 μ，与本书相同。原书管壳式的 1、2 指壳侧、管侧，本书 h、c 指热侧、冷侧，要按流向重标。'),'symbols3'))
 return ''.join(parts)

solid=[
 ('纯铜',8933,385,401),('纯铝',2702,903,237),('黄铜（铜 70%）',8522,385,111),('纯铁',7870,447,80),('铸铁',7272,420,52),('不锈钢 304',7900,477,14.9),('碳钢 1010',7854,434,60.5),('普通浮法玻璃',2500,840,1.0),('花岗岩（红）',2650,900,2.9),('外叶砖砌体',1700,800,.84),('密实浇筑混凝土',2100,840,1.4),('石膏板',950,840,.160),('玻璃纤维板',25,1000,.035),('矿物纤维板',30,1000,.035),('聚氨酯板',30,1400,.025)]
surfaces=[
 ('抛光铝','0.05','0.09','半球，①'),('黑色阳极氧化铝','0.85','0.90','半球，①'),('普通窗玻璃','0.90','0.10','半球，①'),('白色丙烯酸漆','0.90','0.26','半球，298 K，②'),('氧化锌白漆','0.929','0.12–0.18','半球，295 K，②'),('丙烯酸基炭黑','0.83','0.94','半球，278 K，②'),('环氧基灯黑','0.89','0.96','法向，298 K，②'),('红砖','0.87','0.71','建筑材料，③'),('棕砖','0.84','0.56','建筑材料，③'),('深水面','0.92–0.97','0.90–0.97','太阳近天顶，④')]
fouling=[('冷却塔循环水',.17,.30),('城市软水',.20,.30),('城市硬水',.50,1.),('海水',.30,1.),('冷冻盐水',.20,.30),('烟气',.20,.50)]
kvals=[('气体与气体',10,50),('气体与水',20,300),('水与水',800,1500),('轻油与水',350,900),('重油与水',60,300),('蒸汽凝结加热水',1500,4000)]
def properties(legacy):
 sheets=[]
 def sheet(i,title,html):
  sheets.append(group('附录 B　'+title,html,'ref-b'+str(i)))
 sheet(1,'常用工程物性与数学函数简表',table('表 B-1　室温附近的固体和保温材料','材料|ρ<br>kg/m³|c<br>J/(kg·K)|λ<br>W/(m·K)|a<br>mm²/s',[[name,r,c,k,format(k*1e6/(r*c),'.4g')] for name,r,c,k in solid],'numbers')+
 note('用 a = λ/(ρc) 计算，表内 a 保留 4 位有效数字。1 mm²/s = 10⁻⁶ m²/s。低密度保温板的热扩散率可能大于砖墙，因为单位体积热容也低。')+
 note('数据据 Ansys Motor-CAD 2025 R2 材料表（前 6 行）、Çengel《Heat and Mass Transfer》附表 A-3（碳钢）、ASHRAE Fundamentals 2025 第 26 章（玻璃）、IES VE 2026 表 6（其余）。建筑材料受含湿率和密度影响，优先用题给值。'))
 air=[]
 for t,d,c,k,m,pr in data('常压干空气'):
  air.append([int(t),f'{d:.4f}',f'{c:.1f}',f'{k*1000:.2f}',f'{m*1e6:.2f}',f'{m/d*1e6:.2f}',f'{k/d/c*1e6:.2f}',f'{pr:.4f}'])
 sheet(2,'干空气与原例核算点',table('表 B-2　101325 Pa 干空气，CoolProp 8.1.0','t<br>°C|ρ<br>kg/m³|«c_p»<br>J/(kg·K)|λ<br>mW/(m·K)|μ<br>μPa·s|ν<br>mm²/s|a<br>mm²/s|Pr',air,'numbers airy')+
 note('同压同相、变化平缓时可线性插值。λ 乘 10⁻³、μ 乘 10⁻⁶ 即为 SI 基本组合单位。ν = μ/ρ，«a=λ/(ρ c_p)»，Pr = ν/a。')+
 legacy+note('上方两个核算点沿用第 6 章题设来源。干空气据陶版 p.520，液态水据 Pátek 等（2009）表 8，非饱和水。B-2 的干空气使用另一物性模型，末位有差别，复现例题请沿用题给整行。'))
 liquid=[];vap=[]
 for t,p,d,c,k,m,h,s,dg,cg,kg,mg in data('液汽共存'):
  liquid.append([int(t),f'{p/1000:.4f}',f'{d:.2f}',f'{c:.1f}',f'{k:.5f}',f'{m*1e6:.2f}',f'{c*m/k:.3f}'])
  vap.append([int(t),f'{h/1000:.1f}',f'{s*1000:.2f}',f'{dg:.6f}',f'{cg:.1f}',f'{kg*1e3:.3f}',f'{mg*1e6:.3f}'])
 sheet(3,'沿饱和线查水与水蒸气',table('表 B-3　饱和液态水与对应压力','t<br>°C|p<br>kPa|ρ<br>kg/m³|«c_p»<br>J/(kg·K)|λ<br>W/(m·K)|μ<br>μPa·s|Pr',liquid,'numbers')+
 table('表 B-3（续）　汽化潜热、表面张力及饱和蒸气物性','t<br>°C|r<br>kJ/kg|«σ_s»<br>mN/m|«ρ_v»<br>kg/m³|«c_{pv}»<br>J/(kg·K)|«λ_v»<br>mW/(m·K)|«μ_v»<br>μPa·s',vap,'numbers')+
 note('各行压力不同。100 °C 对应约 101.418 kPa。0 °C 比三相点低 0.01 K，此行是液汽共存线的短距离外推，只作近似，不能代替冰的物性。')+
 note('据 CoolProp 8.1.0 的 Water 模型和 IAPWS 2014 表面张力关系。用 iapws 1.5.5 的 IAPWS-95 实现复核 20–100 °C 各点。λ 的列头液相用 W、汽相用 mW。表内数字依各列舍入，末位不是测量精度。'))
 sheet(4,'发射率与太阳吸收比',table('表 B-4　近室温表面的典型总发射率与日射吸收比','表面|长波 ε|«α_s»|发射率口径与来源',surfaces)+
 note('白漆在太阳下吸热较少，却可以很善于向外发射红外线。算日照得热用 «α_s»，算室温物体间辐射用长波 ε。半球值按整个出射半球加权，法向值只看正前方，不能一概互换。')+
 note('① I. Martínez，Thermo-optical Properties，UPM。② Penn State EME 811，材料光学性质表，太阳吸收比为法向值。③ ASHRAE Fundamentals 2025 第 26 章表 12 的材料试样。')+
 note('④ Arya，Introduction to Micrometeorology，第 3 章。把深水体视为不透射，近天顶反照率 0.03–0.10，取 1 减反照率。太阳接近地平线时此范围失效。')+
 note('数据保留来源所示的典型位数。表面氧化、粗糙度、涂层配方与温度均能改变数值。玻璃会透过部分日射，不能只用 1 减反射比求吸收比。'))
 maths=data('函数与辐射')
 one=lambda row:[f'{row[0]:g}',f'{row[1]:.6f}',int(row[2]),f'{row[3]:.6f}']
 fn=[one(row) for row in maths]
 roots=[[f'{r[0]:g}']+[f'{x:.5f}' for x in r[1:]] for r in data('三几何首根')]
 sheet(5,'误差函数、黑体积分与首根',table('表 B-5　每对列独立使用，λT 用 μm·K','η|erf(η)|η|erf(η)|λT|F(λT)|λT|F(λT)',[[*r[:2],*fn[7+i][:2],*r[2:],*fn[7+i][2:]] for i,r in enumerate(fn[:7])],'numbers special')+
 table('表 B-5（续）　一维对流边界的第一正根 «β_1»','Bi|平板|长圆柱|球',roots,'numbers')+
 note('§3.4 取 erfc = 1−erf。§8.2 用长波端累计值减短波端累计值。§3.3 的 Bi 按半厚或半径取，首项系数另见表 3.3-D。由定义积分、特征方程求根，分别取 6、5 位小数。'))
 sheet(6,'污垢热阻与总传热系数',table('表 B-6　污垢面积热阻，数值乘 10⁻³ m²·K/W','介质|下限|上限',[[n,f'{x:.2f}',f'{y:.2f}'] for n,x,y in fouling],'numbers')+
 table('表 B-6（续）　管壳式设备总传热系数 k，W/(m²·K)','换热双方|下限|上限',kvals,'numbers')+
 note('上表据 NPTEL 课程 103103027，模块 1 表 1.3。下表据 R. K. Sinnott，Chemical Engineering Design，第 12 章表 12.1。两表都是初估范围，沿用原资料位数，不能据此承诺设备性能。')+
 note('先看单位。面积污垢热阻要除以所在面积才能与整机热阻相加。若厂家 k 已包含设计污垢，不重复加入。肋管要先认清采用裸管面积还是展开面积，参见 §10.1。'))
 return ''.join(sheets)

def cards():
 specs=(S/'选型卡.txt').read_text().strip().split('#')[1:]
 assert len(specs)==13
 result=[]
 for i,raw in enumerate(specs):
  intro,*lines=raw.strip().splitlines()
  chapter,overview,recall,answer=intro.split('|')
  assert int(chapter)==i
  rows=[]
  for l in lines:
   ref,problem,rule,formula,red=l.split('|')
   assert int(ref.split('.')[0])==i
   rows.append(['<a href="#s'+ref+'">'+ref+'<br>'+problem+'</a>',rule,formula,red])
  frame=table('表 '+chapter+'-选　'+('先分几何，再判边界' if i in [2,3,6,9] else '按已知条件选解法'),'问题|判据|计算关系|易错点',rows,'route')
  body='<div class="choicecard" id="choice'+chapter+'"><header>第 '+chapter+' 章　/　回顾</header><h3>本章脉络与模型选型卡</h3>'+note(overview)+frame
  body+='<details class="retrieval web"><summary>合书复述　'+recall+'</summary>'+note(answer)+'</details><div class="retrieval print"><b>合书复述　</b>'+recall+note(answer)+'</div></div>'
  result.append(body)
 return result
