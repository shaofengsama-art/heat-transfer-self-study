"""只在排印时读取本机可嵌入 TrueType。预裁成导航所用字形，临时文件不随书分发。"""
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont
import tempfile,os,logging,fitz
home=tempfile.TemporaryDirectory(prefix='book-navigation-')
def prepare(key,default,name,chars):
 src=Path(os.environ.get(key,'/System/Library/Fonts/Supplemental/'+default+'.ttf'))
 assert src.is_file(),f'请用 {key} 指向允许嵌入及裁剪的本机 TrueType 文件'
 logging.getLogger('fontTools.subset').setLevel(logging.ERROR)
 font=TTFont(src,recalcTimestamp=False)
 assert 'glyf' in font and not (font['OS/2'].fsType & 0x302), (key,src)
 assert not set(map(ord,chars))-set(font.getBestCmap()),(key,chars)
 obj=subset.Subsetter();obj.populate(text=chars);obj.subset(font)
 out=Path(home.name)/(name+'.ttf')
 font.save(out);font.close()
 print('导航字体',src.name,name, out.stat().st_size,'字节')
 return dict(fontname=name,fontfile=str(out))
normal=prepare('BOOK_NAV_CJK','Arial Unicode','BookReaderNav','目录解题书练习册p. /0123456789')
strong=prepare('BOOK_NAV_BOLD','Arial Bold','BookPageNumber','0123456789')
width=fitz.Font(fontfile=strong['fontfile']).text_length
