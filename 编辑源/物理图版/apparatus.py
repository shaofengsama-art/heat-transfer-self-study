"""Run Blender 5.3 headlessly. Original geometry, no external assets.
blender -b --factory-startup --python-exit-code 1 -P apparatus.py -- wall final
"""
from pathlib import Path
import math as m, json, sys, os, random
import bpy
from mathutils import Vector, Euler
from bpy_extras.object_utils import world_to_camera_view
HOME=Path(__file__).resolve().parent
MODELS=HOME/'模型';IMAGES=HOME/'渲染';DAT=HOME/'工况'
for path in (MODELS,IMAGES,DAT):path.mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:]
job=args[0];draft=len(args)<2 or args[1]=='draft'
def lin(a):return a/12.92 if a<.04045 else ((a+.055)/1.055)**2.4
def rgba(t,alpha=1.):
 if isinstance(t,tuple):return t
 t=t.lstrip('#')
 return tuple(lin(int(t[i:i+2],16)/255) for i in (0,2,4))+(alpha,)
def mat(name,code,rough=.4,metal=0.,trans=0.,alpha=1.,bump=0.):
 a=bpy.data.materials.new(name)
 a.use_nodes=True
 tree=a.node_tree;n=tree.nodes.get('Principled BSDF')
 n.inputs['Base Color'].default_value=rgba(code)
 n.inputs['Roughness'].default_value=rough
 n.inputs['Metallic'].default_value=metal
 n.inputs['IOR'].default_value=1.40
 n.inputs['Transmission Weight'].default_value=trans
 n.inputs['Alpha'].default_value=alpha
 if bump:
  tx=tree.nodes.new('ShaderNodeTexNoise');tx.inputs['Scale'].default_value=54;tx.inputs['Detail'].default_value=2.
  b=tree.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=bump;b.inputs['Distance'].default_value=.01
  tree.links.new(tx.outputs['Fac'],b.inputs['Height']);tree.links.new(b.outputs['Normal'],n.inputs['Normal'])
 a.diffuse_color=rgba(code,alpha)
 return a
def arrange(name,material,bevel=0.,smooth=False):
 o=bpy.context.object;o.name=name
 if material:o.data.materials.append(material)
 if bevel>0:
  b=o.modifiers.new('圆角','BEVEL');b.width=bevel;b.segments=3;b.harden_normals=True
  n=o.modifiers.new('加权法线','WEIGHTED_NORMAL');n.keep_sharp=True
 if smooth:
  for p in o.data.polygons:p.use_smooth=True
 return o
def box(name,p,d,a,b=.01,rot=None):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p)
 o=bpy.context.object;o.dimensions=Vector(d);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if rot:o.rotation_euler=rot
 return arrange(name,a,b)
def sph(name,p,r,a,scale=None):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=20,radius=r,location=p)
 o=arrange(name,a,0,True)
 if scale:o.scale=scale
 return o
def tube(name,u,v,r,a,b=.002,N=48):
 p,q=Vector(u),Vector(v)
 bpy.ops.mesh.primitive_cylinder_add(vertices=N,radius=r,depth=(q-p).length,location=(p+q)/2)
 o=arrange(name,a,b);o.rotation_mode='QUATERNION';o.rotation_quaternion=(q-p).to_track_quat('Z','Y')
 for poly in o.data.polygons:poly.use_smooth=len(poly.vertices)==4
 return o
def ring(name,p,r,rim,a,axis=(0,0,1),N=72):
 bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=rim,major_segments=N,minor_segments=12,location=p)
 o=arrange(name,a,0,True);o.rotation_mode='QUATERNION';o.rotation_quaternion=Vector(axis).to_track_quat('Z','Y');return o
def cable(name,coords,r,a):
 cv=bpy.data.curves.new(name,'CURVE');cv.dimensions='3D';cv.resolution_u=18;cv.bevel_depth=r;cv.bevel_resolution=4;cv.use_fill_caps=True
 sp=cv.splines.new('BEZIER');sp.bezier_points.add(len(coords)-1)
 for k,p in enumerate(coords):
  pt=sp.bezier_points[k];pt.co=p;pt.handle_left_type='AUTO';pt.handle_right_type='AUTO'
 o=bpy.data.objects.new(name,cv);bpy.context.collection.objects.link(o);cv.materials.append(a);return o
def taper(name,p,q,r1,r2,a):
 x,y=Vector(p),Vector(q)
 bpy.ops.mesh.primitive_cone_add(vertices=40,radius1=r1,radius2=r2,depth=(y-x).length,location=(x+y)/2)
 o=arrange(name,a,.002);o.rotation_mode='QUATERNION';o.rotation_quaternion=(y-x).to_track_quat('Z','Y');return o
def light(name,pos,aim,energy,size,col=(1.,1.,1.)):
 d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.shape='DISK';d.size=size;d.color=col
 o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(aim)-Vector(pos)).to_track_quat('-Z','Y').to_euler();return o
