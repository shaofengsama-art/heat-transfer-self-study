"""§9–12 教学模型。仅几何、材质、灯光和标注锚点，数值来自 equipmentLab.m。"""
from pathlib import Path
import sys,math as m,json
import bpy
from mathutils import Vector
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import apparatus as a

def shield():
 # 切开真空腔，只保留两端恒温板、屏及其绝热支承。板间距夸大，按大平面计算。
 a.deck(0,0,6.58,2.28,-.22)
 a.camera((0,0,1.128),(6.,-14,4.3),8.53)
 coating=a.mat('黑体工作面','252A32',.84);mirror=a.mat('示意反射面','D5DADD',.20,.85)
 for s in [-1,1]:
  x=2.27*s
  c=a.red if s<0 else a.cold
  a.box('低导热台脚',(x,0,.004),(.492,1.92,.418),a.cream,.036)
  a.box('恒温背板',(x,0,1.482),(.326,2.085,2.60),c,.048)
  a.box('均温铜板',(x-.187*s,0,1.482),(.068,2.064,2.57),a.copper,.012)
  a.box('面向空隙的黑体涂层',(x-.228*s,0,1.482),(.019,2.056,2.563),coating,.004)
  for z in [.448,2.502]:
   a.tube('恒温回路接头',(x+.112*s,0,z),(x+.692*s,0,z),.103,a.steel,.012)
   for k in [.202,.325,.652]:a.ring('密封圈',(x+k*s,0,z),.102,.021,a.ink,(1,0,0))
  for y in [-.925,.925]:
   for z in [.342,2.62]:a.tube('铜板螺栓',(x+.152*s,y,z),(x+.204*s,y,z),.064,a.steel,.008,6)
  a.tube('控温探头接口',(x,-1.017,1.469),(x,-1.144,1.469),.092,a.ink,.008)
  a.tube('温度传感器',(x,-1.142,1.469),(x,-1.185,1.469),.062,a.white,.008)
  a.point('temp'+str(s),(x,-1.183,1.469))
  a.point('surf'+str(s),(x-.238*s,-.812,2.367))
  a.point('gap'+str(s),(x-.254*s,-.70,1.473))
  a.point('head'+str(s),(x,-.85,2.772))
 a.box('遮热屏支承座',(0,0,-.086),(.408,2.04,.21),a.plinth,.031)
 for s in [-1,1]:a.box('隔热夹具',(.060*s,0,.115),(.066,1.91,.30),a.cream,.007)
 if key!='noscreen':
  a.box('不透明等温薄屏',(0,0,1.475),(.049,2.167,2.683),mirror,.007)
  a.box('薄屏端缘',(0,-1.081,1.475),(.051,.012,2.682),a.ink,.003)
  a.box('可拆卸夹持条',(0,0,2.859),(.143,2.178,.096),a.teal,.014)
  for y in [-.326,.326]:a.tube('夹把',(0,y,2.868),(0,y,3.089),.041,a.teal)
  a.tube('夹把',(0,-.36,3.085),(0,.36,3.085),.051,a.teal)
 a.point('screen',(0,-.883,2.71))
 a.point('mid',(0,-.7,1.473))
 a.point('rim',(0,-1.081,1.475))
def shell(name,lo,hi,ri,ro,mat,axis='X',center=(0,0,0),whole=False,angle=0.):
 # 真正的空心半管，沿镜头侧切去半周；每个流道单独构造。
 n=112 if whole else 64;verts=[];faces=[]
 for i in range(n+1):
  phi=angle+m.pi*(2 if whole else 1)*i/n
  for x,r in ((lo,ri),(lo,ro),(hi,ro),(hi,ri)):
   y=r*m.sin(phi);z=r*m.cos(phi)
   p=(x,y,z) if axis=='X' else (z,y,x)
   verts.append(tuple(Vector(p)+Vector(center)))
  if i:
   beg=(i-1)*4
   for j in range(4):
    k=(j+1)%4
    faces.append((beg+j,beg+k,beg+k+4,beg+j+4))
 if not whole:faces.extend([(0,3,2,1),(4*n,4*n+1,4*n+2,4*n+3)])
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
 obj=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(obj);me.materials.append(mat)
 for poly in me.polygons:poly.use_smooth=poly.index<4*n and poly.index%4 in (1,3)
 return obj
