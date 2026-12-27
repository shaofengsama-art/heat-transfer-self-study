"""真实几何的装配示意。动作不代表稳态达到所用的时间。
使用 Blender -b --factory-startup -P designMotion.py -- shield motion /path/to/frames/示教
"""
import math as m,sys,bpy
from pathlib import Path
from mathutils import Vector
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import apparatus as a
import equipmentModels as geometry
key=a.args[0];assert key in ('shield','layout')
out=Path(a.args[2])/key;out.mkdir(parents=True,exist_ok=True)
geometry.key=key
a.setup();getattr(geometry,key)()
s=a.scene;s.cycles.samples=12;s.cycles.adaptive_threshold=.035
s.render.resolution_x=1408;s.render.resolution_y=792;s.render.fps=24
s.frame_start=1;s.frame_end=73 if key=='shield' else 97
camera=s.camera;original=camera.location.copy();w=camera.data.ortho_scale
def ease(x):
 x=max(0,min(1,x))
 return x*x*(3-2*x)
def move(o,p,number):
 o.location=p;o.keyframe_insert('location',frame=number)
def shift(cam,dz,width,number):
 move(cam,original+Vector((0,0,dz)),number);cam.data.ortho_scale=width
 cam.data.keyframe_insert('ortho_scale',frame=number)
if key=='shield':
 title='遮热屏插入'
 objects=[(o,o.location.copy()) for o in s.objects if o.name.startswith(('不透明等温薄屏','薄屏端缘','可拆卸夹持条','夹把'))]
 assert len(objects)==6
 for j in range(73):
  dz=3.15*(1-ease(j/72))
  shift(camera,dz*.5,w+dz*1.68,j+1)
  for o,p in objects:move(o,p+Vector((0,0,dz)),j+1)
else:
 title='散热板材料换位'
 pieces=[next(o for o in s.objects if o.name.startswith('设计块'+str(j))) for j in [1,6]]
 orig=[o.location.copy() for o in pieces];D=orig[1]-orig[0]
 # 在上方分道，保持棱边方向不变。交换位置时两个块都已越过最高支座。
 for j in range(97):
  t=j/96;p=ease((t-.24)/.52)
  lift=1.07*ease(min(t,1.-t)/.24)
  wave=1.32*m.sin(p*m.pi)
  shift(camera,lift*.51,w+lift*1.38,j+1)
  loc=[]
  for i,o in enumerate(pieces):
   sign=1-2*i
   q=orig[i]+Vector((0,0,lift))+sign*(D*p+Vector((wave*.5,wave,0)))
   loc.append(q);move(o,q,j+1)
  assert max(abs(loc[0][k]-loc[1][k]) for k in [0,1])>=1.504-1e-6
bpy.context.preferences.filepaths.save_version=0
s.frame_set(1);s.render.filepath='//../另存渲染/'+title+'/帧_'
bpy.ops.wm.save_as_mainfile(filepath=str(a.MODELS/(title+'.blend')),compress=True,relative_remap=False)
s.render.filepath=str(out/(key+'_'));s.render.use_overwrite=True
bpy.ops.render.render(animation=True)