def setup():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 global scene,anchors,materials,steel,alu,dark,ink,cream,warm,red,teal,cold,gold,clear,water,white,glass,plinth,foam,copper,sky
 anchors={};scene=bpy.context.scene;scene.render.engine='CYCLES'
 scene.cycles.samples=6 if draft else 32;scene.cycles.max_bounces=8;scene.cycles.transparent_max_bounces=12
 scene.cycles.use_denoising=True;scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.03
 scene.render.film_transparent=True;scene.render.resolution_x=1120 if draft else 2048;scene.render.resolution_y=630 if draft else 1152;scene.render.resolution_percentage=100
 scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
 scene.world=bpy.data.worlds.new('柔光室');scene.world.use_nodes=True
 bg=scene.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.87,.92,1.,1.);bg.inputs[1].default_value=.63
 scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
 steel=mat('不锈钢','AAB8C3',.23,.77);alu=mat('铝材','C0C9D0',.24,.69)
 ink=mat('深墨蓝','183B49',.33,.25);dark=mat('黑色橡胶','202D38',.6)
 cream=mat('浅色陶瓷','FAF0D7');white=mat('白色涂层','F5F7F3',.3,.12)
 warm=mat('暖侧面板','E7A36D',.5);red=mat('暖端探头','EC5529',.28,.12);gold=mat('端子黄','F6B531',.32,.33)
 teal=mat('设备蓝绿','167477',.34,.22);cold=mat('冷端探头','1374BB',.26,.12);sky=mat('冷侧浅蓝','ABCCDE',.4)
 glass=mat('亚克力边缘','9DD4E0',.12,.08,.10,.63);clear=mat('透明观察板','BEDFEB',.15,.03,.02,.055)
 water=mat('水体示意','278ECE',.2,.03,.02,.088);plinth=mat('底架青灰','516674',.36,.52)
 foam=mat('隔热层','DECAA3',.72,bump=.18);copper=mat('铜材','BD6435',.27,.5)
def camera(target,off,width,materials_lights=True):
 d=bpy.data.cameras.new('正交教学相机');d.type='ORTHO';d.ortho_scale=width
 c=bpy.data.objects.new('正交教学相机',d);bpy.context.collection.objects.link(c);c.location=Vector(target)+Vector(off)
 c.rotation_euler=(-Vector(off)).to_track_quat('-Z','Y').to_euler();scene.camera=c
 if materials_lights:
  light('主柔光',(-3.5,-4.5,7.4),target,560,5,(1.,.935,.86))
  light('轮廓光',(3.6,2.8,5.4),target,420,4,(.8,.9,1.))
  light('补光',(1,-5,3),target,145,4)
 bpy.context.view_layer.update()
def point(name,v):anchors[name]=tuple(v)
def deck(x,y,w,d,z,shell= None):
 box('圆角实验台',(x,y,z-.109),(w,d,.218),shell or plinth,.065)
 box('台面',(x,y,z+.008),(w-.035,d-.035,.055),white,.02)
 for k in [-1,1]:
  for j in [-1,1]:tube('减振脚',(x+k*(w/2-.32),y+j*(d/2-.27),z-.31),(x+k*(w/2-.32),y+j*(d/2-.27),z-.20),.099,dark,.008)
def plaque(p,d,body,bg):
 x,y,z=p;w,h=d
 box('计算仪外壳',p,(w,.21,h),body,.028)
 box('面框',(x,y-.112,z),(w*.86,.025,h*.77),dark,.013)
 box('液晶面',(x,y-.13,z),(w*.77,.02,h*.59),bg,.009)
def probe(x,y,h,col):
 tube('探头配重底座',(x,y,.012),(x,y,.108),.155,ink,.013)
 tube('支杆',(x,y,.10),(x,y,h-.18),.023,steel)
 tube('传感器柄',(x,y,h-.22),(x,y,h-.04),.052,dark,.007)
 tube('探头标环',(x,y,h-.15),(x,y,h-.09),.054,col,.008)
 sph('空气测温点',(x,y,h),.081,col)
