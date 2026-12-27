"""3D 实验图解、纸本和电子版共用配置。前端仅重放预计算模型数据。"""
from pathlib import Path
from functools import lru_cache
import shutil,json
from 实验对照 import grid,captions,films,media
from 单位排版 import groupunits,quantity_script
S=Path(__file__).resolve().parent
B=S.parent
M=S/'物理图版'
specs={
 'shield':('9.5.1','遮热屏对平板间净辐射的影响','两块黑体平板恒温。比较真空中 0.25 m² 区域插屏前后的净功率。','把两面的发射率同时减半，屏温也会减半吗？','按两大平板计算，图中拉开间隙。屏不透明、等温且无热源，忽略支撑导热。','发射率 0.10 的单屏使净传热降到 5%。',''),
 'exchanger':('10.3.1','套管换热器的顺流与逆流','内管走热流体，环隙走冷流体。只改变冷侧流向。','沿热流体方向读两个出口。它们处在同一端吗？','热、冷侧热容量流率分别为 2、1 kW/K。稳态，常物性，无散热。','逆流两出口在不同端，冷出口可更热。',''),
 'diffusion':('11.1.4','恒液位蒸发管的浓度与通量','气膜厚 10 mm。A 蒸发，B 不穿过液面。沿高度读 A 的摩尔分数。','如果 B 总通量为零，B 还会扩散吗？','二元示教气体，等温等压。总摩尔浓度 40 mol/m³，扩散系数 2×10⁻⁵ m²/s。向上为正。','B 的扩散与整体搬运正好抵消。',''),
 'layout':('12.2.1','二维散热板的材料分布与热点','蓝边 20 °C，其余绝热。深色块导热更快。','把每块的网格改成 1 格，结论会变吗？','块边长和板厚均为 10 mm。深、浅块的 λ 为 10、1 W/(m·K)。热源位置固定，块内均匀发热。色标表示温度，限温 40 °C。','平均温度最低和峰值最低对应两种排法。',''),
 'windplate':('5.3.1', '等温平板的速度边界层与热边界层', '10 °C 空气以 4 m/s 均匀流过 30 °C 等温板。三点离板均为 1 mm。', '从 A 移到 C，速度和温度怎样变？', '光滑板单侧层流，零压梯度。物性按膜温 20 °C 取，Pr = 0.703。法向放大。', '本例层流中，C 点空气比 A 点慢、暖。', ''),
 'tubebank':('6.2.2', '横掠管束的最小流通截面与流速', '空气以 3 m/s 横掠五排管。沿管轴找最窄通道。', '从顺排改成叉排，两条斜缝的总宽会比直缝小吗？', '外径 20 mm，横距 40 mm。定密度，无旁通。彩线量净宽，箭头示气流。', '紧凑叉排两条斜缝共宽 16.57 mm。', ''),
 'condense':('7.2.1', '竖壁膜状凝结的膜厚与局部热流密度', '100 °C 饱和水蒸气遇到 98 °C 冷壁。', '接水皿每分钟增重多少？底部热流密度能代表整板吗？', '板高 20 mm，宽 40 mm。纯蒸气，光滑层流，膜厚放大。物性见 §7.2.4。', '沿壁向下，局部传热减弱，凝液增多。', ''),
 'spectrometer':('8.2.1', '黑体的光谱辐射力与波段积分', '小孔近似黑体，阴影表示 8–13 μm 波段。', '升到 600 K，带内占比下降，带内功率也下降吗？', '小孔向整个半球发射，光谱仪只接收其中一小部分。', '300 K 时，8–13 μm 占 32.22%。', ''),
 'oven':('0.2.1', '温度的空间变化率与时间变化率', '从左加热厚板。深度从左面量起。', '第 2 分钟，前 1 cm 平均梯度是多少？中间探头一分钟升了几度？', '表 0.2-A 中两点给出区间平均变化率。', '板在升温，沿深度方向温度却在降。', ''),
 'cup':('0.3.2', '电加热量热杯的能量平衡', '用 90 W 加热 20 °C 的水，比较两分钟后的水温。', '只升温 8 K，平均每秒漏热多少？', '水 0.20 kg，比热 4200 J/(kg·K)，杯热容 60 J/K。杯水同温，忽略蒸发、搅拌功及附件储热。', '平均漏热 15 W，温升从 12 降到 10 K。', ''),
 'touch':('1.1.1', '相同初温下的接触传热', '33 °C 的模拟皮肤分别接触同温金属和木料。', '若两块样品都升到 40 °C，哪块使皮肤升温更多？', '按短时理想接触计算。热渗透率见 §3.4.7。', '同为 20 °C，接触温度相差约 9 K。', ''),
 'vacuum':('1.2.4', '对流与净辐射的并联换热', '板温 320 K，周围表面 300 K。比较抽气前后的电功率。', '若通入 330 K 的热气，板还需要电源供热吗？', '单面 0.50 m²，发射率 0.80。空气中 h = 6 W/(m²·K)。罩为示意，按大等温环境计算，忽略背面和支架漏热。', '高真空下，净辐射仍带走 54.1 W。', ''),
 'bath':('3.1.2', '平板的非稳态冷却', '100 °C 板浸入 20 °C 水中。两探头分别贴表面、从侧缘插到板心。', '200 s 后，两个读数都低于 70 °C 吗？', '板厚 40 mm，两面冷却，侧边绝热。h = 100 W/(m²·K)，λ = 2 W/(m·K)，ρc = 2 MJ/(m³·K)。', '20 s 后表面降温，中心仍接近初温。', '热板入水冷却.mp4'),
 'wall':('1.3.1', '平壁传热的四个测温点', '室内 24 °C，室外 4 °C。两支探头测气温，两支贴墙。', '室外换热加强，外墙面温度会升还是降？', '厚 0.20 m，面积 8 m²，λ = 0.80 W/(m·K)，h₁ = 10 W/(m²·K)。一维稳态，无源，略辐射。风杯只示风，h₂ 由题给。', '从室内到室外，三段温降合计 20 K。', '平壁传热的四个测温点.mp4'),
 'wire':('2.3.7', '圆柱绝热层与临界半径', '恒温芯线分别裸露、薄包、厚包，比较每米散热功率。', '多厚能回到裸线散热水平？7.843 mm 是图外计算值。', '芯线半径 2 mm、表面 80 °C。空气 20 °C，h = 15 W/(m²·K)。包层 λ = 0.060 W/(m·K)。各线独立，忽略端部、接触热阻和辐射。', '本例薄包层比裸线散热更多。', ''),
 'fin':('2.4.1', '直肋散热与基板总功率', '基板 75 °C，空气 25 °C。比较加肋前后的总散热功率。', '肋片数减半，基板总功率也会减半吗？', '基板 200 × 50 mm，肋高、宽、厚各 50、50、2 mm。λ = 200 W/(m·K)。一维稳态，肋端绝热。只计上表面，固定 h = 40 W/(m²·K)，忽略遮挡。', '肋端较冷，总散热功率仍上升。', '直肋温度与基板散热功率.mp4'),
 'square':('2.6.3', '正弦温度边界下的二维稳态导热', '三边 20 °C。顶边从中点 70 °C 向两角降至 20 °C。', '只平均顶边和底边中点读数，会漏掉哪两条散热路径？', '边长 20 cm，常 λ，各向同性，无内热源，前后绝热。顶边温升呈半个正弦波，取 100 × 100 正方形网格。', '三边散热，板心约 29.96 °C。', ''),
 'annular':('4.6.2', '环肋的径向温度场与散热', '热水管外装圆环铝肋。沿半径读五点温度，找温降最大的一段。', '外缘绝热，25 mm 和 30 mm 处一定等温吗？', '常物性、轴对称，厚度方向近似等温。λ = 200 W/(m·K)，h = 50 W/(m²·K)。细圈示四段网格分界，加密后外缘约 72.18 °C。', '沿半径等距四段中，第一段温降最大。', ''),
 'rod':('4.1.1', '均匀内热源与五节点温度场', '两端维持 80 °C、20 °C，侧面绝热。稳态后接通 48 W 均匀内热源。', '从发热前到 90 s，哪一刻各点温升首次出现差别？', '长 12 cm，截面 0.010 m²，λ = 12 W/(m·K)，ρc = 2.4 MJ/(m³·K)。五节点显式步长 45 s，新稳态另解代数方程。图中轴向拉长。', '中点从 50 升至 56 °C，两端不变。', ''),
}
for k,v in media.items():specs[k]=(*specs[k][:-1],v)
@lru_cache(None)
def data():
 dest=B/'实验室'/'图'
 dest.mkdir(exist_ok=True,parents=True)
 pic={};coords={};model={}
 for name in list(specs)+['bare','onefin','five','inlinebank','widebank','noscreen','layoutb']:
  loc=M/'渲染'
  coords[name]=json.loads((loc/(name+'.json')).read_text())
  pic[name]='图/'+name+'.webp'
  shutil.copyfile(loc/(name+'.webp'),dest/(name+'.webp'))
  if name in specs:
   model[name]=json.loads((M/'工况'/(name+'.json')).read_text())
 return json.dumps([pic,coords,model],ensure_ascii=False,separators=(',',':'))
