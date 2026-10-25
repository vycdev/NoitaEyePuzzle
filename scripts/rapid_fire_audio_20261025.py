"""Single <=10-minute source-audit idea. Public model; cached public audio only."""
from pathlib import Path
import hashlib,json,os,time,urllib.request
import rapid_fire_marathon_20261025 as m

def main():
    t=m.begin('01'); end=time.monotonic()+570
    gen=m.GEN/'audio';gen.mkdir(parents=True,exist_ok=True)
    def guard():
        m.guard()
        if time.monotonic()>end: raise TimeoutError('Ten-minute audio idea cap')
    def fetch(url,path,cap):
        guard(); req=urllib.request.Request(url,headers={'User-Agent':'NoitaEyePuzzle-bounded-public-research/1.0'})
        with urllib.request.urlopen(req,timeout=30) as r,path.open('xb') as f:
            size=0
            while chunk:=r.read(1024*1024):
                guard();size+=len(chunk);assert size<=cap;f.write(chunk)
        return m.pin(path)
    base=m.ROOT/'results/developer_audio_20261016/generated'
    audio=base/'episode.mp3'; assert m.pin(audio)['sha256']=='18e04bfde9f49211e8b42f5dd323ed08f2ded038d233ca04ca2b296c68b68b88'
    requests=[]
    try:
        repo='Systran/faster-whisper-base.en'
        meta=gen/'model_metadata.json';requests.append(fetch('https://huggingface.co/api/models/'+repo,meta,1000000))
        md=json.loads(meta.read_bytes());rev=md['sha'];modeldir=gen/'model';modeldir.mkdir(exist_ok=True)
        files=[x['rfilename'] for x in md['siblings'] if x['rfilename'] in {'config.json','model.bin','tokenizer.json','vocabulary.txt','vocabulary.json','preprocessor_config.json'}]
        for name in files: requests.append(fetch('https://huggingface.co/'+repo+'/resolve/'+rev+'/'+name,modeldir/name,200000000))
        # Local directories avoid any model-cache writes outside the repository.
        os.environ['HF_HUB_OFFLINE']='1';os.environ['HF_HUB_DISABLE_IMPLICIT_TOKEN']='1'
        from faster_whisper import WhisperModel
        from faster_whisper.audio import decode_audio
        import numpy as np
        guard(); samples=decode_audio(str(audio),sampling_rate=16000)
        model=WhisperModel(str(modeldir),device='cpu',compute_type='int8',cpu_threads=4,local_files_only=True)
        clips=[('false_solution',1195,1625),('archive_secret',6670,6830)]
        allrows=[]
        for name,a,b in clips:
            guard();segments,info=model.transcribe(samples[a*16000:b*16000],language='en',beam_size=5,condition_on_previous_text=False,vad_filter=False)
            for s in segments:
                guard();allrows.append({'clip':name,'start':a+s.start,'end':a+s.end,'text':s.text,'avg_logprob':s.avg_logprob})
        silence,info=model.transcribe(np.zeros(16000*5,dtype=np.float32),language='en',beam_size=5,condition_on_previous_text=False)
        silent=[s.text for s in silence]
        output=gen/'BASE_EN_TRANSCRIPT.jsonl'
        with output.open('x',encoding='utf8') as f:
            for row in allrows:f.write(json.dumps(row)+'\n')
        old=[json.loads(x) for x in (base/'TRANSCRIPT.jsonl').read_text('utf8').splitlines()]
        receipt={'repository':repo,'revision':rev,'requests':requests,'audio':m.pin(audio),'transcript':m.pin(output),
                 'clips':clips,'segments':len(allrows),'silence_control_output':silent,
                 'old_segments_overlapping_clips':sum(any(s['start']<b and s['end']>a for _,a,b in clips) for s in old),
                 'speech_status':'Two ASR models, no audio-capable listening tool; wording/speaker claims remain unverified.',
                 'publisher_live_fetch':'web tool returned 502; exact cached original publisher/feed remain provenance sources'}
        m.save('01_AUDIO.json',receipt)
        m.finish('01',t,'UNCLEAR','Fresh base.en source clips acquired and transcribed; semantic review required; speech remains unverified.',
                 {'silence_no_text':not silent,'old_independent_model_available':True},receipt)
    except Exception as error:
        m.finish('01',t,'UNCLEAR','Fresh stronger-model audit blocked or capped; no new verified speech claim.',
                 {'cached_audio_hash_pass':True}, {'error':repr(error),'requests':requests})

if __name__=='__main__':main()