def wall():
 length=2.52;height=2.25;thick=.22
 oak=[mat('室内橡木地面'+str(j),s,.48,bump=.03) for j,s in enumerate(['D8AE78','C99760','DCB486','D39F68','CD995D'])]
 cement=mat('室外石材','B2C3CC',.78,bump=.18)
 cut=mat('均质墙体剖口','C8844D',.75,bump=.17)
 paint=mat('外立面','E9ECE9',.75,bump=.07)
 box('室内与室外的底面',(0,0,-.095),(6.35,length,.19),plinth,.055)
 for i in range(14):
  box('室内木地板',(-3.02+i*.215,0,.0125),(.211,length-.01,.04),oak[(3*i)%5],.004)
 for i in range(4):
  for j in range(3):box('室外地面',(.49+i*.75,(j-1)*.833,.012),(.742,.826,.04),cement,.005)
 box('室内暖色背景',(-1.63,1.18,.96),(3.03,.135,1.92),cream,.018)
 box('踢脚线',(-1.63,1.10,.118),(3.02,.06,.17),white,.01)
 # 教学截段。纵向外表面不添加额外热阻层。
 box('主体墙',(0,0,height/2),(thick,length,height),paint,.007)
 box('暖侧涂层',(-thick/2-.004,0,height/2),(.009,length,height),cream,.002)
 box('切面',(0,-length/2-.004,height/2),(thick,.008,height),cut,.001)
 box('墙顶切面',(0,0,height+.003),(thick,length,.008),cut,.001)
 for x in [-2.8,-1.73]:
  box('散热器墙托',(x,.96,.64),(.085,.32,.77),steel,.01)
  tube('进出水管',(x,.830,.0),(x,.830,.3),.034,steel)
 for h in [.31,.94]:tube('集水管',(-2.996,.81,h),(-1.52,.81,h),.082,white)
 for i in range(11):box('散热器片',(-2.9+.128*i,.81,.63),(.098,.27,.83),white,.041)
 tube('恒温阀',(-1.56,.81,.94),(-1.33,.81,.94),.066,steel)
 tube('温控旋钮',(-1.40,.81,.94),(-1.22,.81,.94),.09,cream)
 tube('旋钮标志',(-1.25,.81,.94),(-1.21,.81,.94),.091,red)
 box('室内画框',(-2.3,1.095,1.47),(.86,.065,.56),oak[1],.01)
 box('装饰画',(-2.3,1.053,1.47),(.765,.02,.46),white,.003)
 tube('日光图案',(-2.33,1.036,1.48),(-2.33,1.015,1.48),.14,warm,.001)
 # 庭院内的风速仪
 x,y=2.40,.62
 tube('风速仪基座',(x,y,.022),(x,y,.123),.275,plinth,.017)
 tube('气象杆',(x,y,.10),(x,y,1.28),.048,steel,.01)
 tube('风速仪头',(x,y,1.23),(x,y,1.49),.093,ink)
 for j in range(3):
  a=2*m.pi*j/3-.08;dx,dy=m.cos(a),m.sin(a);q=Vector((x+.38*dx,y+.38*dy,1.4));v=Vector((-dy,dx,0))
  tube('风杯连杆',(x,y,1.4),q,.022,steel);sph('风杯',q,.105,sky);tube('杯口',q+v*.029,q+v*.07,.11,plinth)
 for sign,col in [(-1,red),(1,cold)]:
  # 传感球相对真实探头放大，壁面测点以接触面为准。
  x=sign*1.92;probe(x,-.86,1.10,col)
  point('air'+str(sign),(x,-.86,1.10))
  x=sign*(thick/2+.02);y=-1.065
  box('壁温薄片传感器',(x,y,1.1),(.042,.22,.18),ink,.012)
  sph('壁面测点',(sign*(thick/2+.047),y-.05,1.1),.067,col)
  cable('壁温引线接入同侧测杆底座',[(x,y,1.05),(sign*.155,y,.42),(sign*.197,y,.16),(sign*.27,y,.079),(sign*.44,y-.015,.056),(sign*1.12,y+.06,.055),(sign*1.79,-.86,.066)],.011,dark)
  tube('底座线缆端口',(sign*1.73,-.86,.067),(sign*1.82,-.86,.067),.025,ink)
  point('wall'+str(sign),(sign*(thick/2+.047),y-.05,1.1))
 point('thickness',(0,-1.269,.24))
 point('radiator',(-2.3,.73,.67));point('wind',(2.40,.63,1.43))
 light('暖侧天光',(-2.7,-1.9,3),(-1.7,.3,1.2),95,2.4,(1.,.70,.44))
 light('冷侧天光',(2.8,-.6,3),(1.68,.3,1.2),100,2.5,(.64,.82,1.))
 camera((0,0,1.00),(2.0,-13,4.8),7.23)
def save(job):
 bpy.context.view_layer.update()
 locs={}
 for k,v in anchors.items():
  u=world_to_camera_view(scene,scene.camera,Vector(v))
  locs[k]=[round(u.x*800,3),round((1.-u.y)*450,3)]
 print('PROJECTED',job,locs)
 stem=job+('_draft' if draft else '')
 (IMAGES/(stem+'.json')).write_text(json.dumps(locs,ensure_ascii=False,indent=1))
 scene.render.filepath=str(IMAGES/(stem+'.png'))
 if not draft:
  bpy.context.preferences.filepaths.save_version=0
  scene.render.filepath='//../另存渲染/'+job+'.png'
  bpy.ops.wm.save_as_mainfile(filepath=str(MODELS/(job+'.blend')),compress=True,relative_remap=False)
  scene.render.filepath=str(IMAGES/(stem+'.png'))
 bpy.ops.render.render(write_still=True)