def scripts(prefix=''):
 # 同一组物理量、标注和图只保存一次。引用以各入口文档为基准，不依赖 fetch 或 HTTP 服务器。
 payload='const labCaptions='+json.dumps(captions,ensure_ascii=False,separators=(',',':'))+';const apparatus='+data()+';\n'
 target=B/'实验室'/'装置数据.js'
 target.write_text(payload)
 setup='for(const k of Object.keys(apparatus[0]))apparatus[0][k]='+json.dumps(prefix,ensure_ascii=False)+'+apparatus[0][k];\n'
 return '<script src="'+prefix+'装置数据.js"></script><script>'+setup+(S/'实验图.js').read_text()+'\n'+(S/'实验操作.js').read_text()+'</script>'
def card(key,standalone=False,heading=None):
 sec,title,task,ask,notes,conclusion,clip=specs[key]
 idx=sec.rsplit('.',1)[0]
 prefix='../开始学习.html' if standalone else ''
 video=''
 if clip:
  src=('' if standalone else '实验室/')+clip
  video=player(key,src,title,'' if standalone else '实验室/')
 kind='教学设定 · 差分计算' if key=='oven' else 'MATLAB 计算 · 非实测'
 badge=f'<span>模拟实验 {idx}</span>' if standalone else ''
 head=heading or f'{badge}<strong>{title}</strong>'
 back=f'<a href="{prefix}#s{sec}">§{sec}　原理</a>' if standalone else '' 
 return f'''<div class="labunit" id="lab-{key}" data-lab="{key}">
<div class="labpaper" data-title="{title}"><div class="labtop">{head}</div>
<div class="labtask">{task}</div>
<div class="apparatus"></div><div class="changes web"></div>
<div class="reason" aria-live="polite"></div>
<div class="labnote">{notes}</div>
<div class="labbase"><span>{kind} · 尺寸示意</span>{back}</div></div>
<div class="web"><div class="trylab">{ask}</div>{grid(key)}{video}</div></div>'''
def gallery(standalone=False):
 p='' if standalone else '实验室/'
 route=('教科书' if standalone else '电子版')
 items=''.join(f'<a class="labitem" href="#lab-{k}"><small>§{d[0]}</small> <span>{d[1]}</span><small>{d[5]}</small></a>' for k,d in sorted(specs.items(),key=lambda p: tuple(map(int,p[1][0].split('.')))))
 videos='<div class="cinema">'+''.join(f'<a class="labvideo" href="#play-{k}"><img alt="" src="{p}图/{k}.webp" width="800" height="450"><span>{specs[k][-1][:-4]}</span><small>▶ {films[k][0]} 秒　·　中文字幕</small></a>' for k in films)+'</div>'
 return f'<div class="labindex" id="lab"><h2>第 0 至 12 章 · 传热学模拟实验</h2><p>点装置切换工况。短片默认静音，点「开启讲解」听普通话解说。</p>{videos}{items}</div>'
