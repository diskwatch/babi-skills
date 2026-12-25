# check.py <folder> <secs of talk>: words, loudness, black/freeze, frame count per mp4
import sys,glob,subprocess,re,numpy as np,os
from faster_whisper import WhisperModel
m=WhisperModel('medium.en',device='mps',compute_type='float16')
for f in sorted(glob.glob(sys.argv[1]+'/*.mp4')):
    if len(sys.argv)>3 and sys.argv[3] not in f: continue
    r=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-vf','scale=480:-2,blackdetect=d=0.1:pix_th=0.06,freezedetect=n=-55dB:d=0.4','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    s=r[r.rindex('Summary'):];x=np.frombuffer(subprocess.run(['ffmpeg','-v','quiet','-t',sys.argv[2],'-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    g,_=m.transcribe(x,condition_on_previous_text=False)
    print('##',os.path.basename(f),re.search(r'I:\s+\S+ LUFS',s)[0],re.search(r'Peak:\s+\S+',s)[0],re.findall(r'frame=\s*(\d+)',r)[-1],re.findall(r'black_start\S+|freeze_start: \S+',r));print('  ',' '.join(z.text.strip() for z in g),flush=True)