def bath(lift=0):
 # 水槽、透明观察窗、吊具以及两面散热的试件。色调表示部件身份。
 deck(0,0,5.52,2.80,0)
 surf=mat('水面反光','3DADD4',.18,.08,.02,.19,bump=.14)
 blue=mat('背部水色','4CACC6',.29,.2,.04,.64)
 frost=mat('水面波纹','EFFBF9',.26,.1,0,.73)
 hot=mat('板的上下换热面','E78337',.32,.12)
 cut=mat('板芯剖切色','DB582E',.52,.024,.0,1.,.12)
 left,right=-2.48,2.48
 h=1.93;w=1.64
 box('蓝色槽底',(0,0,.079),(4.99,2.42,.094),teal,.035)
 box('水体背面',(0,1.162,.12+w/2-.06),(4.90,.02,w-.12),blue,.002)
 box('恒温水浴',(0,0,.12+(w-.12)/2),(4.885,2.297,w-.12),water,.018)
 box('水面',(0,0,w),(4.895,2.30,.02),surf,.008)
 for i in [-1,1]:
  box('槽侧壁',(2.47*i,0,h/2+.035),(.06,2.40,h-.04),glass,.016)
  box('宽面观察窗',(0,1.182*i,h/2+.05),(4.90,.052,h-.07),clear,.01)
  box('玻璃槽口',(0,1.182*i,h),(4.975,.071,.05),glass,.011)
  box('水位线',(0,1.163*i,w),(4.912,.018,.016),blue,.006)
  box('侧壁亮边',(2.47*i,0,h),(.072,2.4,.05),glass,.011)
  for j in [-1,1]:box('透明竖棱',(i*2.47,j*1.167,h/2+.044),(.061,.068,h-.053),glass,.013)
 # 恒温水的两个循环接口
 for sign in [-1,1]:
  x=2.17*sign
  tube('循环水管',(x,1.043,.29),(x,1.043,1.89),.063,steel)
  tube('循环接口',(x,1.05,1.77),(x,1.05,1.84),.093,teal,.007)
  for z in [.43,1.25]:
   tube('喷口',(x,1.04,z),(x,.74,z),.07,teal)
   tube('喷口内缘',(x,.74,z),(x,.732,z),.053,ink,0)
  for j in range(3):
   ring('水面波纹',(x*.954,.65,w+.01),.124+j*.11,.008,frost)
 for x,y,r in [(-1.41,-.87,.082),(-.91,-.4,.13),(1.72,-.71,.12),(.94,-.28,.06)]:
  for j in range(2):ring('水面波纹',(x,y,w+.014),r+j*.061,.006,frost)
 # 两根吊杆共用提梁，给短边夹具施力，细边热损失在热模型中忽略
 z=.868+lift
 box('均匀热板',(0,-.088,z),(3.51,1.52,.44),hot,.033)
 box('板厚方向的正剖面',(0,-.855,z),(3.444,.015,.414),cut,.006)
 for side in [-1,1]:
  x=1.80*side
  box('侧缘耐温夹块',(x,-.088,z),(.128,1.53,.473),cream,.024)
  tube('支承吊杆',(x,-.05,z+.22),(x,-.05,2.52+lift),.035,steel)
  tube('固定铆头',(x,-.05,z+.23),(x,-.05,z+.33),.071,ink,.006)
  tube('承吊螺母',(x,-.05,2.415+lift),(x,-.05,2.59+lift),.066,ink,.006)
  for y in [-.76,.55]:box('边缘卡带',(x-.015*side,y,z),(.26,.11,.48),plinth,.013)
 box('提梁',(0,-.05,2.502+lift),(3.78,.15,.106),alu,.024)
 tube('提升吊环轴',(0,-.05,2.52+lift),(0,-.05,2.64+lift),.066,ink)
 ring('提升吊环',(0,-.05,2.72+lift),.12,.035,ink,(0,1,0))
 tube('上方吊索',(0,-.05,2.829+lift),(0,-.05,6+lift),.022,plinth)
 # 两支热电偶以放大的圆形端面区分埋入位置和上表面
 tube('中心测温引线孔',(-.71,-.839,z),(-.71,-.91,z),.087,ink)
 tube('内埋探头',(-.71,-.909,z),(-.71,-.936,z),.058,gold)
 cable('板芯探头引线',[(-.70,-.926,z),(-1.13,-.942,z-.067),(-1.455,-.917,z+.02),(-1.542,-.925,z+.223),(-1.582,-.731,z+.344),(-1.736,-.103,z+.62),(-1.739,-.05,2.39+lift),(-1.718,-.05,2.508+lift)],.013,ink)
 tube('表面薄片传感器',(.715,-.62,z+.22),(.715,-.62,z+.256),.102,ink)
 sph('表面传感点',(.715,-.62,z+.262),.068,white,(1.,1.,.50))
 cable('表面探头引线',[(.726,-.62,z+.243),(1.267,-.567,z+.247),(1.599,-.46,z+.30),(1.73,-.093,z+.50),(1.743,-.065,2.45+lift),(1.671,-.05,2.504+lift)],.013,ink)
 point('center',(-.71,-.936,z));point('surface',(.715,-.62,z+.252));point('top',(0,-.555,z+.22));point('bottom',(0,-.841,z-.22))
 point('water',(2.05,-.6,1.46));point('sample',(.392,-.856,z));point('grip',(-1.817,-.68,z))
 point('line',(-1.985,-1.17,w));point('lower',(1.86,-.80,z-.22))
 light('槽底透光',(0,1.9,2.39),(0,0,.37),100,3,(.49,.84,1))
 camera((0,0,1.273),(-2.5,-13,3.91),7.46)


def fincase(n=10):
 # 尺寸同比放大 28 倍。与课文相同的 200 mm×50 mm 基板及 2×50×50 mm 直肋。
 W,D=5.60,1.40;z=.092
 deck(0,0,6.36,2.108,-.278)
 box('恒温铜板',(0,0,-.178),(5.70,1.56,.182),copper,.04)
 box('恒温板隔热衬',(0,0,-.25),(5.92,1.738,.059),ink,.023)
 box('基板',(0,0,0),(W,D,.184),alu,.021)
 box('恒温带',(0,-.787,-.158),(5.53,.019,.056),red,.006)
 for x in (-2.85,2.85):
  tube('恒温管接口',(x,-.46,-.17),(x*1.06,-.46,-.17),.065,steel,.007)
  tube('黄铜接头',(x*1.03,-.46,-.17),(x*1.067,-.46,-.17),.079,gold,.005,6)
 for j in range(n):
  x=(j-(n-1)/2)*W/n
  obj=box('铝直肋 %02d'%(j+1),(x,0,z+.7),(.056,D,1.40),alu,.006)
  if n==1 or j==n-1:
   box('研究对象示踪边（非涂层）',(x,-D*.5-.001,z+.7),(.058,.004,1.40),teal,.0008)
   box('示踪端（端部绝热假设）',(x,0,z+1.401),(.058,D,.003),teal,.001)
   point('root',(x,-.704,z));point('tip',(x,-.704,z+1.40));point('area',(x+.029,-.032,z+.884))
   point('width',(x,.70,z+1.4));point('edge',(x,0,z+1.4))
  point('fin'+str(j+1),(x,-D/2,z+1.40))
 point('base',(-1.98,-.787,-.158));point('bare',(-1.674,-.437,z))
 point('baseLeft',(-2.80,-.7,z));point('baseRight',(2.80,-.7,z))
 point('air',(-1.87,-.399,1.988))
 light('侧面反光',(-4.1,-1.15,3.6),(0.,-.62,.718),276,3,(.82,.93,1))
 camera((0,0,.57),(5.8,-13.0,5.85),7.44)
