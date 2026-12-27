"""Blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P 模型检查.py
检查本书自制场景。若显式传 --relative 则仅将此前场景中的渲染目标改为相对目录。"""
from pathlib import Path
import bpy,hashlib,csv,sys
here=Path(__file__).resolve().parent
movement={'入水过程':65,'平壁测点巡视':81,'直肋装配':49,'遮热屏插入':73,'散热板材料换位':97}
def check(src):
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
 scene=bpy.context.scene
 target='//../另存渲染/'+src.stem+('/帧_' if src.stem in movement else '.png')
 if scene.render.filepath!=target and '--relative' in sys.argv:
  scene.render.filepath=target
  bpy.context.preferences.filepaths.save_version=0
  bpy.ops.wm.save_as_mainfile(filepath=str(src),compress=True,relative_remap=False)
 assert scene.render.filepath==target,(src.name,'渲染目标位置',scene.render.filepath)
 models=[v for v in scene.objects if v.type in ('MESH','CURVE')]
 lights=[v for v in scene.objects if v.type=='LIGHT']
 assert len(models)>3 and lights and scene.camera and scene.camera.type=='CAMERA',src.name
 assert not bpy.data.libraries,src.name
 used=[im.name for im in bpy.data.images if im.source=='FILE' and im.filepath and not im.packed_file]
 assert not used,(src.name,used)
 frames=movement.get(src.stem,1)
 if frames!=1:
  assert scene.frame_start==1 and scene.frame_end==frames and scene.render.fps==24
  def pose(t):
   scene.frame_set(t)
   return tuple(tuple(round(x,6) for row in v.matrix_world for x in row) for v in [scene.camera,*models])
  assert len(set(pose(t) for t in [1,frames//2,frames]))==3
 else:
  assert (scene.render.resolution_x,scene.render.resolution_y)==(2048,1152)
 print(src.name,len(models),len(lights),scene.render.filepath)
 return (src.name,len(models),len(lights),scene.camera.data.type,scene.render.engine,frames,len(used),bpy.app.version_string,hashlib.sha256(src.read_bytes()).hexdigest())
rows=[check(src) for src in sorted((here/'模型').glob('*.blend'))]
assert len(rows)==31
with (here/'Blender模型检查.csv').open('w',encoding='utf-8-sig',newline='') as file:
 w=csv.writer(file);w.writerow(['场景','网格及曲线数','灯光数','相机投影','渲染器','教学帧数','外部贴图依赖','软件版本','SHA256']);w.writerows(rows)
print('场景可用',len(rows))
