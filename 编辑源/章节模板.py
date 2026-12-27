"""教学正文与配套题通用渲染器。"""
from pathlib import Path
from mathml import display,inline,tab
from html import escape
import 实验图 as labs
import re
guess={a[0]:a[1:] for a in (s.split('|') for s in Path(__file__).with_name('先猜.txt').read_text().splitlines())}
steps=['题意与已知','模型与假设','分步求解','物理校验']
def predict(k):
 q,l,r,n,why=guess[k]
 assert n in ('0','1') and l!=r
 return (f'<div class="predict" data-point="{k}" data-right="{n}" role="group" aria-labelledby="ask{k}"><div id="ask{k}"><b>先猜一猜</b>　{q}</div>'
         f'<div class="web picks"><button type="button" aria-pressed="false">{l}</button><button type="button" aria-pressed="false">{r}</button></div>'
         f'<div class="why" role="status" aria-live="polite"><strong>{(l,r)[int(n)]}。</strong>{why}</div></div>')
def headings(units):
 info={}
 for i,(_,_,lines,_) in units.items():
  for l in lines:
   if l.startswith('+'):
    sec,s=l[1:].split(maxsplit=1)
    assert sec.startswith(i+'.') and sec not in info and '？' not in s and '?' not in s
    info[sec]=s.strip()
 return info
def render(lines,i,figs):
 out=[];j=e=0;deep=0;more=False
 for idx,line in enumerate(lines):
  k,v=line[0],line[1:].strip()
  if k==':':
   assert not more
   deep+=1;more=True
   body=f'<details class="extend" id="x{i}-{deep}"><summary>{v}</summary>'
  elif k==';':
   assert more;more=False;body='</details>'
  elif k=='@':
   j+=1;figs.append((i,v));body=f'<figure title="图 {i}·{j}" data-fig="{v}"></figure>'
  elif k=='$':
   assert labs.specs[v][0].startswith(i+'.')
   # 三级知识点紧挨装置时，共用一个带编号的标题。
   label=None
   if out and out[-1].startswith('<h3 id="s'+labs.specs[v][0]+'">'):
    label=out.pop()
   body=labs.card(v,heading=label)
  elif k=='&':body=display(v)
  elif k=='%':body=tab(v)
  elif k=='=':body=f'<div class="eq">{inline(v)}</div>'
  elif k=='!':
   e+=1
   first=f'<b>例 {i}·{e}　</b>'
   if '|' in v:
    fields=v.split('|')
    assert len(fields)==4 and all(fields) and not more
    body='<aside class="worked">'+''.join(f'<div>{first if n==0 else ""}<strong>{k}</strong>　{inline(fields[n])}</div>' for n,k in enumerate(steps))+'</aside>'
   else:body=f'<aside>{first}{inline(v)}</aside>'
  elif k=='~':
   name,p=v.split('|',1);body=f'<div class="check"><b>{name}</b>　{inline(p)}</div>'
  elif k=='+':
   sec,title=v.split(maxsplit=1);body=f'<h3 id="s{sec}"><span>{sec}</span>　{title}</h3>'
  elif k=='>':
   name,p=v.split('|',1);body=f'<h4>{name}</h4><p>{inline(p)}</p>'
  else:body='<p'+(' class="scene"' if idx==0 else '')+'>'+inline(line)+'</p>'
  if k=='+' and sec in guess:
   # 保持装置与共用标题紧邻，三处先问再一同读图。
   if idx+1<len(lines) and lines[idx+1].startswith('$'):out.append(predict(sec))
   else:body+=predict(sec)
  out.append(body)
 assert not more
 return ''.join(out)