def fin():fincase(10)
def bare():fincase(0)
def onefin():fincase(1)
def five():fincase(5)
def rod():
 # 左、右恒温热库夹持试件，剖开一部分隔热壳，看见棒心的五个测温截面。
 deck(0,0,6.58,2.57,0)
 hot=mat('高温恒温块','D86B42',.37,.38)
 coldend=mat('低温恒温块','327CB7',.37,.33)
 body=mat('电阻试件','CCA16C',.36,.39)
 z=.98
 for k,side in [(-1,hot),(1,coldend)]:
  x=2.53*k
  box('恒温槽底脚',(x,0,.172),(.92,1.76,.27),ink,.037)
  box('恒温块',(x,0,.94),(1.015,1.66,1.39),side,.061)
  box('恒温块盖板',(x,0,1.668),(1.019,1.66,.082),alu,.028)
  for y in [-.51,.51]:
   for dx in [-.342,.342]:
    tube('盖板螺栓',(x+dx,y,1.702),(x+dx,y,1.756),.062,steel,.008,6)
  for y in [-.46,.46]:
   tube('循环接头',(x,y,1.70),(x,y,1.829),.17,ink,.022)
   tube('循环管',(x,y,1.76),(x,y,1.879),.114,steel,.011)
  cable('回流管',[(x,-.46,1.879),(x,-.421,2.057),(x,0,2.16),(x,.421,2.057),(x,.46,1.879)],.072,steel)
  for dx in [-.33,.33]:
   for h in [.404,1.45]:tube('压板螺栓',(x+dx,-.826,h),(x+dx,-.884,h),.057,steel,.006,6)
  tube('夹持端面',(2.032*k,0,z),(1.986*k,0,z),.42,side)
  point('end'+str(k),(x,-.846,.872))
 tube('侧向绝热试件',(-2.01,0,z),(2.01,0,z),.336,body,.009)
 for j in range(5):
  x=(j-2)*.98
  ring('测量截面',(x,0,z),.338,.019,ink,(1,0,0))
  tube('测温孔',(x,-.30,z+.108),(x,-.392,z+.108),.064,ink)
  sph('测温点',(x,-.393,z+.108),.052,white)
  point('node'+str(j),(x,-.393,z+.108))
 for j in [-1,1]:
  box('绝热底座支撑',(j*1.41,0,.289),(.229,.717,.502),teal,.024)
  tube('保温垫',(j*1.41-.08,0,.447),(j*1.41+.08,0,.447),.198,foam)
 for k in range(14):
  a=.66+k*(m.pi*1.32/15)
  box('背侧隔热套剖开示意',(0,.407*m.sin(a),z+.407*m.cos(a)),(3.94,.122,.146),foam,.004,(-a,0,0))
 point('shell',(.56,.326,z+.361));point('sample',(-.52,-.311,z+.134))
 point('power',(0,-.32,z-.118))
 camera((0,0,.956),(0.,-13.,4.675),7.479)


def wire():
 shell=mat('浅色绝热材料','F1D392',.57,bump=.105)
 sheath=mat('浅灰保护外缘','60889D',.35,.24)
 core=mat('铜芯截面','EA8C42',.31,.38)
 # 三路独立恒温试件，半径同比，轴向截短。外侧浅色细边只作识别。
 for j,(x,r) in enumerate([(-2,.112),(0,.224),(2,.672)]):
  y1,y2=-1.63,1.67; z=.935
  if j:
   tube('绝缘套层',(x,y1+.451,z),(x,y2,z),r,shell,.008)
   tube('剖口边线',(x,y1+.451,z),(x,y1+.49,z),r+.002,sheath,.004)
   tube('剖口面',(x,y1+.44,z),(x,y1+.455,z),r-.009,shell,.002)
  tube('恒温芯线',(x,y1,z),(x,y2+.211,z),.112,copper,.008)
  tube('芯线截面',(x,y1-.018,z),(x,y1+.006,z),.109,core,.003)
  for k in [-1,1]:
   y=k*.815
   box('截面试件支座',(x,y,.15),(1.18,.435,.146),plinth,.027)
   box('绝热架空座',(x,y,(z-r+.206)*.5),(.197,.272,z-r-.180),teal,.013)
  point('core'+str(j),(x,y1-.012,z));point('top'+str(j),(x,.34,z+r))
  point('shell'+str(j),(x+r*.73,y1+.455,z+r*.61))
  point('mark'+str(j),(x,.72,z+r+.14))
 camera((0,0,.80),(3.8,-12.8,8.391),7.18)