def layout_script():
 # 断行提示只依赖题名。未匹配的新标题仍按浏览器默认方式折行。
 chunks=(S/'标题断行.txt').read_text().strip().splitlines()
 return (S/'排版.js').read_text().replace('/*TERM_UNITS*/[]',json.dumps(chunks,ensure_ascii=False))
def standalone():
 css=(S/'书.css').read_text()+(S/'实验.css').read_text()
 nav='<nav><a href="#lab">实验目录</a><a href="../开始学习.html#menu">教材目录</a><a href="../主教材.pdf">纸本 PDF</a></nav>'
 content=gallery(True)+''.join(card(k,True) for k in sorted(specs,key=lambda k:tuple(map(int,specs[k][0].split('.')))))
 html='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>传热学 · 模拟实验</title><style>'+css+'</style><body class="labpage">'+nav+'<main>'+groupunits(content)+'</main><script>'+quantity_script()+'</script>'+scripts()+'<script>'+layout_script()+'</script></body></html>'
 (B/'实验室').mkdir(exist_ok=True)
 (B/'实验室'/'实验图解.html').write_text(html)


def print_index():
 notes={'cup': '平均漏热 15 W，少升 2 K。', 'windplate': '同高处，C 点比 A 点慢、暖。', 'shield': '单屏使净传热降到 5%。', 'layout': '最低均温与最低峰温排法不同。', 'annular':'沿半径等分，首段温降最大。','condense':'液膜向下增厚，局部热流减小。','exchanger':'逆流时冷出口可比热出口热。'}
 rows=''.join(f'<div class="entry"><a href="#lab-{k}">{x[0]}　{x[1] if k!="condense" else "竖壁凝结的膜厚与局部热流密度"}</a><span>{notes.get(k,x[5])}</span></div>' for k,x in sorted(specs.items(),key=lambda v:tuple(map(int,v[1][0].split('.')))))
 return '<div class="lablist print"><h3>模拟实验图解索引</h3><p>电子版可切换工况。纸本页码指向装置图。</p>'+rows+'</div>'
