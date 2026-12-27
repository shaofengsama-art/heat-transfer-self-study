"""离线给已通过文字框核验的横竖母版加入解说。只写新目录，视频码流不重编码。
python3 音画合成.py 原版实验室路径 讲解wav目录 新输出目录
"""
import sys,hashlib,subprocess,json,re,csv,shutil
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
from 实验对照 import media,films
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ff(*args):
 return subprocess.check_output(['ffmpeg','-nostdin','-v','error','-xerror',*map(str,args)])
def probe(file):
 return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(file)]))['streams']
def stream(p,kind):
 # 去容器，比较完整 H.264 Annex B 码流或 AAC ADTS 码流。
 opt=['-bsf:v','h264_mp4toannexb','-f','h264'] if kind=='v' else ['-f','adts']
 return hashlib.sha256(ff('-i',p,'-map','0:'+kind+':0','-c','copy',*opt,'-')).hexdigest()
def meter(p,fx=''):
 r=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-nostats','-xerror','-i',str(p),'-map','0:a:0','-af',fx+'loudnorm=I=-18:TP=-2.5:LRA=7:print_format=json','-f','null','-'],capture_output=True,text=True,check=True)
 return json.loads(r.stderr[r.stderr.rfind('{'):r.stderr.rfind('}')+1])
def mix(src,voice,dst):
 assert not dst.exists()
 assert dst.resolve()!=src.resolve()
 (dst/'竖屏').mkdir(parents=True)
 manifest=P.parent/'追溯/短片文字预检.csv'
 original={r['视频']:r for r in csv.DictReader(manifest.open(encoding='utf-8-sig'))}
 assert len(original)==22
 summary=[]
 for k,name in media.items():
  track=voice/(k+'.wav')
  assert abs(float(probe(track)[0]['duration'])-films[k][0])<.001
  opts='highpass=f=65,'
  m=meter(track,opts)
  norm='loudnorm=I=-18:TP=-2.5:LRA=7:linear=true:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}'.format(**m)
  audio=dst/(k+'.m4a')
  ff('-i',track,'-af',opts+norm+',aresample=48000,apad,atrim=end_sample='+str(48000*films[k][0]),'-c:a','aac','-b:a','96k','-ar','48000','-ac','1',audio)
  h=stream(audio,'a')
  for v in ('','竖屏'):
   inp=src/v/name;key=inp.relative_to(src).as_posix()
   old=sha(inp);base=original[key]
   assert old==base['SHA256'] and k==base['片名标识'] and len(probe(inp))==1
   for script in ['排片.cjs','双屏影片.js','设备与设计影片.js','分镜.txt']:assert sha(P/script)==base[script]
   result=dst/v/name
   ff('-i',inp,'-i',audio,'-map','0:v:0','-map','1:a:0','-c','copy','-metadata:s:a:0','language=zho','-metadata:s:a:0','handler_name=普通话讲解','-metadata','title='+name[:-4],'-movflags','+faststart',result)
   vs,au=probe(result)
   x,y=stream(inp,'v'),stream(result,'v')
   assert x==y and stream(result,'a')==h
   assert vs['nb_frames']==base['编码帧'] and au['codec_name']=='aac' and au['channels']==1
   assert all(abs(float(z['duration'])-films[k][0])<.001 for z in [vs,au])
   summary.append([key,k,old,x,sha(result),y,h,sha(track),sha(P/'讲解.txt')])
   print('原画一致',key,vs['nb_frames'],au['duration'],flush=True)
  audio.unlink()
 assert len(summary)==22
 with (dst/'音画合成记录.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(['视频','片名标识','母版SHA256','母版H264','成片SHA256','成片H264','成片AAC','旁白WAV','讲解稿SHA256']);w.writerows(summary)
 shutil.copy2(voice/'讲解时间.csv',dst)
if __name__=='__main__':mix(*map(Path,sys.argv[1:]))