def knobs(x,y,z,r=.16,c=None):
 tube('旋钮座',(x,y+.025,z),(x,y-.05,z),r,steel,.008)
 tube('旋钮',(x,y-.04,z),(x,y-.144,z),.85*r,c or ink,.01)
 box('指示线',(x,y-.149,z+.42*r),(.019,.011,.65*r),white,.002,(0,-.2,0))
def cup():
 # 带透明观察壁的量热杯，发热元件与两根导线形成供电回路。
 deck(0,0,6.15,2.68,0)
 x=-1.31
 vial=mat('透明杯体','B6D6E7',.22,.0,.04,.076)
 liquid=mat('水色','279CD7',.27,.06,.11,.206)
 fill=mat('水面','70C8E0',.18,.03,.04,.33)
 tube('托座',(x,0,.031),(x,0,.24),1.117,ink,.062)
 tube('杯底',(x,0,.216),(x,0,.313),1.009,glass,.031)
 tube('透明杯',(x,0,.265),(x,0,2.214),1.006,vial,.026)
 ring('杯口',(x,0,2.222),.994,.041,glass)
 tube('示意水体',(x,0,.293),(x,0,1.754),.953,liquid,.025)
 tube('恒水位',(x,0,1.746),(x,0,1.77),.948,fill,.009)
 ring('弯月面',(x,0,1.764),.948,.016,sky)
 # 双端套管式加热器，自后侧引入后沿水平蛇形弯折
 coil=mat('加热器护套','B95029',.31,.52)
 cable('电热管',[(x+.2,.39,2.20),(x+.2,.39,.646),(x+.13,.34,.533),(x-.56,.32,.533),(x-.615,.024,.533),(x+.55,-.02,.533),(x+.509,-.373,.533),(x-.491,-.347,.533),(x-.511,-.576,.533),(x+.387,-.56,.533),(x+.545,-.36,.704),(x+.55,-.285,2.22)],.056,coil)
 box('绝缘支架',(x+.367,.06,2.203),(.714,1.261,.113),cream,.023)
 for j,(u,v,c) in enumerate([(.20,.39,red),(.55,-.285,ink)]):
  tube('绝缘馈入',(x+u,v,2.13),(x+u,v,2.34),.102,c,.009)
  tube('接线端子',(x+u,v,2.309),(x+u,v,2.409),.061,gold)
 for j in range(7):
  a=.14 if j%2 else .24
  box('液面刻线',(x-.45,-.90,.59+.189*j),(a,.012,.021),white,.004,(0,0,-.48))
 # 测温杆
 tube('温度计',(x-.41,.22,.72),(x-.41,.22,2.61),.038,steel)
 tube('探头柄',(x-.41,.22,2.171),(x-.41,.22,2.727),.086,teal,.008)
 sph('温度敏感端',(x-.41,.22,.724),.064,teal)
 # 电源
 box('电源箱',(1.62,0,.678),(2.038,1.73,1.261),white,.092)
 box('前面板',(1.62,-.88,.684),(1.909,.06,1.141),plinth,.047)
 for k in range(5):box('散热开口',(2.644,.35-.178*k,.74),(.008,.062,.622),ink,.003)
 plaque((1.62,-.912,.96),(1.515,.451),ink,sky)
 knobs(2.17,-.94,.394,.176)
 for j,(u,v,c) in enumerate([(.20,.39,red),(.55,-.285,ink)]):
  a=1.017+j*.47
  tube('输出插孔',(a,-.891,.406),(a,-1.025,.406),.123,c,.013)
  tube('接头',(a,-1.024,.406),(a,-1.108,.406),.063,dark)
  cable('电源线',[(x+u,v,2.39),(x+u,v,2.587),(-.43+j*.35,v,2.755-j*.155),(.24+j*.30,v-.28,2.496-j*.13),(.319+j*.111,-.829,1.701),(.488+j*.131,-1.122,.505),(.768+j*.229,-1.25,.184),(a,-1.212,.357),(a,-1.101,.409)],.023,c)
 point('heater',(x+.239,-.531,.537));point('sensor',(x-.41,.22,.723));point('water',(x-.596,-.549,1.475))
 point('meter',(1.62,-1.053,.96));point('power',(1.017,-1.108,.406));point('loss',(x-1.005,0,1.118))
 point('cup',(x,0,1.194));point('right',(x+1.05,0,1.202))
 camera((0,0,1.204),(2.383,-14,4.35),7.566)
