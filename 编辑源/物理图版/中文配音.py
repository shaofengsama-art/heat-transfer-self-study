"""可选的编辑工具。用本地 Kokoro v1.1-zh 逐句生成旁白，不联网，不改母片。
用法见构建说明，常规重建不需要语音模型或 ONNX Runtime。
"""
import sys,hashlib,subprocess,os,wave,csv,json
from pathlib import Path
import numpy as np
import onnxruntime as ort
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from 实验对照 import films
SR=24000
def sha(b):return hashlib.sha256(b).hexdigest()
def synth(model):
 for name,tag in [
  ('model.onnx','99db0bc8fd0c5033d249fe922db16768b71b4a6b26cfd93d206fbf66c76efb5f'),
  ('voices.bin','e64a5a581d8c2a350d848f51c3121657cd83aa07ed6109172177345874a7244c'),
  ('tokens.txt','931ab2df2400cd65d580a22402024c2347ced8ae9ea300e545144b1aacc48e14'),
  ('lexicon-zh.txt','fea060803db3e59193987f1a3436f56917bda09f3b3595b6588e46ae60cebf93')]:
  assert sha((model/name).read_bytes())==tag,name
 cfg=ort.SessionOptions()
 cfg.intra_op_num_threads=3
 sess=ort.InferenceSession(str(model/'model.onnx'),sess_options=cfg,providers=['CPUExecutionProvider'])
 meta=sess.get_modelmeta().custom_metadata_map
 assert int(meta['sample_rate'])==SR and meta['speaker_names'].split(',')[3]=='zf_001'
 styles=np.fromfile(model/'voices.bin',dtype=np.float32).reshape(103,510,256)
 table={k:int(v) for k,v in (r.rsplit(' ',1) for r in (model/'tokens.txt').read_text().splitlines())}
 lex={r[0]:r[1:] for r in (ln.split() for ln in (model/'lexicon-zh.txt').read_text().splitlines()) if len(r)>1}
 # 逐字确定多音字和连续变调。书稿及字幕保留原字。
 def encode(text):
  src=text.translate(str.maketrans('，。？；！',',.?;!'))
  seq=[]
  for j,c in enumerate(src):
   if c in ',.?;!':seq.append([c]);continue
   code={'差':'叉','肋':'类','长':'常','累':'垒'}.get(c,c)
   if c=='量' and src[j-1] in '着只':code='良'
   if c=='地' and src[j+1:j+2] in ['方','温']:code='第'
   if c=='地' and src[j-1]=='当':code='第'
   if c=='为' and src[j:j+2] in ('为零','为例'):code='围'
   if c=='了' and src[j:j+2]=='了解':code='了'
   ph=lex[code][:]
   if c in '着的了们吗呢个子':ph[-1]='5'
   if c=='一' and src[j-1]!='第' and src[j+1:j+2] not in ('','.',',','?','!','十','百','千'):
    ph[-1]='2' if lex[src[j+1]][-1]=='4' or src[j+1]=='个' else '4'
   if c=='不' and src[j+1] in lex and lex[src[j+1]][-1]=='4':ph[-1]='2'
   if seq and ph[-1]=='3' and seq[-1][-1]=='3':seq[-1][-1]='2'
   seq.append(ph)
  tok=[0]+[table[q] for row in seq for q in row]+[0]
  assert len(tok)<510
  return tok
 def gen(tok,speed):
  y=sess.run(['audio'],dict(tokens=np.array([tok],np.int64),style=styles[3,len(tok)-2][None,:],speed=np.array([speed],np.float32)))[0].ravel()
  assert np.all(np.isfinite(y)) and len(y)>SR and max(abs(y[-480:]))<.005
  # 在标点之后留白，避免截断词尾。只裁去开头和结尾低于阈值的多余静音。
  nz=np.flatnonzero(np.abs(y)>.001)
  y=y[max(0,nz[0]-1800):nz[-1]+3400].copy()
  y[:300]*=np.linspace(0,1,300);y[-500:]*=np.linspace(1,0,500)
  return y
 return encode,gen
def wav(path,y):
 with wave.open(str(path),'wb') as f:
  f.setparams((1,2,SR,0,'NONE','not compressed'))
  f.writeframes(np.round(np.clip(y,-.98,.98)*32767).astype('<i2').tobytes())
def main(model,dst):
 dst.mkdir(parents=True,exist_ok=True)
 cache=dst/'逐句';cache.mkdir(exist_ok=True)
 encode,gen=synth(model)
 records=[]
 data=(here/'讲解.txt').read_text()
 for group in data.split('#')[1:]:
  k,*lines=group.strip().splitlines()
  duration,_,marks=films[k];cue={t for t,title in marks}
  rows=[r.split('|') for r in lines]
  times=[int(t) for t,_ in rows]+[duration]
  assert times[0]==0 and times==sorted(set(times)) and all(t in cue for t in times[:-1])
  track=np.zeros(SR*duration,dtype=np.float32)
  for (stamp,txt),start,stop in zip(rows,times,times[1:]):
   available=(stop-start)-.33
   tokens=encode(txt)
   speed=1.0 if len(txt)/(stop-start)<4 else 1.045
   tag=f'{k}-{start:02d}'
   for attempt in range(5):
    symbol=sha(json.dumps([tokens,speed,'zf_001',2]).encode())[:14]
    f=cache/(tag+'-'+symbol+'.npy')
    if not f.is_file():np.save(f,gen(tokens,speed))
    y=np.load(f,allow_pickle=False);span=len(y)/SR
    if span<=available or speed>=1.18:break
    speed=min(1.18,round(speed*max(1.045,span/available*1.016),3))
   if span>available:
    print('改写',tag,txt,round(span,3),'限',available,flush=True)
    continue
   gain=min(.86/np.max(np.abs(y)),.112/np.sqrt(np.mean(y*y)))
   y=y*gain
   a=start*SR+int(.14*SR);b=a+len(y)
   assert b<(stop-.18)*SR
   track[a:b]=y
   wav(cache/(tag+'.wav'),y)
   records.append([k,start,stop,round(a/SR,5),round(b/SR,5),speed,txt])
   print(tag,round(span,2),speed,round(stop-b/SR,2),txt,flush=True)
  wav(dst/(k+'.wav'),track)
 with (dst/'讲解时间.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(['片名标识','分镜秒','截止秒','起秒','止秒','语速','讲解词']);w.writerows(records)
 assert len(records)==sum(1 for line in data.splitlines() if line and not line.startswith('#'))
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
