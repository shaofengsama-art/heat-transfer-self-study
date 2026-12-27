"""只汇集本次构建输出。复核可编辑场景及模型数据的历史记录是否仍与文件相符。"""
from pathlib import Path
import csv,json,re,hashlib
S=Path(__file__).resolve().parent
B=S.parent
A=B/'核验'
P=S/'物理图版'
def obj(name):return json.loads((A/name).read_text())
def tab(name,folder=A):
 with (folder/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def match(f,d):return f.is_file() and hashlib.sha256(f.read_bytes()).hexdigest()==d
info=obj('成书统计.json')
book=info['印刷']
printsize=obj('纸本字号统计.json')
screen=[r for r in obj('全书屏幕字号.json') if r['unit']=='px']
widths=sorted(set(k['width'] for k in screen))
inter=obj('离线播放与交互.json')
trial=obj('截面与换位实验.json')
assert len(trial)==6 and {r['width'] for r in trial}=={320,390,940}
assert all(t['sections']==404 and t['layouts']==15 and t['cells']==5760 and t['minPx']>=18 and t['maxBalance']<1e-10 and t['feasible']==3 for t in trial)
phone=obj('整书/抽查记录.json')
indices=tab('本批抽页索引.csv')
jumps=tab('跨册跳转.csv')
main=tab('第五至八章独立数值复算.csv')
new=tab('第九至十二章独立数值复算.csv')
fine=tab('散热板网格与排法.csv')
tracks=tab('逐项内容定位.csv')
assert len(fine)==12 and len(new)>200
assert len(tracks)==sum(d['三级知识点'] for d in info['按章'].values())
svgs=obj('专题图/图幅检查.json')
assert all(t['min']>=17.97 and not t['bad'] for t in svgs)
early=tab('模型与算例交叉核算.csv')
films=tab('短片全解码.csv')
deliver=tab('成品校验.csv')
joined=obj('合订核验.json')
assert match(B/'四册合订本.pdf',joined['SHA256'])
assert joined['页数']==sum(i['页数'] for i in book.values()) and joined['跨册转入']==len(jumps)==2098
assert joined['内部跳转']==joined['跨册转入']+sum(i['内部链接'] for i in book.values())
system_check=''
if 'PDFKit' in joined:
 native=joined['PDFKit']
 assert all(native[k]==joined[k] for k in ('页数','书签','内部跳转','跨册转入','文献网址')) and native['最大坐标差pt']<.025
 system_check=f" macOS PDFKit 另核对每一页的页标、书签、点击区和目标坐标，最大坐标差 {native['最大坐标差pt']:.5f} pt。"
package=(A/'打包核验.txt').read_text()
assert len(deliver)==79 and {n['文件'] for n in deliver if n['文件'].startswith('实验室/图/')}=={'实验室/图/'+x for x in obj('共用资源复核.json')[0]['assets']}
assert all(match(B/r['文件'],r['SHA256']) for r in deliver)
assert match(B/'传热学自学版_离线阅读包.zip',package.split('SHA256 ')[-1].strip())
assert all(match(B/'实验室'/r['视频'],r['SHA256']) for r in films)
assert all(float(r['绝对差'])<=float(r['绝对差上限']) for r in main+new)
assert all(r['结果']=='通过' for r in early)
assert len(inter)==2 and all(not r['remote'] and not r['errors'] for _,r in inter)
assert len(jumps)==info['跨册实际定位'] and all((A/r['抽页图片']).is_file() for r in indices)
assert all(x['screen']==x['body'] and (A/'整书'/(x['name']+'.png')).is_file() for x in phone['sizes'])
assert not any(k['small'] or k['overflow'] or k['escaped'] for k in screen)
assert len(screen)==len(widths)*2
assert all(printsize[k]['页数']==r['页数'] for k,r in book.items())
motion=phone['actions']['进入和退出全屏']
assert [r['active'] for r in motion]==[True,False]
assert all(q['paused'] and abs(q['time']-38)<.1 for q in motion)
# 重建时若更换了模型或数据，不能沿用旧核验结论。
ver=[]
if (P/'Blender模型检查.csv').exists():
 raw=tab('Blender模型检查.csv',P)
 good=sum(match(P/'模型'/r['场景'],r['SHA256']) for r in raw)
 assert good==len(raw)==31
 ver.append(f"- [Blender 场景检查](../编辑源/物理图版/Blender模型检查.csv) 共 {len(raw)} 项，{good} 个文件与记录一致。")
if (P/'MATLAB重算记录.txt').exists():
 raw=re.findall(r'^([a-f0-9]{64})  (.+)$',(P/'MATLAB重算记录.txt').read_text(),re.M)
 good=sum(match(P/f,d) for d,f in raw)
 assert good==len(raw)==26
 ver.append(f"- [MATLAB 重算记录](../编辑源/物理图版/MATLAB重算记录.txt) 含脚本与数据共 {len(raw)} 项，{good} 个文件与记录一致。")
def size(kind,width):
 return next(e['sizes'][kind]['min'] for e in screen if e['width']==width and e['file']=='开始学习.html')
floor=min(r['min'] for k in screen for key,r in k['sizes'].items() if not key.startswith('短片'))
assert all(r['min']>=17.976 for k in screen for r in k['sizes'].values()) and all(v['汉字数字及拉丁希腊字母下限_pt']>=12.2 for v in printsize.values())
readcheck=obj('标题定位与对比度.json')
assert len(readcheck)==6 and all(not rec['problems'] and not rec['weak'] and rec['minfont']>=18 for rec in readcheck)
mainlocations=[rec for rec in readcheck if rec['file']=='开始学习.html']
assert len(mainlocations)==3 and all(rec['links']==info['全部题目'] and rec['tested']==len(tracks)+74+13 for rec in mainlocations)
look=obj('查题测试.json')
assert (look['exercise'],look['review'],look['withNotes'])==(info['原书习题首步'],info['原书复习题入口'],info['附条件提示'])
assert look['checked']==754 and all(v['min']>=18 and v['cards']==754 for v in look['sizes'])
assert {r['width'] for r in look['sizes']}=={320,390,1280}
assert len(tab('原书习题逐题定位.csv'))+len(tab('原书复习题逐题定位.csv'))==look['checked']
tests=[k for k in screen if k['file']=='开始学习.html']
scrolled='，'.join(str(k['width'])+' px 时有 '+str(k['scrollFigures'])+' 幅原理图需在图内横移' for k in tests if k['scrollFigures']) or '以上视口下原理图无需横移'
inlinecount=min(k['mathUnits'] for k in tests)
assert inlinecount>0
subs=[info['按章'][str(c)] for c in range(9,13)]
sum4=lambda k:sum(v[k] for v in subs)
frames=sum(int(r['解码帧']) for r in films)
movietext=''
if (A/'短片文字预检.csv').is_file():
 checks=tab('短片文字预检.csv')
 joins={r['视频']:r for r in tab('音画合成记录.csv')}
 assert len(joins)==22 and all(joins[r['视频']]['成片SHA256']==r['SHA256'] for r in films)
 assert all(r['母版H264']==r['成片H264'] and match(P/'讲解.txt',r['讲解稿SHA256']) for r in joins.values())
 counts={r['视频']:(joins[r['视频']]['母版SHA256'],r['解码帧']) for r in films}
 consistent=len(checks)==len(films) and {r['视频']:(r['SHA256'],r['编码帧']) for r in checks}==counts
 consistent=consistent and all(match(P/n,r[n]) for r in checks for n in ['排片.cjs','双屏影片.js','设备与设计影片.js','分镜.txt'])
 if consistent:
  assert all(int(r['最低设计字级'])>=(59 if r['画面']=='竖屏' else 39) and float(r['最小边距'])>=8 and 0<int(r['去重时刻'])<=int(r['编码帧']) for r in checks)
  counttimes=sum(int(r['去重时刻']) for r in checks)
  countboxes=sum(int(r['文字框']) for r in checks)
  movietext=f"静音母版合成时按编码时间遍历横竖两版，合并重复静帧后查了 {counttimes:,} 个时刻、{countboxes:,} 个文字框。[母版文字预检](短片文字预检.csv)与[加音记录](音画合成记录.csv)逐一对应，22 份 H.264 视频码流一致。"
 else:raise AssertionError('母版记录或脚本已更新，请先重做文字框预检')
extra=info['增补'];sound=tab('讲解音轨.csv');timeCheck=obj('时间推进复核.json')
assert extra['解码音轨']==len(sound)==22 and len(tab('逐段音量.csv'))==2*extra['讲解段']
assert all(joins[t['视频']]['成片H264']==t['H264'] and joins[t['视频']]['成片AAC']==t['AAC'] for t in sound)
assert all(r['voices']==11 for name,r in inter)
stops=sum(int(r['定位点']) for r in films if '/' not in r['视频'])
duration=sum(int(r['秒']) for r in films if '/' not in r['视频'])
edit=obj('精简/精简统计.json')
actual=obj('精简/主线实测.json')
compare=edit['汇总']
assert match(B/'开始学习.html',edit['当前入口SHA256'])
assert match(S/'追溯/前版主线.json',edit['基准摘要SHA256'])
assert len(obj('精简/样页检查.json')['result'])==len(actual)==74
def pair(key):return ' → '.join(f'{x:,}' for x in compare[key])
def human(xs):return ' → '.join(f'{x:,}' for x in xs)
def change(p):return round(100*(p[1]/p[0]-1),1)
svgstates=obj('全书原理图逐状态.json')
assert not any(x['bad'] or x['scroll'] for x in svgstates)
ss=[x for x in svgstates if x['unit']=='px'];pp=[x for x in svgstates if x['unit']=='pt']
assert len(set(i['fig'] for i in ss))==len(pp)==info['矢量图']>=159
zooms=obj('放大检查.json')
assert [r['width'] for r in zooms]==[320,390,1280]
assert all(len(r['results'])==len(pp)+19 and min(r['minSize'],r['minWords'])>=17.976 and not any(r[k] for k in ('out','over','empty','tiny')) for r in zooms)
strokes=obj('图线复核.json')
assert [(x['fig'],x['s']) for x in svgstates]==[(x['fig'],x['state']) for x in strokes]
n_cross=sum(len(x['candidates']) for x in strokes)
selection=tab('精简/按章对照.csv')
report_body=['# 传热学自学版 · 全书修订与版面复核','',
 '[打开教材](../开始学习.html)　[逐节看首屏和纸页](精简/逐节查看.html)　[实验图解](../实验室/实验图解.html)　[纸本抽页](本批抽页索引.csv)　[资料与扫描本疑点](参考研读与编辑记录.md)','',
 f"0–12 章共 74 节。{edit['主线变动节数']} 节主线字符有变动，总计 {pair('main')}，变动 {edit['主线变动百分比']}%。现有 {compare['steps'][1]} 个例块、{compare['figures'][1]} 幅原理图、{compare['experiments'][1]} 组装置和 {compare['qs'][1]} 道章题。",'',
 '| 章 | 节数 | 前版主线 | 本版主线 | 变动 |','|---|---:|---:|---:|---:|']
for r in selection:
 report_body.append(f"| {r['章']}　{r['学科名称']} | {r['节数']} | {int(r['前版主线']):,} | {int(r['本版主线']):,} | {r['主线变动百分比']}% |")
rows=report_body+['',
 "对照采用本轮开始前第 6 次编辑交付的 74 节，变动按本版相对前版计算，正值为增长。两次读取均在浏览器 1280 px 宽视口下进行。主线计节内导入、正文、例题、辨析框与预测题干的非空字符，计入行内公式，不计自动例号、标题、单列公式、图表、选读和题答。图式表另计可见图注、标记和单列式，排除控制按钮、动态读数及重复转置表。选读为展开后的内容字符，不计折叠标题。字符数不代表学习耗时。见[按章数据](精简/按章对照.csv)、[逐节数据](精简/逐节对照.csv)与[基线标识](精简/精简统计.json)。",'',
 f"含图式表的主线 {pair('compact')}。选读 {pair('plus')}。两者合计 {human(edit['图式表及选读'])}，变动 {change(edit['图式表及选读'])}%。章题题干 {pair('task')}，提示、解析与错因 {pair('answer')}。题答不计自动题号和导航。",'',
 '## 跟算与复习','',
 f"[四步例数值](四步例复算.csv) {info['教学']['四步例']} 例、{info['教学']['数值回查']} 项。[预测题](先猜实测.json) {info['教学']['先猜后验']} 道，含窄屏和回车键测试。[纸电实测](教学实测.json) 记录 {info['教学']['短选读就地']} 处短选读就地排印。",
 f"复试口述与追问 {info['教学']['口述与追问']} 道。4 张[选式速查](手册关系复核.csv)复核 {info['教学']['速查复核']} 项。3 天、30 天清单的 {info['教学']['清单题组']} 组 [题号](复习清单映射.csv) 均有[练习册起页](复习清单起页.csv)。按天累计分别为 {info['教学']['两套题次'][0]} 和 {info['教学']['两套题次'][1]} 题次，含考研清单末日复测。口述和训练按教学需要选编，未按院校真题频率排名。",'',
 '## 离线学习工具','',
 f"主入口 {info['离线自学']['正式入口字节']:,} 字节，实验室 {info['离线自学']['实验室字节']:,} 字节。两个入口与印刷底稿核对 26 张装置图、22 张封面及 22 份 MP4 相对路径。[共用资源](共用资源复核.json)均在本地。",
 f"[目录与进度](进度与目录实测.json)覆盖六档视宽、148 个节末链接、509 题三态、408 组筛选、错题复刷、重载、备份、取消与撤销。模拟存储受限，另用 9 个异常文件检验导入保护。",
 f"[独立复算](随堂计算复算.csv)核对 {info['离线自学']['随堂数值']:,} 个数值。[界面实测](计算器实测.json)核对 {info['离线自学']['读数实测']:,} 个显示读数与 {info['离线自学']['防错实测']} 次无效输入。三组工具包括非稳态导热、辐射（两个入口）和换热器。",
 '[手机目录](学习工具/390快捷目录.png)　[桌面目录](学习工具/1280目录与图解.png)　[自评](学习工具/390自评.png)　[错题本](学习工具/390错题本.png)　[非稳态](学习工具/390计算-time.png)　[波段](学习工具/390计算-band.png)　[遮热屏](学习工具/390计算-screen.png)　[换热器](学习工具/390计算-hx.png)','',
 '## 补充内容核验','',
 f"第 9 章和第 10 章的主线、例题和插图数见上表及章级对照。逐节检查保留原有 316 个知识点与 159 幅图。13 张选型卡在主教材的第 {', '.join(map(str,info['模型选型卡页']))} 页。附录 B 为第 {info['常用简表页'][0]} 至 {info['常用简表页'][-1]} 页。",'',
 f"[工程简表](工程简表复算.csv)共 {len(tab('工程简表复算.csv'))} 项对照，含保留值与重算值。[取值与误差说明](工程数据来源.md)列出版本、条件和独立算法。§10.3 与 §10.4 共 18 条曲线的 2898 个计算点与 90 组效能反算已由 Python 独立检查。",'',
 '## 首屏与实际改动','',
 f"390 × 844 px 的 74 节首屏平均可见 {pair('n')} 个非空字符，标题相关字符 {pair('heading')}，首段距离屏幕顶边平均 {pair('lead')} px。以节号为起点，首组装置读数完全进入首屏的节数 {pair('initial')}。计数按逐字范围估算，不含固定导航和题目。各节首屏均来自正式入口。",'',
 '- [§1.1](精简/逐节查看.html#1.1) 分列热量、冷却时间和平均功率。平均功率为 4200 J ÷ 60 s = 70 W。',
 '- [§2.1](精简/逐节查看.html#2.1) 先用一维导热式读出热流方向，再用两个已知温度下的导热系数做插值。',
 '- [§3.1](精简/逐节查看.html#3.1) 在冷却工况下对照表面与板心。平均温度用下标 m，储能图明确为另一个恒功率加热算例。',
 '- [§7.2](精简/逐节查看.html#7.2) 三级标题与装置合排。C 点读数为膜厚 35.11 μm、热流密度 38.65 kW/m² 和累计流量 1.096 g/min。整体潜热功率 41.23 W。',
 '- [§8.2](精简/逐节查看.html#8.2) 谱峰、带内辐射力和份额同时标示。保留未舍入值相乘后才报 147.97 W/m²。','',
 '## 纸本与练习','',
 '| 成品 | 页数 | 书签 | 册内链接 | 跨册链接 | 普通汉字下限（pt） |',
 '|---|---:|---:|---:|---:|---:|']
for k,r in book.items():
 rows.append(f"| [{k}](../{k}.pdf) | {r['页数']} | {r['书签']} | {r['内部链接']} | {r['跨册链接']} | {printsize[k]['汉字最低字号_去除上下标后_pt']:.3f} |")
rows+=['',
 f"全套 {info['全部题目']} 道原创题，含诊断 {info['诊断']} 道、章题 {info['章节训练']} 道和模拟题 {info['模拟']} 道。每题可回到具体的三级知识点。逐项对照[题号与回学位置](训练映射.csv)、[书签与正文](目录与正文定位.csv)、[跨册目标页及纵坐标](跨册跳转.csv)。第 0–12 章各节有 L1 题和 L3 或以上的独立题。",'',
 f"四册常规文字约 12.25 pt。按 A4 原尺寸读取 PDF 的[逐页字形、边界与左缘行首标点](纸本逐页检查.csv)及[汉字字号](纸本字号.csv)，按册统计低于 12.2 pt 的汉字、数字及拉丁和希腊字母，共 {sum(v['12.2pt下汉字数字字母数'] for v in printsize.values())} 个，计数与数学上下标和积分限一致。多位数和小数另按完整数字组核对。见[逐组记录](纸本小字复核.csv)。{len(info['装置同页'])} 幅装置的标题、渲染图与说明底栏在同页。",'',
 f"主教材[中文主题索引](中文主题索引.png)自 p.{extra['中文起页']} 起，[英文索引](英文主题索引.png)自 p.{extra['英文起页']} 起。{extra['主题词']} 个词覆盖全部 74 节。核对 [中英文定位](中英文主题定位.csv) 的 {extra['索引定位']} 行名称、知识点号、印刷页与点击位置。两个目录共 [检索](主题词检索.json) {extra['双语检索']:,} 次，首条均为指定知识点。",'',
 '## 屏幕、图和短片','',
 f"§4.5 对比[显式失稳](时间推进/390显式失稳.png)与[单点升温](时间推进/1200单点升温.png)。[独立复算](时间推进复算.csv)覆盖 2 种初温、3 个时间步、{extra['时间层']} 个时间层，{extra['推进温度值']:,} 个温度值最大差 {timeCheck['最大差K']:.2g} K。[实际交互](推进实测.json)核对 {extra['推进曲线点']:,} 个折线坐标和 {extra['推进读数']:,} 个读数。时间精确解仍有空间离散误差。",'',
 f"本机 Chrome 使用 {', '.join(map(str,widths))} px 宽视口检查两个离线入口。正文段落在 390 px 和 1280 px 下分别为 {size('正文段落',390)} 和 {size('正文段落',1280)} px。普通文字、公式基准字号和 SVG 缩放后文字抽测下限 {floor:g} px，数学上下标另计。{scrolled}。另查紧挨单位的 {inlinecount} 组行内数学式，单位与公式保持同行。按正常内嵌播放区域换算，横屏和竖屏字幕的设计字级下限分别为 {min(r['sizes']['短片横屏预计']['min'] for r in screen if '短片横屏预计' in r['sizes']):.2f} 和 {min(r['sizes']['短片竖屏预计']['min'] for r in screen if '短片竖屏预计' in r['sizes']):.2f} px。视频下方另有同步文字。片内文字按画布设计和显示宽度估计，未逐帧测量字形。见[全书屏幕字号](全书屏幕字号.json)。",'',
 f"[标题定位与对比度](标题定位与对比度.json)在 320、390、1280 px 宽度下各定位 {mainlocations[0]['tested']} 处章、节和知识点，核对固定导航与标题的间距、题尾回看和读屏名称。对两个入口的纯色背景普通文字计算前景与背景的相对亮度对比，最低 {min(x['worst'] for x in readcheck):.2f}∶1。此项不含图内标注、数学式、视频、透明叠层及操作状态切换。",'',
 f"另将 {len(pp)} 幅原理图在 5 种屏幕宽度下逐一切换并复原，计 {len(ss)} 个状态，另核对 {len(pp)} 个纸本状态。图中文字换算下限为 {min(t['font'] for t in ss):.3f} px 和 {min(t['font'] for t in pp):.3f} pt。见[文字边界和重叠检查](全书原理图逐状态.json)。[放大检查](放大检查.json)在 320、390 和 1280 px 下各打开 178 幅图解，核对放大后的文字边界、字号和对话框。[图线复核](图线复核.json)另抽样曲线与文字框相交处，筛出 {n_cross} 项候选。该方法只用于定位，仍需人工判断引线与标注是否清晰。",'',
 f"[两入口交互](离线播放与交互.json)逐一切换并复原装置，测试视频播放、暂停、进度和 {stops} 个定位点。[整书抽查](整书/抽查记录.json)另测题答分开揭示、放大、黑体短片在第 38 秒横竖切换和进出全屏。",'',
 f"[全解码](短片全解码.csv)覆盖 {info['短片']} 部可选普通话讲解短片的横竖两版，共 {frames:,} 帧。单方向合计 {duration} 秒。[定位点及同步文字](短片片段核对.csv)附成品帧名。{movietext}",'',
 f"讲解用本地语音模型合成，网页默认静音。[讲稿与时间](讲解时间.csv)含 {extra['讲解段']} 段。对每个文件[独立解码音轨](讲解音轨.csv)并复核[句首、句尾和停顿](逐段音量.csv)。同片两种布局的音轨相同，综合响度 {min(float(q['综合响度LUFS']) for q in sound):.2f} 至 {max(float(q['综合响度LUFS']) for q in sound):.2f} LUFS。两个入口均逐片验证默认静音、讲解切换、音量与播放定位。",'',
 '[换热器测温线](图版/测温线-390.png)逐截面核对曲线、管道标记与解析解。4 个工况各 101 处。散热板从[换位前](图版/换位A-390.png)到[换位后](图版/换位B-390.png)，逐一操作 15 种排法，核对两处固定热源和 5760 个格心热平衡。每块划 8 × 8 格时，3 种排法的格心峰值不超过 40 °C。见[两个入口的三种宽度测试](截面与换位实验.json)。','',
 '## 图文复核入口','',
 '[散热板 15 种排法全图](../编辑源/物理图版/散热板排法对照.png)用同一温标对照两种温度场，再按峰值排序。可在本机运行 [MATLAB 绘图函数](../编辑源/物理图版/plateTemperatureFigure.m)。','',
 f"本批 [逐项内容定位](逐项内容定位.csv) 收录全书 {len(tracks)} 个三级知识点、相应例题图号、选读和题目回看位置。[专题图检查](专题图/图幅检查.json) 覆盖第 9–12 章 {sum4('矢量图')} 幅原理图，在 320、390、940 px 下分别检查，共 {len(svgs)} 种组合。",'',
 '- [方板投影](正文9.1可见性.png)　[三面槽](正文9.3三面槽.png)　[遮热屏](装置-shield.png)　[无屏与插屏](视频实帧/shield-18s竖屏.png)',
 '- [套管换热器](装置-exchanger.png)　[顺逆流同轴对照](正文10.3同轴对照.png)　[手机读数](图版/手机-exchanger.png)　[同端温差](视频实帧/exchanger-26s竖屏.png)',
 '- [蒸发管](装置-diffusion.png)　[气膜浓度](正文11.1气膜.png)　[净通量](视频实帧/diffusion-27s竖屏.png)　[反应层](正文11.3浓度剖面.png)',
 '- [散热板](装置-layout.png)　[热路](正文12.2热路.png)　[两方案对比](视频实帧/layout-38s.png)　[局部放大](视频实帧/layout-38s竖屏.png)',
 '- [练习册](练习册10.5.png)　[解析册](解析册10.5.png)　[复习手册](复习10.png)　[手机答题](整书/答题10.5-5.png)',
 '- [手机入口](整书/手机学习入口.png)　[窄屏物性表](整书/窄屏物性表.png)　[平板线算图](整书/320-chart.png)　[沸腾曲线](整书/320-boil.png)',
 '- [肋片微段](正文2.4肋片微段.png)　[达到目标温度的时间](正文3.3到温时间.png)　[网格误差](正文4.5网格误差.png)　[波段面积](正文8.2带内面积.png)',
 '- [平板风洞](装置-windplate.png)　[管束](装置-tubebank.png)　[单管例题](正文6.2单管例.png)　[核态沸腾双向计算](正文7.5双向计算.png)',
 '- [竖壁凝结](装置-condense.png)　[三测点计算](正文7.2三测点.png)　[凝结实帧](视频实帧/condense-34s.png)',
 '- [黑体光谱](装置-spectrometer.png)　[探头接收](正文8.2探头.png)　[横屏末段](视频实帧/spectrometer-38s.png)　[竖屏末段](视频实帧/spectrometer-38s竖屏.png)',
 '- [练习册](练习册7.2.png)　[解析册](解析册7.2.png)　[考试复习手册](复习7.png)','',
 f"第 9–12 章[复算表](第九至十二章独立数值复算.csv) {len(new)} 项。平行方板闭式核对积分，三壁腔核对辐射网络，换热器四工况各取 101 个截面，气膜检查 101 处总通量。板温另用 [C++ 求解器](../编辑源/物理图版/板温对算.cpp) 的[两种方法](../编辑源/物理图版/板温独立解.csv) 各核 15 种排法与 6 档网格。见[冷端偏差及最佳排法](散热板网格与排法.csv)。",'',
 f"第 5–8 章[独立计算对照](第五至八章独立数值复算.csv) {len(main)} 项，[早期章节模型与算例对照](模型与算例交叉核算.csv) {len(early)} 项。计数按计算项目，含同一模型不同取点，不表示逐题证明。",'',*ver,'',
 '## 阅读包与边界','',
 f"[四册合订本](../四册合订本.pdf)的 {joined['页数']} 页与分册逐页文字和 72 dpi 画面一致。{joined['跨册转入']:,} 处跨册位置已改为同一文件内的链接，连同原有目录等共 {joined['内部跳转']:,} 处。[合订核验](合订核验.json)记录 {joined['书签']} 个书签及 {joined['文献网址']} 个参考网址。{system_check} 本机 PDFKit 在分册模式下会误读中文目标文件名，屏幕阅读宜选合订本。",'',
 f"[离线阅读包](../传热学自学版_离线阅读包.zip)内有 {len(deliver)} 个[成品文件](成品校验.csv)。独立解压比对全部字节，再以本地文件打开两入口。见[包校验](打包核验.txt)和[构建记录](构建记录.txt)。",'',
 f"[原书习题](原书习题逐题定位.csv) {look['exercise']} 道和[复习题](原书复习题逐题定位.csv) {look['review']} 道，均提供起页、首查知识点和第一步，其中 {look['withNotes']} 条附条件提示或疑点。[查题记录](查题测试.json)核对全部题号输入和下拉选择，另查关键词、题号直达和返回。见[目录](整书/学科目录.png)和[查题](整书/原书查题.png)实图。导读未提供原题全文或完整解答。扫描本疑点未经出版方确认。",'',
 '装置为三维示意，结果来自模型与题设。未进行实体实验、实体手机和印刷打样、真人试学或所有阅读器兼容测试。分页和跨册跳转可能受字体、浏览器或阅读器权限影响。','']
if (A/'WebKit阅读尺寸.json').is_file():
 wk=obj('WebKit阅读尺寸.json')
 if all(match(B/name,sha) for name,sha in wk['指纹'].items()):
  allwk=wk['测量']
  assert len(allwk)==len(wk['视口'])*2 and all(r['pass'] for r in allwk)
  rows.extend([f"[macOS WebKit 独立检查](WebKit阅读尺寸.json)对两个本地入口各验 {len(wk['视口'])} 档视口宽度，范围 {min(wk['视口'])}–{max(wk['视口'])} px。展开折叠内容后检查普通文字、公式、单位组合、图和横向溢出。结果仅适用于本机 WebKit。",''])
rebuild=A/'独立重建记录.txt'
if rebuild.is_file() and package.split('SHA256 ')[-1].strip() in rebuild.read_text():
 rows.extend(['[从空目录独立重建](独立重建记录.txt)只输入编辑源、阅读说明和 22 份视频。逐页比较四册的文本和 72 dpi 渲染，另核对书签及两份离线网页。',''])
linklog=obj('本地链接与检索.json')
assert linklog['阅读说明.md']['local']==len(re.findall(r'\]\(([^)]+)\)',(B/'阅读说明.md').read_text()))
rows.extend([f"[本地链接与检索](本地链接与检索.json)检查两份网页和阅读说明共 {sum(t['local'] for t in linklog.values())} 处本地目标，含运行脚本后出现的互动入口。另试搜 {len(linklog['开始学习.html']['search'])} 个学科词。外部文献只计链接，不联网。",''])
report='\n'.join(rows)
for url in re.findall(r'\]\(([^)]+)\)',report):
 path,_,fragment=url.partition('#')
 assert (A/path).is_file(),url
 if fragment:assert path=='精简/逐节查看.html' and fragment in {r['i'] for r in actual},url
(A/'本批核验说明.md').write_text(report)
print('核验报告',len(deliver),'份成品，',len(indices),'个重点抽页索引。',*ver)