def cut(obj,origin,rad,ht):
 bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=rad,depth=ht,location=origin)
 cutter=bpy.context.object
 bpy.context.view_layer.objects.active=obj
 b=obj.modifiers.new('支管贯通','BOOLEAN');b.operation='DIFFERENCE';b.solver='EXACT';b.object=cutter
 bpy.ops.object.modifier_apply(modifier=b.name)
 bpy.data.objects.remove(cutter,do_unlink=True)
def exchanger():
 a.deck(0,0,6.53,1.683,-.20)
 a.camera((0,0,1.05),(3.65,-22.,4.32),8.25)
 z=.839;offset=(0,0,z)
 hot=a.mat('热流体示教着色','EF8966',.46);cold=a.mat('冷流体示教着色','69B9E0',.47)
 outer=shell('外套管剖开',-2.81,2.81,.694,.772,a.steel,center=offset)
 shell('环隙中的冷流体',-2.699,2.699,.324,.693,cold,center=offset)
 shell('换热内管铜壁',-3.645,3.645,.245,.323,a.copper,center=offset)
 shell('热流体剖面',-3.645,3.645,.0001,.244,hot,center=offset)
 for s in [-1,1]:
  x=2.322*s
  cut(outer,(x,0,z+.719),.221,.5)
  shell('环隙接管',.694,1.47,.221,.281,a.teal,'Z',(x,0,z))
  shell('支管内的冷流体',.69,1.465,.0001,.220,cold,'Z',(x,0,z))
  shell('支管法兰',1.343,1.439,.281,.362,a.alu,'Z',(x,0,z))
  lo,hi=sorted([2.702*s,2.812*s])
  shell('管端封板',lo,hi,.325,.698,a.ink,center=offset)
  for xx in [2.777,3.515]:
   lo,hi=sorted([(xx-.05)*s,(xx+.05)*s])
   shell('端面定位圈',lo,hi,.773 if xx<3 else .324,.830 if xx<3 else .401,a.teal if xx<3 else a.copper,center=offset)
  a.box('管路支座',(1.986*s,.025,-.057),(.387,1.407,.244),a.plinth,.038)
  a.box('支座压台',(1.986*s,.025,.047),(.387,.649,.14),a.ink,.023)
  for y in [-.57,.57]:
   a.tube('地脚螺栓',(1.986*s,y,.049),(1.986*s,y,.096),.065,a.steel,.005,6)
  # 保留两个短圆周端部，透视图可辨内外管和两种接管。
  for l,r,ri,ro,mat in [(2.625,2.814,.695,.772,a.steel),(2.814,3.253,.245,.323,a.copper),(3.107,3.235,.323,.411,a.alu)]:
   lo,hi=sorted([l*s,r*s])
   shell('保留外半圈',lo,hi,ri,ro,mat,center=offset,angle=m.pi)
  for r in [2.668,3.222]:a.ring('外周接头',(s*r,0,z),.772 if r<3 else .409,.019,a.ink,(1,0,0))
  shell('接管口圆缘',1.359,1.43,.221,.361,a.alu,'Z',(x,0,z),angle=m.pi)
  a.point('h'+str(s),(s*3.59,0,z));a.point('c'+str(s),(x,0,z+1.466))
  a.point('turn'+str(s),(x,0,z+.516));a.point('ann'+str(s),(2.544*s,0,z-.516))
  a.point('wall'+str(s),(1.37*s,0,z-.281))
 a.point('tube',(0,0,z));a.point('bottom',(0,0,z-.511))
 a.point('copper',(0,0,z+.286))
