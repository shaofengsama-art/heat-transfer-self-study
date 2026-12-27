"""Blender 模拟装置。局部剖开、不按绝对尺寸比例。投影坐标用于测点标记。"""
import sys,json
from pathlib import Path
import math as m
import bpy
from mathutils import Vector
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base))
import apparatus as a
def frame(name,center,w,d,h,th,mat):
 x,y,z=center
 for s in [-1,1]:
  a.box(name+'上下边',(x,y,z+s*(h-th)/2),(w,d,th),mat,.012)
  a.box(name+'侧边',(x,y+s*(d-th)/2,z),(w,th,h-2*th),mat,.01)
def bolts(x,y,z):
 a.tube('定位螺钉',(x,y,z),(x,y,z+.029),.045,a.steel,.002,6)
def windplate():
 a.deck(-.25,0,7.82,2.67,-.06)
 a.camera((-.24,0,1.06),(3.8,-16.,5.10),8.74)
 # 出风整流段和端口，来流平行于上表面。
 z=1.15
 for x in (-3.76,-2.95):
  frame('整流段框架',(x,0,z),.105,2.05,1.91,.095,a.teal)
 for y in (-.984,.984):a.box('侧护板',(-3.36,y,z),(.79,.045,1.73),a.alu,.012)
 for h in (.22,2.08):a.box('顶底护板',(-3.36,0,h),(.77,1.9,.052),a.alu,.015)
 for y in range(-6,7):a.box('导风栅',(-3.27,y*.142,z),(.55,.008,1.675),a.ink,.001)
 for i in range(-5,6):a.box('整流孔',(-3.27,0,z+i*.143),(.55,1.858,.009),a.steel,.001)
 for x in (-3.67,-3.03):
  for y in (-.8,.8):a.box('风口支脚',(x,y,.075),(.17,.18,.3),a.plinth,.014)
 # 等温试件，台面下方为隔热背衬和加热片。
 L=5.25;front=-2.31;cx=front+L*.5;z=.655
 a.box('绝热背衬',(cx,0,z-.213),(L-0.14,1.76,.28),a.foam,.025)
 a.box('加热层',(cx,0,z-.071),(L-0.07,1.80,.047),a.red,.006)
 a.box('光滑等温铜表面',(cx,0,z-.025),(L,1.86,.05),a.copper,.007)
 for x in (-1.88,2.54):
  a.box('隔热支座',(x,0,.135),(.27,1.73,.33),a.plinth,.018)
  for y in (-1.02,1.02):bolts(x,y,-.022)
 a.box('长度标尺',(cx,-.91,.666),(L,.08,.018),a.cream,.003)
 for j in range(61):
  x=front+L*j/60;dep=.07 if j%10==0 else .048 if j%5==0 else .022
  a.box('标尺刻线',(x,-.946+dep/2,.677),(.009,dep,.005),a.ink,.001)
 # 细探针由后方支架支承，各架可沿法线调整。最后测点在末端内侧。
 for i,f in enumerate((.25,.50,1.)):
  x=front+f*L
  a.box('探针底座',(x,1.10,.084),(.30,.28,.20),a.teal,.022)
  a.tube('竖直导轨',(x,1.10,.15),(x,1.10,1.97),.029,a.steel)
  a.box('滑块',(x,1.1,1.749),(.158,.15,.19),a.ink,.018)
  a.tube('悬臂',(x,1.09,1.75),(x,-.038,1.75),.025,a.alu)
  a.tube('组合探针',(x,0,1.795),(x,0,z+.141),.014,a.dark)
  a.tube('手柄',(x,0,1.787),(x,0,1.469),.051,a.gold,.005)
  a.sph('温度速度测头',(x,0,z+.125),.034,a.red)
  a.point('p'+str(i),(x,0,z+.125));a.point('x'+str(i),(x,-.9,z))
  a.point('stem'+str(i),(x,0,1.75))
 a.point('origin',(front,-.9,z));a.point('surface',(cx-.8,-.5,z))
 a.point('mouth',(-2.94,-.85,z+.5))