def vacuum():
 # 透明观察盖显示试件位置。圆筒壁在热模型中按大等温环境近似。
 deck(0,0,6.3,2.88,0)
 x=-1.046
 tube('真空腔底板',(x,0,.052),(x,0,.234),1.385,plinth,.024)
 tube('真空密封座',(x,0,.206),(x,0,.289),1.338,steel,.017)
 tube('透明观察盖',(x,0,.299),(x,0,2.49),1.247,clear,.015)
 tube('观察盖顶板',(x,0,2.486),(x,0,2.551),1.253,glass,.014)
 for z in [.301,2.465]:ring('密封圈',(x,0,z),1.254,.045,teal)
 ring('上口压环',(x,0,2.535),1.278,.046,steel)
 for k in range(8):
  a=2*m.pi*k/8
  tube('压紧螺栓',(x+1.272*m.cos(a),1.272*m.sin(a),2.496),(x+1.272*m.cos(a),1.272*m.sin(a),2.599),.054,ink,.004,6)
 for u in [-1,1]:
  tube('陶瓷支座',(x+u*.573,0,.272),(x+u*.573,0,.749),.075,cream)
  tube('接线柱',(x+u*.207,.032,.276),(x+u*.207,.032,.682),.021,copper)
 box('背面绝热层',(x,0,1.327),(1.713,.205,1.44),foam,.046)
 box('恒温试样',(x,-.119,1.337),(1.586,.102,1.333),copper,.035)
 box('单个辐射表面',(x,-.18,1.337),(1.512,.025,1.253),warm,.013)
 tube('抽气单向口',(.208,0,.163),(.971,0,.163),.087,steel)
 box('真空泵',(1.914,.132,.604),(1.957,1.693,1.095),plinth,.108)
 box('泵座',(1.914,.132,.125),(2.112,1.791,.169),ink,.034)
 tube('电机',(1.483,.136,1.143),(2.68,.136,1.143),.474,teal,.042)
 for i in range(9):ring('散热环',(1.553+i*.125,.136,1.143),.482,.023,steel,(1,0,0))
 box('泵头',(1.206,.099,1.206),(.706,1.052,.959),alu,.084)
 tube('抽气管',(.566,0,.163),(.566,0,1.391),.078,steel)
 tube('抽气管',(.557,0,1.39),(.977,0,1.39),.078,steel)
 for h in [.345,1.185]:tube('抽气接头',(.566,0,h),(.566,0,h+.108),.112,teal,.01,6)
 for z in [.163,1.39]:sph('接头',(.566,0,z),.095,steel)
 tube('压力表壳',(1.385,-.688,.667),(1.385,-.844,.667),.305,ink)
 tube('仪表盘',(1.385,-.844,.667),(1.385,-.859,.667),.261,white)
 tube('表针',(1.385,-.874,.667),(1.263,-.874,.784),.012,red)
 for j in range(11):
  a=-m.pi/4+1.5*m.pi*j/10
  tube('刻度',(1.385+.196*m.cos(a),-.872,.667+.196*m.sin(a)),(1.385+.237*m.cos(a),-.872,.667+.237*m.sin(a)),.011,ink)
 knobs(2.377,-.728,.521,.206)
 point('plate',(x,-.198,1.332));point('chamber',(x-1.172,0,1.75))
 point('motor',(2.082,.073,1.536));point('dial',(1.385,-.875,.667))
 point('inside',(x-.826,-.272,1.59));point('foot',(x+.54,0,.427))
 camera((0,0,1.17),(2.74,-14.63,4.34),7.38)


def oven():
 # 烤箱局部展示，电热板在左侧，三支细探头插到不同深度。
 deck(0,0,6.22,2.50,0)
 solid=mat('烘烤试件','ECC08D',.67,.014,0.,1.,.12)
 lining=mat('炉膛隔热层','E9EBDE',.86,bump=.18)
 box('箱体背板',(0,1.092,1.143),(5.77,.133,2.174),plinth,.054)
 box('炉膛衬层',(0,1.013,1.146),(5.534,.075,1.986),lining,.023)
 for j in (-1,1):
  box('炉架',(2.857*j,.01,.705),(.122,2.172,1.323),plinth,.033)
  box('承板',(j*1.351,0,.314),(.252,1.737,.445),cream,.017)
 box('厚板试件',(.273,-.048,1.032),(4.334,1.595,1.057),solid,.039)
 box('加热面',(-1.881,-.048,1.032),(.046,1.60,1.051),copper,.008)
 box('电加热板',(-2.539,.016,1.012),(.26,1.777,1.737),ink,.046)
 for j in range(6):
  z=.374+j*.255
  tube('加热元件',(-2.364,-.901,z),(-2.364,.91,z),.087,red,.013)
  tube('加热丝端面',(-2.364,-.922,z),(-2.364,-.903,z),.057,gold,.002)
 for j,x in enumerate([-1.888,-.173,1.542]):
  tube('测温插孔',(x,-.834,1.04),(x,-.877,1.04),.089,ink)
  sph('测点',(x,-.891,1.04),.059,[red,teal,cold][j])
  tube('细探针',(x,-.89,1.026),(x,-1.026,.416),.021,steel)
  tube('探针握柄',(x,-1.007,.442),(x,-1.087,.165),.063,teal)
  point('p'+str(j),(x,-.891,1.04))
 point('heater',(-2.36,-.878,.938))
 point('face',(-1.905,-.836,1.558))
 camera((0,0,1.07),(-2.2,-14,4.72),7.46)
