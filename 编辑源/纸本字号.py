"""按 PDF 的实际字级核对中文、数字和拉丁、希腊字母。数学脚标与积分限另计。"""
from pathlib import Path
from xml.etree.ElementTree import fromstring
from collections import Counter
import fitz,re,unicodedata,csv,json
root=Path(__file__).resolve().parent.parent
out=root/'核验'
def norm(text):
 # 同一字形在 Type 3 原始字形流中可能是康熙部首。⻓ 不在通用 NFKC 转换里。
 return unicodedata.normalize('NFKC',text.replace('⻓','长'))
def han(text):return re.findall(r'[\u3400-\u9fff]',text)
def letters(text):return re.findall(r'[a-zA-Z0-9α-ωΑ-Ω\u3400-\u9fff]',text)
def nums(text):return re.findall(r'\d+(?:\.\d+)?',text)
def source_caps(n):
 txt=(root/f'印刷底稿/{n}.html').read_text()
 txt=re.sub(r'<script.*?</script>','',txt,flags=re.S)
 allowed=Counter();numbers=Counter()
 def note(raw):
  s=norm(raw)
  allowed.update(letters(s));numbers.update(nums(s))
 def visit(node):
  if node.tag.split('}')[-1] in ('msub','msup','msubsup','mroot','mover','munder','munderover'):
   # 嵌套的下标只计一次，不能给小字留双倍名额。
   # 上标内的 β₁² 是两个独立的数字组；按源节点留分隔，避免误算成 12。
   for sub in node[1:]:note(' '.join(sub.itertext()))
   visit(node[0]);return
  for v in node:visit(v)
 for src in re.findall(r'<math [^>]+>.*?</math>',txt,flags=re.S):visit(fromstring(src))
 for script in re.findall(r'<su[bp][^>]*>(.*?)</su[bp]>',txt):note(script)
 return allowed,numbers
rows=[];stats={};low=[];groups=[]
for name in ('主教材','练习册','解析册','考试复习手册'):
 d=fitz.open(root/(name+'.pdf'));subs=Counter();numbers=Counter();counts=Counter();normal=Counter()
 for p in d:
  page=p.number+1;ordinary=Counter();small=Counter()
  for sp in p.get_texttrace():
   z=round(sp['size'],3)
   text=norm(''.join(chr(code) for code,*_ in sp['chars']))
   tokens=letters(text)
   if not tokens:continue
   chars=han(text)
   if z<12.20:
    subs.update(tokens);numbers.update(nums(text))
    small.update(chars)
    info=[name,page,round(sp['bbox'][0],1),round(sp['bbox'][1],1),z]
    if chars:low.append(info+[''.join(chars)])
    groups.append(info+[text])
   else:
    if chars:ordinary[z]+=len(chars)
    normal[z]+=len(tokens)
  assert ordinary,(name,page)
  counts.update(ordinary)
  rows.append([name,page,min(ordinary),sum(ordinary.values()),sum(small.values()),''.join(sorted(small.elements()))])
 allowed,units=source_caps(name)
 assert subs==allowed,(name,'小字与数学脚标不符',subs-allowed,allowed-subs)
 assert numbers==units,(name,'数字组含小数与脚标不符',numbers-units,units-numbers)
 hcount=sum(subs[k] for k in subs if han(k))
 stats[name]={'页数':len(d),'汉字最低字号_去除上下标后_pt':min(counts),'12.2pt下汉字数':hcount,'数学上下标汉字总数_源':sum(allowed[k] for k in allowed if han(k)),'字级和字数':sorted(counts.items()),'汉字数字及拉丁希腊字母下限_pt':min(normal),'12.2pt下汉字数字字母数':sum(subs.values()),'数学脚标数字组':sum(numbers.values()),'多位数与小数组':sum(v for k,v in numbers.items() if len(k)>1)}
 print(name,len(d),'页，普通字级下限',min(normal),'pt，低于 12.2 pt 的汉字、数字和字母计',sum(subs.values()),'个，与数学脚标及积分限逐字符计数相等。')
for name,items in [('纸本字号',[['文件','页','汉字最小字号 pt（排除数学上下标）','普通汉字数','低于 12.2 pt 汉字数','下标与上标']]+rows),('纸本下标复核',[['文件','页','x / pt','y / pt','字号 / pt','字符']]+low),('纸本小字复核',[['文件','页','x / pt','y / pt','字号 / pt','含字母数字或汉字的小字组']]+groups)]:
 with (out/f'{name}.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(items)
(out/'纸本字号统计.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2))
