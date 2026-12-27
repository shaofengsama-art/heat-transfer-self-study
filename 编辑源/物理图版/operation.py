"""平壁测点巡视和直肋装配。示意运动的秒数与模型求解时间无关。
Blender -b --factory-startup -P operation.py -- wall motion /tmp/lab
"""
from pathlib import Path
import json,math,sys
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE))
import apparatus as a
kind=a.args[0]
assert kind in ['wall','fin']
folder=Path(a.args[2])/kind
folder.mkdir(parents=True,exist_ok=True)
def init():
 a.setup();getattr(a,kind)()
 s=a.scene;s.cycles.samples=13;s.cycles.adaptive_threshold=.035
 s.render.resolution_x=1408;s.render.resolution_y=792;s.render.fps=24
 s.frame_start=1;s.frame_end=81 if kind=='wall' else 49
 s.render.filepath='//'+kind+'_'
 return s
def parent_to(name,ids,p):
 x=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(x);x.location=p
 bpy.context.view_layer.update()
 for obj in a.scene.objects:
  if obj!=x and obj.name.startswith(ids):
   M=obj.matrix_world.copy();obj.parent=x;obj.matrix_world=M
 return x
def smooth(t):return t*t*(3-2*t)
def pose(s,at,offset,width,i):
 cam=s.camera;cam.location=Vector(at)+Vector(offset)
 cam.rotation_euler=(-Vector(offset)).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=width
 cam.keyframe_insert('location',frame=i);cam.keyframe_insert('rotation_euler',frame=i);cam.data.keyframe_insert('ortho_scale',frame=i)
s=init()
if kind=='wall':
 fan=parent_to('风杯转动示意',('风杯','杯口'),(2.40,.62,1.4))
 for j in range(81):
  angle=-6.4+12.8*smooth(j/48) if j<=48 else 6.4-4.4*smooth((j-48)/32)
  pose(s,(0,0,1),(angle,-13,4.8),7.23,j+1)
  fan.rotation_euler.z=-4*math.pi*j/80
  fan.keyframe_insert('rotation_euler',frame=j+1)
else:
 fins=parent_to('十片直肋整体安装示意',('铝直肋','研究对象示踪边','示踪端'),(0,0,0))
 for j in range(49):
  height=.86*(1-smooth(j/48))
  pose(s,(0,0,.57+.5*height),(5.8,-13,5.85),7.44+.60*height,j+1)
  fins.location.z=height;fins.keyframe_insert('location',frame=j+1)
frames=[]
for j in range(s.frame_end):
 s.frame_set(j+1);bpy.context.view_layer.update();points={}
 for name,pos in a.anchors.items():
  delta=fins.location.z if kind=='fin' and (name.startswith('fin') or name in ['tip','root','area','width','edge']) else 0.
  ndc=world_to_camera_view(s,s.camera,Vector(pos)+Vector((0,0,delta)))
  points[name]=[round(800*ndc.x,4),round(450*(1-ndc.y),4)]
 frames.append(points)
(folder/'projection.json').write_text(json.dumps(frames,ensure_ascii=False))
bpy.context.preferences.filepaths.save_version=0
s.frame_set(1)
title='平壁测点巡视' if kind=='wall' else '直肋装配'
s.render.filepath='//../另存渲染/'+title+'/帧_'
bpy.ops.wm.save_as_mainfile(filepath=str(a.MODELS/(title+'.blend')),compress=True,relative_remap=False)
s.render.filepath=str(folder/(kind+'_'))
s.render.use_overwrite=True
bpy.ops.render.render(animation=True)
