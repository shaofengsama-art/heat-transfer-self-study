"""在实际成片内解码音轨，检查时长、分段、响度，并关联加音前的文字框预检。"""
from pathlib import Path
import csv,sys,hashlib,math,array,json
from 实验对照 import media, films
from 物理图版.音画合成 import ff,sha,stream,meter,probe
S=Path(__file__).resolve().parent;P=S/'物理图版';B=S.parent;A=B/'核验'
def table(name):
 p=A/(name+'.csv')
 assert p.read_bytes()==(S/'追溯'/p.name).read_bytes()
 return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def main():
 old={r['视频']:r for r in table('短片文字预检')}
 prove={r['视频']:r for r in table('音画合成记录')}
 assert old.keys()==prove.keys() and len(old)==22
 rows=table('讲解时间')
 text=P/'讲解.txt'
 script={};scriptRows=[]
 for group in text.read_text().split('#')[1:]:
  k,*lines=group.strip().splitlines()
  script[k]=[t.split('|') for t in lines]
  scriptRows.extend((k,t,q) for t,q in script[k])
 assert [(r['片名标识'],r['分镜秒'],r['讲解词']) for r in rows]==scriptRows and len(rows)==94
 track=[];checks=[];pairs=[]
 for key,name in media.items():
  one=two=None
  subtitles=[r for r in rows if r['片名标识']==key]
  duration,_,chapters=films[key]
  times=[int(r['分镜秒']) for r in subtitles]
  assert times[0]==0 and times==sorted(set(times)) and set(times).issubset({q[0] for q in chapters})
  assert [int(r['截止秒']) for r in subtitles]==times[1:]+[duration]
  for orient in ('','竖屏'):
   p=B/'实验室'/orient/name;rel=p.relative_to(B/'实验室').as_posix()
   info=prove[rel];src=old[rel]
   assert key==info['片名标识']==src['片名标识']
   assert info['讲解稿SHA256']==sha(text) and info['母版SHA256']==src['SHA256']
   for n in ('排片.cjs','双屏影片.js','设备与设计影片.js','分镜.txt'):assert sha(P/n)==src[n]
   assert int(src['最低设计字级'])>=(59 if orient else 39) and float(src['最小边距'])>=8
   assert info['成片SHA256']==sha(p)
   assert info['母版H264']==info['成片H264']==stream(p,'v')
   assert info['成片AAC']==stream(p,'a')
   vs,au=probe(p)
   assert vs['nb_frames']==src['编码帧']
   assert (au['codec_name'],au['sample_rate'],au['channels'],au['profile'])==('aac','48000',1,'LC')
   assert au['tags']['language'] in ('zho','chi')
   assert all(abs(float(s['start_time']))<.001 and abs(float(s['duration'])-duration)<.001 for s in [vs,au])
   raw=ff('-i',p,'-map','0:a:0','-ar','16000','-ac','1','-f','s16le','-')
   digest=hashlib.sha256(raw).hexdigest()
   if not orient:one=(digest,info['成片AAC'],info['旁白WAV'])
   else:two=(digest,info['成片AAC'],info['旁白WAV'])
   samples=array.array('h');samples.frombytes(raw)
   if sys.byteorder!='little':samples.byteswap()
   rate=16000
   # AAC 每个包 1024 个采样，结尾可能有不足一包的零填充。
   assert abs(len(samples)/rate-duration)<.023
   m=meter(p);I=float(m['input_i']);peak=float(m['input_tp'])
   assert -19.4<I<-16.5 and peak<-.75,(rel,I,peak)
   def db(sec,end):
    a=samples[round(sec*rate):round(end*rate):2]
    rms=math.sqrt(sum(x*x for x in a)/max(1,len(a)))
    return 20*math.log10(max(rms,1e-4)/32768)
   prev=0
   for ix,r in enumerate(subtitles):
    t,u=int(r['分镜秒']),int(r['截止秒'])
    start,stop=float(r['起秒']),float(r['止秒'])
    assert t+.1<=start<stop<u-.17 and stop-start>.7
    sound=db(start,stop);gap=db(prev+.04,start-.03)
    assert sound>-36 and gap<-48,(key,t,sound,gap)
    # 两端须有可辨声音，不能只在时间窗中间有一小段。短句也需要落在对应画面内。
    front=db(start,min(stop,start+.72));back=db(max(start,stop-.75),stop)
    assert min(front,back)>-45,(key,t,front,back)
    checks.append([rel,t,start,stop,round(sound,2),round(gap,2),round(front,2),round(back,2),r['讲解词']])
    prev=stop
   assert db(prev+.05,duration)<-48
   track.append([rel,duration,len(subtitles),au['codec_name'],au['sample_rate'],au['channels'],I,peak,len(samples),digest,info['成片AAC'],info['成片H264']])
  assert one==two
  pairs.append(key)
 assert len(pairs)==11 and len(track)==22 and len(checks)==188
 for name,header,data in [('讲解音轨',['视频','秒','讲解段','格式','采样率Hz','声道','综合响度LUFS','真峰值dBTP','复核样本数16kHz','解码音轨SHA256','AAC','H264'],track),('逐段音量',['视频','分镜秒','起秒','止秒','整段dBFS','句前间隔dBFS','句首dBFS','句尾dBFS','讲解词'],checks)]:
  with (A/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
   w=csv.writer(f);w.writerow(header);w.writerows(data)
 print('解说',len(pairs),'部，',len(track),'个音轨，',len(checks),'段。横竖屏原画码流均与母版一致，配对解码音频一致。')
 print('综合响度',min(t[6] for t in track),'至',max(t[6] for t in track),'LUFS，最大真峰值',max(t[7] for t in track),'dBTP')
if __name__=='__main__':main()
