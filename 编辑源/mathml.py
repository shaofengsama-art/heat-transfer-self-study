"""Small offline MathML writer for display lines and inline pieces.
Source is UTF-8. Only mapped commands are accepted. No network assets."""
import re
from html import escape
roman=['sin','cos','arctan','tan','sinh','cosh','tanh','exp','erf','erfc','ln','log','cot','Re','Bi','Fo','Pr','Nu','Kn','Gr','Ra','Pe','St','NTU','Sh','Sc','Le','max','min','sgn','lim']
symbols={'ll':'<mo>≪</mo>','gg':'<mo>≫</mo>','d':'<mi mathvariant="normal">d</mi>','sum':'<mo largeop="true">∑</mo>','int':'<mo largeop="true">∫</mo>','pi':'<mi>π</mi>','infty':'<mi>∞</mi>','pm':'<mo>±</mo>','to':'<mo>→</mo>',',':'<mspace width="0.16em"/>',';':'<mspace width="0.32em"/>','quad':'<mspace width="0.75em"/>','cdot':'<mo>·</mo>'}
def box(tag,t):return f'<{tag}>{t}</{tag}>'
class Expr:
 def __init__(self,s):self.s=s;self.i=0
 def peek(self):return self.s[self.i:self.i+1]
 def eat(self,n=1):
  c=self.s[self.i:self.i+n];self.i+=n;return c
 def m(self,r):
  match=re.match(r,self.s[self.i:])
  return self.eat(len(match[0])) if match else ''
 def arg(self):
  while self.peek()==' ':self.eat()
  if self.peek()!='{':return self.atom()
  self.eat();body=self.row();assert self.eat()=='}',self.s
  return body
 def atom(self):
  if self.peek() in ('(', '['):
   a=self.eat();z=')' if a=='(' else ']';inside=self.row(z);assert self.eat()==z,self.s
   return box('mrow',box('mo',a)+inside+box('mo',z))
  if self.peek()=='{':return self.arg()
  if self.peek()=='\\':
   self.eat();cmd=self.m('[A-Za-z]+') or self.eat()
   if cmd in roman:return '<mi mathvariant="normal">'+cmd+'</mi>'
   if cmd in symbols:return symbols[cmd]
   if cmd=='frac':return box('mfrac',self.arg()+self.arg())
   if cmd=='sqrt':return box('msqrt',self.arg())
   if cmd=='root':
    degree=self.arg();return box('mroot',self.arg()+degree)
   if cmd in ['bar','dot','vec','hat']:
    accent={'bar':'‾','dot':'˙','vec':'→','hat':'^'}[cmd]
    return '<mover accent="true">'+self.arg()+'<mo stretchy="true">'+accent+'</mo></mover>'
   if cmd in ['text','rm']:
    assert self.eat()=='{',self.s;v=self.m('[^{}]+');assert self.eat()=='}',self.s
    return '<mtext>'+escape(v)+'</mtext>' if cmd=='text' else '<mi mathvariant="normal">'+escape(v)+'</mi>'
   raise ValueError((cmd,self.s))
  if self.peek().isdigit():return box('mn',self.m('[0-9]+(?:[.][0-9]+)?'))
  if self.peek() and '\u3400'<=self.peek()<='\u9fff':return box('mtext',self.m('[\u3400-\u9fff]+'))
  for term in sorted(roman,key=len,reverse=True):
   if self.s.startswith(term,self.i):return '<mi mathvariant="normal">'+self.eat(len(term))+'</mi>'
  c=self.eat();assert c and c not in '}^_\\',self.s
  if c in '∑∫':return '<mo largeop="true">'+c+'</mo>'
  if c in '*+-=−×·/⋅≈≡→⇒↔≤≥><∝≠±∓∇∂,，:|∣()[]∞⋯…′″∥':
   return box('mo',escape(c.replace('-','−')))
  return box('mi',escape(c))
 def row(self,close="}"):
  body=''
  while self.peek() and self.peek()!=close:
   if self.peek()==' ':self.eat();continue
   b=self.atom();lo=hi=''
   # 在相乘的系数和函数名之间留空，避免把 B 和 sinh 看作同一个符号。
   if body and not body.endswith(('</mo>','/>')) and re.fullmatch(r'<mi mathvariant="normal">(?:sin|cos|tan|sinh|cosh|tanh|arctan|cot|erf|erfc|ln|log|exp)</mi>',b):
    body+=symbols[',']
   while self.peek() in ('^','_'):
    if self.eat()=='^':
     assert not hi,self.s;hi=self.arg()
    else:
     assert not lo,self.s;lo=self.arg()
   if not hi and self.peek() in ('′','″'):hi=box('mo',self.eat())
   if lo or hi:
    if '∑' in b[:26] or 'lim<' in b:tag='munderover' if lo and hi else 'munder' if lo else 'mover'
    else:tag='msubsup' if lo and hi else 'msub' if lo else 'msup'
    b=box(tag,b+lo+hi)
   body+=b
  return box('mrow',body)
def math(s,inline=False):
 t=Expr(s.strip());body=t.row();assert t.i==len(t.s),t.s
 body=body.replace('<mtext>','<mtext style="font-style:normal">')
 return '<math xmlns="http://www.w3.org/1998/Math/MathML" display="'+('inline' if inline else 'block')+'">'+body+'</math>'
# 行内量值与后接单位保持在同一行。单位仍使用正体，分式与上下标仍交给 MathML。
from 单位排版 import physical_unit
inline_item=re.compile(r'«([^»]+)»( '+physical_unit+r')?([，。；、！？：】）”》]*)')
def inline(s):
 def annotated(m):
  t=math(m[1],True)
  if m[2]:t='<span class="measureword mathunit">'+t+m[2]+'</span>'
  # MathML 在浏览器中是独立排版框，中文句号与逗号需要显式和前式连排。
  return '<span class="mathphrase">'+t+m[3]+'</span>' if m[3] else t
 return inline_item.sub(annotated,s)
def display(s):
 parts=s.split('||')
 return '<div class="display">'+''.join('<div class="expression">'+math(part)+'</div>' for part in parts)+'</div>'
def tab(s):
 caption,cols,*rows=s.split('|')
 def row(line,header=False):
  cells=line.split('~')
  assert len(cells)==len(cols.split('~')),s
  tag='th' if header else 'td'
  return '<tr>'+''.join(box(tag,inline(c)) for c in cells)+'</tr>'
 return '<div class="tableframe"><table><caption>'+inline(caption)+'</caption><thead>'+row(cols,True)+'</thead><tbody>'+''.join(row(l) for l in rows)+'</tbody></table></div>'