def diffusion():
 # 恒液位蒸发管。液体处有独立补液与热源；气膜顶端由载气扫过。显式分开气膜和流动通道。
 a.deck(0,0,5.632,2.035,-.218)
 a.camera((-.04,0,1.594),(1.48,-19.,4.66),8.648)
 x=-.983;y=0;r=.694
 lo=.979;hi=3.016
 fluid=a.mat('挥发性液体示意','4CA79F',.34,.05,.0,.97)
 vapor=a.mat('气膜截面','D2E6F2',.61,.01)
 a.tube('加热座',(x,0,-.19),(x,0,.147),.854,a.ink,.027)
 for z in [-.011,.127]:a.ring('供热标环',(x,0,z),.85,.031,a.copper)
 shell('蒸发管剖开',.147,hi,r,r+.058,a.glass,'Z',(x,0,0))
 shell('气相剖面',lo,hi,.0001,r-.006,vapor,'Z',(x,0,0))
 shell('液相剖面',.156,lo,.0001,r-.006,fluid,'Z',(x,0,0))
 a.tube('液面',(x,0,lo-.005),(x,0,lo+.006),r-.01,fluid,.001)
 for i in range(11):
  z=lo+(hi-lo)*i/10
  a.box('轴向分度',(x+r+.015,-.018,z),(.22 if i%5==0 else .084,.031,.017),a.ink,.002)
 for z in [.149,lo,hi]:a.ring('管口定位圈',(x,0,z),r+.031,.023,a.steel if z!=lo else a.teal)
 a.tube('液体补给',(-2.792,0,.491),(x-r,0,.491),.091,a.teal,.012)
 for xx in [-2.795,-2.168,-1.854]:a.ring('接头',(xx,0,.491),.106,.016,a.steel,(1,0,0))
 a.box('载气通道上壁',(x,0,hi+.544),(3.994,1.589,.065),a.steel,.025)
 a.box('载气背板',(x,.773,hi+.284),(3.994,.048,.524),a.sky,.014)
 for s in [-1,1]:a.box('载气通道底部开口',(x+s*1.36,0,hi),(1.27,1.57,.054),a.steel,.01)
 for i in range(3):
  v=(x,-.030,lo+(hi-lo)*.5*i)
  a.point('p'+str(i),v);a.point('rim'+str(i),(x+r,-.017,v[2]))
 a.point('supply',(-2.717,0,.491));a.point('base',(x,-.829,.005))
 a.point('in',(x-1.833,0,hi+.263));a.point('out',(x+1.815,0,hi+.263))
def layout():
 # 2×3 等厚板与恒温端。铜色、瓷色只标 λ=10 和 λ=1 的计算材料。
 a.deck(-.156,.0,5.975,3.483,-.163)
 a.camera((-.16,0,.198),(2.34,-10.,13.7),8.48)
 s=1.504;f=(1.0,1.0,0.,1.,1.,0.) if key=='layout' else (0.,1.,0.,1.,1.,1.)
 # 正方形块在平面内与厚度的比例为示意。冷热材料接触面不加裂缝。
 z=.72
 low=a.mat('低导热材料','EEF0DE',.4)
 high=a.mat('高导热材料','BD683B',.34,.26)
 a.box('绝热底层',(0,0,-.049),(3*s+.09,2*s+.09,.154),a.dark,.029)
 a.box('恒温冷端',(-1.5*s-.317,0,z/2),(.634,2*s+.084,z+.12),a.cold,.038)
 for y in (-1.3,1.3):a.tube('冷端固定钉',(-1.5*s-.343,y,z+.06),(-1.5*s-.343,y,z+.11),.085,a.steel,.002,6)
 a.point('sink',(-1.5*s-.317,0,z+.064))
 for i,v in enumerate(f):
  x=(i%3-1)*s;y=(.5-i//3)*s
  a.box('设计块'+str(i+1)+('高导热' if v else '低导热'),(x,y,z/2),(s,s,z),high if v else low,.017)
  a.point('c'+str(i),(x,y,z+.01))
 for k in (-1,1):a.box('隔热边沿',(0,k*(s+.036),z/2),(3*s,.062,z+.024),a.ink,.009)
 a.box('绝热端面',(1.5*s+.036,0,z/2),(.069,2*s,z+.023),a.ink,.009)
 for j in range(3):
  for i in range(4):a.point('edge'+str(j)+str(i),((i-1.5)*s,(1-j)*s,z+.01))
if __name__=='__main__':
 for key in a.job.split(','):
  a.setup()
  if key=='noscreen':shield()
  elif key=='layoutb':layout()
  else:globals()[key]()
  if a.draft:a.IMAGES=Path('/tmp/heatlocal')
  a.save(key)