def tubebank():
 # 以俯视图对准管轴。每列为垂直纸面的同一排。5 排，大宽度截取中部。
 rank={'inlinebank':0,'widebank':1,'tubebank':2}[key]
 d=.628;pitch=2*d;dx=[1.5,1.5,1.0][rank]*d
 a.deck(0,0,6.52,4.08,-.21)
 a.camera((0,0,.42),(0,-1.05,20.0),8.3)
 a.box('流道底面',(0,0,-.096),(6.31,3.79,.174),a.sky,.022)

 for j in range(5):
  x=(j-2)*dx
  centered=(j%2==1 and rank!=0)
  ys=[-pitch,0,pitch] if centered else [-.5*pitch,.5*pitch]
  for i,y in enumerate(ys):
   a.tube('竖直换热铜管',(x,y,.0),(x,y,.72),d/2,a.copper,.006)
   a.ring('铜管顶边',(x,y,.72),d/2-.017,.018,a.gold)
   a.tube('管内热流体',(x,y,.721),(x,y,.725),d/2-.038,a.warm,.001)
   a.ring('管板焊脚',(x,y,.01),d/2+.005,.008,a.alu)
   a.point('t'+str(j)+str(i),(x,y,.729))
 for j in [-1,1]:
  a.point('mouth'+str(j),(-2.82,j*.5*pitch,.725))
  a.point('cross'+str(j),(0,j*(pitch-d)/2,.725))
  a.point('row'+str(j),(-2*dx,j*(pitch-d)/2,.725))
  a.point('rdiam'+str(j),(2*dx+j*d/2,pitch*.5,.73))
  if rank!=0:
   v1=Vector((0,j*pitch/2,.726));v2=Vector((dx,0,.726));u=(v2-v1).normalized()
   a.point('diaga'+str(j),v1+u*d/2);a.point('diagb'+str(j),v2-u*d/2)
 a.point('entry',(-2*dx-d*.67,0,.72))
 a.point('exit',(2*dx+d*.72,0,.72))
def condense():
 a.deck(.21,0,6.35,2.58,-.255)
 a.camera((.04,0,1.439),(5.7,-15.8,4.9),8.643)
 # 竖直等温块、冷却水进回管。画出靠近读者的一条液膜剖线。
 wall=-.44;w=1.71;bottom=.703;H=2.56;top=bottom+H
 a.box('支架',(-1.377,0,1.458),(.365,w,3.33),a.teal,.06)
 a.box('冷却水套',(-.964,0,bottom+H/2),(.575,w,H),a.sky,.03)
 a.box('等温铜壁',(wall-.124,0,bottom+H/2),(.248,w,H),a.copper,.009)
 a.box('隔热垫脚',(-1.38,0,-.11),(.75,2.055,.246),a.plinth,.021)
 for z in (1.02,2.848):
  a.tube('冷却管',(-2.388,0,z),(-1.14,0,z),.121,a.steel,.01)
  for x in (-2.349,-1.766,-1.622):a.ring('接头',(x,0,z),.124,.028,a.ink,(1,0,0))
 # 自由面形状按 δ∼x^0.25 放大，液膜厚度和竖向用不同倍率。
 liquid=a.mat('液膜横切面','279FB8',.18,.12,.10,.84)
 verts=[];faces=[]
 n=120
 for i in range(n+1):
  frac=.00002+.99998*i/n
  t=wall+.386*frac**.25
  z=top-H*frac
  verts.extend([(wall,-w/2,z),(t,-w/2,z),(t,w/2,z),(wall,w/2,z)])
  if i:
   j=i*4-4
   for k in range(4):faces.append((j+k,j+4+k,j+4+(k+1)%4,j+(k+1)%4))
 faces.extend([(0,1,2,3),(4*n+3,4*n+2,4*n+1,4*n)])
 mesh=bpy.data.meshes.new('液膜形状');mesh.from_pydata(verts,[],faces);mesh.update()
 ob=bpy.data.objects.new('竖壁稳态凝结液膜',mesh);bpy.context.collection.objects.link(ob);ob.data.materials.append(liquid)
 for i,p in enumerate((.125,.5,1)):
  z=top-H*p;x=wall+.386*p**.25
  a.point('film'+str(i),(x,-w/2,z));a.point('cold'+str(i),(wall,-w/2,z))
 a.point('metal',(wall-.125,-w/2,1.864));a.point('inlet',(-2.13,0,1.02))
 a.point('upper',(wall,-w/2,top))
 a.box('接水槽',(-.168,0,.478),(.826,2.072,.105),a.alu,.013)
 a.box('槽中的凝液',(-.168,0,.547),(.764,1.942,.062),liquid,.008)
 for x in (-.555,.22):a.box('侧缘',(x,0,.53),(.057,2.06,.215),a.steel,.009)
 for y in (-.998,.998):a.box('端缘',(-.173,y,.562),(.783,.064,.223),a.steel,.01)
 for y in (-.735,.735):a.box('槽支脚',(-.203,y,.10),(.258,.184,.653),a.plinth,.012)
 a.tube('排液管',(.188,0,.475),(1.21,0,.354),.063,a.teal,.005)
 a.tube('排液管口',(1.20,0,.359),(1.20,0,.198),.064,a.teal,.005)
 a.tube('滴流',(1.2,0,.198),(1.20,0,-.011),.012,liquid,.001)
 a.tube('凝液收集皿',(1.20,0,-.159),(1.20,0,.113),.391,a.glass,.012)
 a.tube('已收集液体',(1.20,0,-.15),(1.20,0,-.006),.381,a.water,.012)
 a.ring('收集皿口',(1.2,0,.108),.389,.016,a.teal)
 a.point('pan',(1.20,0,.05))