def deeper_print(text):
 follow=[]
 pat=r'<details class="extend" id="([^"]+)"><summary>(.*?)</summary>(.*?)</details>'
 def remove(m):
  key,title,body=m.groups()
  extra=" long" if len(re.sub(r"<.*?>","",body))>490 or body.count("<table")+body.count("<figure")+body.count('class="display"')>4 else ""
  plain=re.sub(r'<[^>]*>|\s+','',body)
  if len(plain)<250 and not re.search(r'<(?:figure|svg|img|video|table)\b|data-lab=',body):
   return f'<div class="printedMore direct closeRead" data-read="{key}"><h4>{title}</h4>{body}</div>'
  # 末尾唯一一则选读按排印结果就地接读，跨到下一页时保留页码提示。
  if key in {'x3.5-1','x5.2-1','x8.6-1','x11.3-1','x11.3-2','x8.4-3','x8.4-4'} or (not follow and m.end()==len(text) and key not in {'x2.1-1','x9.4-1'}):
   return f'<div class="printedMore direct{extra}"><h4>{title}</h4>{body}</div>'
  follow.append(f'<div class="printedMore{extra}"><h4 id="{key}">{title}<a href="#from-{key}">返回正文</a></h4>{body}</div>')
  return f'<a id="from-{key}" class="toMore" href="#{key}">{title}</a>'
 text=re.sub(pat,remove,text,flags=re.S)
 return text+''.join(follow)
def qrender(q,m,term,link):
 code,l,t,h,a,e,r=q
 top=f'<div class="q" id="q{code}"><strong>{code}　L{l}</strong>　{inline(t)}'
 sol=f'<p>{inline(a)}</p><b>易错点　</b>{inline(e)}　'
 if m=='web':
  return top+f'<div class="reveals"><details><summary>第一步</summary>{inline(h)}</details><details id="a{code}"><summary>解答与错因</summary>{sol}<span class="backlinks"><a href="#s{r}" aria-label="回看 §{r} {term(r)}">回看 §{r}</a>　<a href="#q{code}">返回题目</a></span></details></div></div>'
 if m=='a':return top+f'<p><b>第一步　</b>{inline(h)}</p>'+sol+f'<span class="backref">回看 §{r}</span></div>'
 rules=2 if code.startswith('D') else 4 if code.startswith(('F','G')) else 3
 return top+'<div class="space" aria-hidden="true">'+'<span></span>'*rules+'</div></div>'
def guided(i,sub,link):
 return ''.join(link(sec,sec+' '+name) for sec,name in sub.items() if sec.startswith(i+'.'))
def starters(diag,mode,qfunc,page):
 desc='<p>写出答案和单位，再按节号查漏。</p>'
 if mode=='main':
  body=''.join('<div class="drow"><b>'+q[0]+'</b>　'+q[2]+f'　<a href="#s{q[6]}">§{q[6]}</a></div>' for q in diag)
  return page('第 0 章　前置知识诊断',desc+body+'<p>作答后核对下列结果。详解见解析册 D1–D9。</p><div class="check">D1　18 kJ　　D2　25 °C、298.15 K　　D3　−1000 K/m　　D4　300 J　　D5　4 W/m²　　D6　2 K　　D7　10000，无量纲　　D8　6 min　　D9　3、0</div>','diagnosis')
 text=desc if mode!='a' else '<p>按题号找出第一处错步。</p>'
 if mode=='web':text+='<p>先做再核对。标作错题后，可在下方回看知识点。</p>'
 body=''.join(qfunc(q,mode) for q in diag)
 if mode=='web':body+='<div class="check" id="relearn"><b>课前自测回看</b><div aria-live="polite">尚未标记。</div></div>'
 return page('第 0 章　前置知识诊断',text+body,'diagnosis')
def split_questions(q):
 assert q==sorted(q,key=lambda x:(int(x[1]),tuple(map(int,x[-1].split('.'))))),q[0][0]
 return q
def practice_section(code,title,q,m,renderq):
 ordered=split_questions(q)
 intro=f'<h3 class="qtitle" id="train{code}">{code}　{title}</h3>'
 return '<div class="set">'+intro+''.join(renderq(t,m) for t in ordered)+'</div>'
def practice_web(i,name,q,renderq):
 a=split_questions(q)
 return '<div class="tasks" id="train'+i+'"><h4>独立训练 · §'+i+'</h4>'+''.join(renderq(x,'web') for x in a)+'</div>'
