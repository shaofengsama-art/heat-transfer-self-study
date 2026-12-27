"""The 3D lifting motion is illustrative; heat transfer starts after immersion.
Usage: Blender -b --factory-startup -P motion.py -- bath motion /tmp/frames
"""
from pathlib import Path
import sys, math
HOME=Path(__file__).resolve().parent
sys.path.insert(0,str(HOME))
import apparatus as a
import bpy
out=Path(a.args[2])
out.mkdir(parents=True,exist_ok=True)
a.setup()
a.bath()
s=a.scene
cam=s.camera
s.cycles.samples=12
s.cycles.adaptive_threshold=.035
s.render.resolution_x=1216
s.render.resolution_y=684
s.render.fps=24
s.frame_start=1
s.frame_end=65
s.render.filepath=str(out/'fall_')
bpy.ops.object.empty_add(type='PLAIN_AXES',location=(0,0,0))
hoist=bpy.context.object
hoist.name='刚体升降平台'
for o in s.objects:
 if any(o.name.startswith(k) for k in ['均匀热板','板厚方向','侧缘耐温','支承吊杆','固定铆头','承吊螺母','边缘卡带','提梁','提升吊环','上方吊索','中心测温','内埋探头','板芯探头','表面薄片','表面传感','表面探头']):
  o.parent=hoist
def setpose(frame,d):
 hoist.location.z=d
 hoist.keyframe_insert('location',frame=frame)
 cam.location.z=1.273+3.91+d*.495
 cam.data.ortho_scale=7.46+d*1.676
 cam.keyframe_insert('location',frame=frame)
 cam.data.keyframe_insert('ortho_scale',frame=frame)
for j in range(65):
 u=j/64
 setpose(j+1,1.806*(1-(u*u*(3-2*u))))
s.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
s.render.filepath='//../另存渲染/入水过程/帧_'
bpy.ops.wm.save_as_mainfile(filepath=str(a.MODELS/'入水过程.blend'),compress=True,relative_remap=False)
s.render.filepath=str(out/'fall_')
bpy.ops.render.render(animation=True)