@lru_cache(None)
def poster(k,phone=False):
 import subprocess
 video=B/'实验室'/('竖屏' if phone else '')/specs[k][-1]
 frame=subprocess.check_output(['ffmpeg','-v','error','-ss',str(films[k][1]),'-i',str(video),'-frames:v','1','-vf','scale=540:783' if phone else 'scale=960:540','-q:v','3','-f','image2pipe','-c:v','mjpeg','pipe:1'])
 assert frame[:2]==bytes([255,216])
 name='图/'+k+('-v.jpg' if phone else '-h.jpg')
 (B/'实验室/图').mkdir(exist_ok=True,parents=True)
 (B/'实验室'/name).write_bytes(frame)
 return name
def player(key,src,title,path):
 length,t,chapters=films[key]
 phone='竖屏/'+media[key]
 c=''.join(f'<button type="button" data-seconds="{pt}">{pt//60}:{pt%60:02d} {label}</button>' for pt,label in chapters)
 return f'<details class="web clip" id="play-{key}"><summary>实验短片 · {length} 秒 · 可选讲解</summary><video controls muted preload="none" poster="{path}{poster(key)}" playsinline data-wide="{src}" data-phone="{src.replace(media[key],phone)}" data-poster="{path}{poster(key,True)}" src="{src}" aria-label="{title}，中文字幕，可选普通话讲解"></video><div class="transcript" aria-live="polite">{captions[key][0][1]}</div><small>点击片段，跳转后暂停。</small><div class="cuebar">{c}</div><a href="{src}">横屏 MP4</a>　<a href="{src.replace(media[key],phone)}">竖屏 MP4</a></details>'
if __name__=='__main__':standalone()
