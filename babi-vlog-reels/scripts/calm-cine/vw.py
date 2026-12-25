import subprocess,numpy as np,json,glob,os
from faster_whisper import WhisperModel
O='vl/words.json';R=json.load(open(O)) if os.path.exists(O) else {}
m=WhisperModel('medium.en',device='mps',compute_type='float16')
for f in sorted(glob.glob('vl/*.wav')):
    k=os.path.basename(f)[:-4]
    if k in R: continue
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','quiet','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    s,_=m.transcribe(x,word_timestamps=True,condition_on_previous_text=False,language='en');R[k]=[(w.word.strip(),round(w.start,2),round(w.end,2)) for z in s for w in z.words];json.dump(R,open(O,'w'));print(k[:4],' '.join(w[0] for w in R[k]),flush=True)
print('DONE')