def spectrometer():
 a.deck(0,0,6.82,2.338,-.055)
 a.camera((0,0,1.197),(5.63,-15.3,5.92),7.918)
 z=1.4
 for x in (-2.658,-1.045,1.442,2.731):
  a.box('光具座',(x,0,.131),(.277,1.33,.328),a.ink,.023)
  a.tube('光具座支杆',(x,0,.223),(x,0,.998),.074,a.steel)
 a.tube('等温腔外壳',(-2.96,0,z),(-.668,0,z),.881,a.plinth,.062)
 for x in (-2.784,-2.29,-1.796,-1.302,-.805):
  a.ring('分区控温带',(x,0,z),.875,.062,a.copper,(1,0,0))
 a.tube('恒温层',(-.695,0,z),(-.601,0,z),.787,a.alu,.008)
 a.tube('内衬',(-.629,0,z),(-.581,0,z),.639,a.cream,.006)
 a.ring('孔缘',(-.571,0,z),.131,.018,a.steel,(1,0,0))
 a.tube('黑体腔孔口',(-.582,0,z),(-.56,0,z),.12,a.dark,.002)
 for x in [1.41,1.803,2.004]:
  a.tube('镜筒',(x-.156,0,z),(x+.156,0,z),.356,a.ink,.013)
  a.ring('镜筒调节圈',(x-.115,0,z),.352,.027,a.steel,(1,0,0))
 a.tube('光学入口',(1.234,0,z),(1.288,0,z),.305,a.teal,.005)
 a.tube('准直镜组',(1.338,0,z),(2.103,0,z),.325,a.dark,.007)
 a.box('光谱仪主机',(2.581,0,z),(1.133,1.142,1.317),a.white,.095)
 a.box('光谱仪侧板',(2.719,-.575,z),(.535,.042,.387),a.teal,.014)
 for j in range(7):a.box('散热槽',(2.179,-.567,.86+.095*j),(.147,.031,.025),a.plinth,.004)
 a.point('target',(-.553,0,z));a.point('detector',(1.226,0,z))
 a.point('emitter',(-1.80,-.872,z+.145));a.point('device',(2.647,-.58,1.596))
if __name__=='__main__':
 for key in a.job.split(','):
  a.setup()
  if key in ('inlinebank','widebank','tubebank'):tubebank()
  else:globals()[key]()
  a.save(key)
