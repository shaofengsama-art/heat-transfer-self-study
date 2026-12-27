"""视频全解码及读者定位点核查。取自成品视频，非合成前关键帧。"""
from pathlib import Path
from 实验图 import films,specs,captions
import subprocess,hashlib,csv,json
S=Path(__file__).resolve().parent;B=S.parent;A=B/'核验';assets=S/'物理图版'
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
for k in list(specs)+['bare','onefin','five','inlinebank','widebank','noscreen','layoutb']:
 for suffix in ['.json','.png','.webp']:assert (assets/'渲染'/(k+suffix)).stat().st_size>0
 assert (assets/'模型'/(k+'.blend')).stat().st_size>1024
 if k in specs:
  data=json.loads((assets/'工况'/(k+'.json')).read_text());assert data
for name in ['入水过程','平壁测点巡视','直肋装配','遮热屏插入','散热板材料换位']:
 assert (assets/'模型'/(name+'.blend')).stat().st_size>1024
rows=[];cues=[]
frames=A/'视频实帧';frames.mkdir(exist_ok=True)
def check(k,duration,poster,chapters,vertical):
 resolution=[1080,1566] if vertical else [1920,1080]
 sub='竖屏' if vertical else ''
 file=B/'实验室'/sub/specs[k][-1];assert file.stat().st_size>10000
 r=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(file)]))
 assert len(r['streams'])==2 and r['streams'][1]['codec_name']=='aac'
 s=r['streams'][0]
 assert [s['width'],s['height'],s['codec_name'],s['pix_fmt'],s['avg_frame_rate']]==[*resolution,'h264','yuv420p','24/1']
 assert abs(float(s['duration'])-duration)<.001 and int(s['nb_frames'])==duration*24
 framesig=subprocess.check_output(['ffmpeg','-v','error','-xerror','-threads','4','-i',str(file),'-an','-vf','scale=100:145' if vertical else 'scale=160:90','-f','framemd5','-']).decode().splitlines()
 hashes=[t.split(',')[-1].strip() for t in framesig if t and not t.startswith('#')]
 segments={'wall':(10,12),'bath':(9,15),'fin':(6,8),'windplate':(20,27),'tubebank':(17,21),'condense':(20,27),'spectrometer':(5,9),'shield':(5,8),'exchanger':(26,33),'diffusion':(12,19),'layout':(18,22)}
 a,b=segments[k];motion=len(set(hashes[a*24:b*24]))
 assert len(hashes)==duration*24 and len(set(hashes))>=len(chapters) and motion>=12,(k,len(hashes),motion)
 video=file.relative_to(B/'实验室').as_posix()
 assert [t for t,label in chapters]==sorted(set(t for t,label in chapters))
 assert sorted(set(r[0] for r in captions[k]))==[r[0] for r in captions[k]]
 assert captions[k][0][0]==0 and captions[k][-1][0]<duration
 for t,label in chapters:
  assert 0<=t<duration
  text=[r[1] for r in captions[k] if r[0]<=t][-1]
  name=f'{k}-{t:02}s{sub}.png'
  subprocess.run(['ffmpeg','-v','error','-xerror','-y','-ss',str(t),'-i',str(file),'-frames:v','1','-vf','scale=540:783' if vertical else 'scale=960:540',str(frames/name)],check=True)
  cues.append([video,t,label,text,name])
 rows.append([video,duration,len(hashes),len(set(hashes)),len(chapters),len(captions[k]),'%d×%d'%tuple(resolution),f'{a}–{b} 秒抽查 {motion} 帧指纹','H.264 / 24 fps / yuv420p','普通话讲解 / AAC-LC / 48 kHz 单声道','全解码通过',digest(file)])
 print(video,duration,'s',len(hashes),'帧',len(chapters),'个片段')
for k,(duration,poster,chapters) in films.items():
 for vertical in [False,True]:check(k,duration,poster,chapters,vertical)
assert len(rows)==22
for name,items in [('短片全解码',[['视频','秒','解码帧','不同帧指纹数（缩小）','定位点','同步字幕','分辨率','动态区间','格式','声音','状态','SHA256']]+rows),('短片片段核对',[['视频','视频秒','定位名称','同步字幕','视频实帧']]+cues)]:
 with (A/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(items)
