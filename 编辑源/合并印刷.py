"""把同一次排版按页段导出的主教材组合起来，重建命名跳转和带位置的书签。"""
from pathlib import Path
import fitz,re,sys,os
def merge(parts,path):
 book=fitz.open()
 anchors={};annotations=[];toc=[];used=set()
 section=False;last=0
 for part in parts:
  src=fitz.open(part)
  offset=len(book)
  def check_fonts(doc,nums,label):
   errors=[(i+1,item[0],item[4]) for i in nums for item in doc[i].get_fonts() if not item[2]]
   assert not errors,(label,errors[:8])
  check_fonts(src,range(len(src)),'分册')
  book.insert_pdf(src,links=False,annots=False)
  check_fonts(book,range(offset,len(book)),'合并')
  for key,dst in src.resolve_names().items():
   assert key not in anchors and re.fullmatch(r'[\w.-]+',key),key
   p=dst['page']+offset; x,y=dst['to']
   anchors[key]='/%s [%d 0 R /XYZ %.5f %.5f 0]'%(key,book.page_xref(p),x,y)
  for p in src:
   origPage=offset+p.number
   number=p.get_text(clip=(0,797,595,842)).strip().split('·')[-1].strip()
   assert number==("" if origPage==0 else str(origPage+1)),(number,origPage+1,part)
   ann=[]
   for item in p.get_links():
    raw=src.xref_object(item['xref'])
    assert not re.search(r'\b\d+ \d+ R\b',raw),raw
    if item.get('nameddest'):used.add(item['nameddest'])
    idx=book.get_new_xref()
    book.update_object(idx,re.sub(r'/StructParent\s+\d+','',raw))
    ann.append(str(idx)+' 0 R')
   if ann:book.xref_set_key(book.page_xref(origPage),'Annots','['+' '.join(ann)+']')
   annotations.extend(ann)
  for oldlevel,t,n,loc in src.get_toc(False):
   if re.match('第[0-9]+章 ',t):section=True
   if t.startswith('附录 ·'):section=False
   if t=='传热学':level=1
   elif t.startswith('第 0 章　前置'):level=3
   elif section:
    if re.match('第[0-9]+章 ',t):level=2
    elif re.match(r'^\d+\.\d+\.\d+\s',t):level=4
    elif t=='本章脉络与模型选型卡' or re.match(r'^\d+\.\d+\s',t):level=3
    else:level=5
   elif offset==0:level=oldlevel
   else:level=2 if t.startswith('原书查题 ·') or t in ['附录 · 物性、符号与查表','原书附录对应表','原书扫描本的疑点与核查方法','物理常数与参考资料'] else 3
   assert level<=last+1,(level,last,t)
   last=level
   # 位于同页下半段的三级标题，跳到标题上方留出少量上下文。
   dest=fitz.Point(0,max(0,loc['to'].y-27))
   toc.append([level,t,n+offset,dict(kind=fitz.LINK_GOTO,to=dest,page=n+offset-1,zoom=0)])
  src.close()
 assert not used-set(anchors),used-set(anchors)
 i=book.get_new_xref();book.update_object(i,'<< '+' '.join(anchors.values())+' >>')
 book.xref_set_key(book.pdf_catalog(),'Dests',str(i)+' 0 R')
 book.set_toc(toc,collapse=2)
 book.set_metadata(dict(title='传热学 · 主教材',subject='传热学自学版',creator='AI for Education'))
 target=Path(path).with_suffix('.partial')
 # 字形字典不能与非字体流合并。仅回收未引用对象，保留 Chrome 字体资源。
 book.save(target,garbage=1,deflate=True);book.close()
 with fitz.open(target,filetype='pdf') as result:
  check_fonts(result,range(len(result)),'合并保存')
  assert len(result.resolve_names())==len(anchors)
  links=[l for p in result for l in p.get_links()]
  assert len(links)==len(annotations) and all(0<=l.get('page',0)<len(result) for l in links)
  assert len(result.get_toc())==len(toc)
  print('合并',len(parts),'段',len(result),'页',len(links),'链接',len(toc),'书签',len(anchors),'目的地')
 os.replace(target,path)
if __name__=='__main__':merge(sys.argv[2:],sys.argv[1])
