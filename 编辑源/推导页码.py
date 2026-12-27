import re,fitz
def insert_related(d):
 from 导航字 import normal
 n=0
 for page in d:
  for link in page.get_links():
   name=link.get('nameddest','')
   if not re.fullmatch(r'(?:from-)?x\d+\.\d+-\d+',name):continue
   box=link['from'];num=link['page']+1
   assert box.width>=40 and box.height<31,(page.number+1,name,box)
   x=box.x1-39;y=(box.y1+box.y0)/2+4.0
   label='p. '+str(num)
   assert not page.get_text('text',clip=fitz.Rect(x-1,box.y0,x+33,box.y1)).strip(),(page.number,name,'没有页码空间')
   page.insert_text((x,y),label,**normal,fontsize=12.25,color=(.08,.35,.34))
   n+=1
 assert n==sum(bool(re.fullmatch(r'(?:from-)?x\d+\.\d+-\d+',name)) for name in d.resolve_names()),n
 return n


if __name__=='__main__':
 # 按实际 PDF 页识别与正文入口同页的推导，下一次组版改为原位接排。
 import json,sys
 with fitz.open(sys.argv[1]) as book:
  k=book.resolve_names()
  print(json.dumps({s:v['page']+1 for s,v in k.items() if re.fullmatch(r'x\d+\.\d+-\d+',s) and k['from-'+s]['page']==v['page']}))