def square():
 # 正方形导热试验板。三个边与冷源接触，顶边由分段加热元件调温。
 deck(0,0,4.928,1.503,0)
 metal=mat('实验薄板','D9C7A6',.46,.3)
 W=3.0;z=.404
 box('压框底座',(0,.03,.151),(4.25,1.030,.19),ink,.04)
 box('冷边下导轨',(0,0,z-.082),(3.396,.512,.164),cold,.016)
 box('导热薄板',(0,0,z+W/2),(W,.127,W),metal,.009)
 for x in [-1.59,1.59]:
  box('侧向恒温导轨',(x,0,z+1.501),(.18,.424,3.007),cold,.016)
  for j in range(8):
   tube('冷边管线',(x,-.216,z+.223+.363*j),(x,-.243,z+.223+.363*j),.035,steel,.002)
  tube('冷边进回水管',(x,.120,z),(x,.120,z+3.164),.058,steel)
  tube('冷边进回水管接头',(x,.120,z+3.154),(x,.120,z+3.235),.076,plinth,.006)
 for n in range(17):
  x=(n-8)*W/17
  box('分区温控元件',(x,0,z+3.13),(.170,.252,.260),copper,.012)
  tube('引入端',(x,.042,z+3.245),(x,.042,z+3.324),.026,dark,.003)
 box('上加热器汇流排',(0,.041,z+3.345),(3,.16,.07),ink,.015)
 for a,x in [('left',-1.5),('right',1.5)]:
  for b,h in [('bottom',z),('top',z+W)]:
   point(a+b,(x,-.069,h))
 point('center',(0,-.066,z+W/2));point('heater',(0,0,z+3.141));point('cool',(-1.592,-.16,z+1.63))
 point('bottom',(0,-.234,z-.08))
 camera((0,0,1.90),(0,-14,1.7),8.449)


def touch():
 # 一对相同的模拟皮肤试块，避免把手感数字错误当作人体实测或安全阈值。
 deck(0,0,6.62,2.32,0)
 wood=mat('木样片','C39056',.64,0.,0.,1.,.18)
 tree=wood.node_tree
 tx=tree.nodes.new('ShaderNodeTexNoise');tx.inputs['Scale'].default_value=4;tx.inputs['Detail'].default_value=4
 coord=tree.nodes.new('ShaderNodeTexCoord');scale=tree.nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(.68,3.1,5.0)
 ramp=tree.nodes.new('ShaderNodeValToRGB')
 ramp.color_ramp.elements[0].color=rgba('85491B');ramp.color_ramp.elements[1].color=rgba('F7D59E')
 tree.links.new(coord.outputs['Generated'],scale.inputs[0]);tree.links.new(scale.outputs[0],tx.inputs['Vector'])
 tree.links.new(tx.outputs['Fac'],ramp.inputs[0]);tree.links.new(ramp.outputs['Color'],tree.nodes.get('Principled BSDF').inputs['Base Color'])
 gel=mat('模拟皮肤试块','E69572',.50,.06,0,1.,.038)
 for j,x in enumerate([-1.594,1.594]):
  box('隔热托',(x,0,.131),(2.68,1.85,.181),ink,.032)
  box('材料试件',(x,0,.684),(2.51,1.725,.931),[alu,wood][j],.021)
  box('热试块',(x,-.087,1.549),(1.999,1.50,.793),gel,.048)
  box('绝热压板',(x,-.087,2.052),(2.102,1.59,.202),cream,.024)
  box('压力分配板',(x,-.087,2.185),(1.749,1.275,.083),steel,.02)
  tube('配重',(x,-.087,2.217),(x,-.087,2.512),.449,plinth,.015)
  tube('握柄',(x,-.087,2.494),(x,-.087,2.662),.16,ink,.011)
  tube('界面测温端',(x,-.814,1.152),(x,-.895,1.152),.072,teal)
  point('face'+str(j),(x,-.88,1.152));point('hot'+str(j),(x,-.84,1.557));point('sample'+str(j),(x,-.861,.673))
 camera((0,0,1.224),(1.36,-14.32,4.78),7.778)


def annulus(name,ri,ro,z,d,material):
 N=144;vs=[];fs=[]
 for radius,width in [(ri,-.5*d),(ro,-.5*d),(ro,.5*d),(ri,.5*d)]:
  for j in range(N):
   a=2*m.pi*j/N;vs.append((radius*m.cos(a),radius*m.sin(a),z+width))
 for k in range(4):
  for j in range(N):
   e=(j+1)%N;f=(k+1)%4
   fs.append((k*N+j,k*N+e,f*N+e,f*N+j))
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
 for p in me.polygons:p.use_smooth=p.index//N in [1,3]
 obj=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(obj);me.materials.append(material)
 b=obj.modifiers.new('端面倒角','BEVEL');b.width=min(d/7,.014);b.segments=3
 return obj
def annular():
 # 供热管外半径 10、圆形环肋外半径 30、肋厚 1，半径同一比例。
 annulus('供热管',.557,.714,1.015,2.84,copper)
 annulus('环肋片',.714,2.142,1.03,.0714,alu)
 annulus('内孔端面',.56,.714,2.439,.013,gold)
 annulus('管脚隔热台',.714,1.018,-.24,.22,plinth)
 for k in [0,1,2,3,4]:
  r=.714+1.428*k/4;v=(.764*r,-.645*r,1.07)
  point('rad'+str(k),v)
 for k in [.5,1.5,2.5,3.5]:
  ring('网格环带分界',(.0,.0,1.066),.714+1.428*k/4,.0065,teal)
 point('shaft',(-.537,-.465,1.85))
 point('outer',(-2.14,.0,1.03))
 point('face',(-1.196,-.688,1.069))
 camera((0,0,1.06),(1.45,-13.8,7.641),6.956)


# EXTRA
if __name__=='__main__':
 for key in job.split(','):
  setup();globals()[key]();save(key)
