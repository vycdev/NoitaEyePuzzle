"""Synthetic-only restricted Aki-domain encoder; fixed-reset-start variant."""
from __future__ import annotations
import hashlib, importlib.util, json, time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
HERE=Path(__file__).resolve()
OUT=ROOT/'results/aki_restricted_encoder_controls_v2'
AKI_PATH=ROOT/'scripts/aki_25cell_source_screen.py'
HELPER_PATH=ROOT/'scripts/aki_substitution_calibration_v3.py'
AKI_SHA='cb791c618fc17bc35a1134bfdfac26b8cbe84d2b2529dbebb33d8ddf614fe7c5'
HELPER_SHA='532ac85c06582cfdf6dc63fe549da4de7517170736c504abbf865ee98ce7ef62'
LENGTHS=(115,115,114,114,114,114,114,114)
PHASES=(0,1,2,0,1,2,0,1)
DOMAIN=tuple(range(83)); WIDTH=64; CAP=60
ALPHABET='ABCDEFGHIKLMNOPQRSTUVWXYZ'

def sha(b): return hashlib.sha256(b).hexdigest()
def load(path,digest,name):
    if sha(path.read_bytes())!=digest: raise RuntimeError('pinned source changed')
    sp=importlib.util.spec_from_file_location(name,path); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m

def encode(text,key,phase,aki,deadline):
    inv={c:i for i,c in enumerate(key)}
    beam={tuple(range(25)):()}; tested=0
    for i,char in enumerate(text):
        if time.monotonic()>=deadline: raise TimeoutError
        want=inv[char]; tap=18 if (i+phase)%3==1 else 2; out={}
        for state,path in beam.items():
            for val in DOMAIN:
                a,b,c=aki.digits_of_value(val)
                nxt=aki.apply_by_permutation(aki.apply_by_permutation(aki.apply_by_permutation(state,a),b),c)
                tested+=1
                if nxt[tap]==want and nxt not in out: out[nxt]=path+(val,)
            if time.monotonic()>=deadline: raise TimeoutError
        if not out: raise RuntimeError(f'no transition at event {i}')
        beam=dict(sorted(out.items(),key=lambda z:(z[1][-1],z[0]))[:WIDTH])
    vals=list(next(iter(beam.values())))
    tape,taps=aki.simulate(tuple(range(25)),vals,phase)
    return vals,list(tape),tested

def main():
    if __import__('sys').argv[1:]==['freeze']:
        OUT.mkdir(parents=True,exist_ok=False)
        marker={'status':'STARTED','driver_sha256':sha(HERE.read_bytes()),'aki_sha256':AKI_SHA,'helper_sha256':HELPER_SHA,
          'domain':list(DOMAIN),'body_lengths':list(LENGTHS),'phases':list(PHASES),'beam_width':WIDTH,'cap_seconds':CAP,
          'key':'identity alphabet-to-position mapping','plaintext':'each body is a rotation of the fixed 25-symbol alphabet by its tap phase, repeated/truncated to its frozen length','scope':'Synthetic feasibility only; no public corpus or actual input.'}
        (OUT/'STARTED.json').write_text(json.dumps(marker,indent=2)+'\n',encoding='utf-8'); print('FROZEN'); return
    marker=json.loads((OUT/'STARTED.json').read_text(encoding='utf-8'))
    if marker['status']!='STARTED' or marker['driver_sha256']!=sha(HERE.read_bytes()): raise RuntimeError('marker/source mismatch')
    aki=load(AKI_PATH,marker['aki_sha256'],'aki'); load(HELPER_PATH,marker['helper_sha256'],'helper')
    deadline=time.monotonic()+CAP; key=tuple(ALPHABET); values=[]; tapes=[]; plains=[]; counts=[]
    try:
        for n,p in zip(LENGTHS,PHASES):
            start=p%len(ALPHABET); base=ALPHABET[start:]+ALPHABET[:start]
            plain=(base*((n+24)//25))[:n]
            vals,tape,tested=encode(plain,key,p,aki,deadline)
            assert all(0<=v<=82 for v in vals)
            assert ''.join(key[x] for x in tape)==plain
            direct,_=aki.simulate(tuple(range(25)),vals,p); assert list(direct)==tape
            plains.append(plain); values.append(vals); tapes.append(tape); counts.append(tested)
    except TimeoutError:
        result={'status':'UNKNOWN_TIME_CAP','completed_bodies':len(values)}
        (OUT/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8'); print(json.dumps(result)); return
    labels=sorted({x for t in tapes for x in t})
    result={'status':'PASS_RESTRICTED_DOMAIN_SYNTHETIC','domain':[min(map(min,values)),max(map(max,values))],
      'body_lengths':list(LENGTHS),'phases':list(PHASES),'event_count':sum(LENGTHS),'alphabet':ALPHABET,'key':list(key),
      'plaintexts':plains,'values':values,'tapes':[list(x) for x in tapes],'distinct_output_labels':len(labels),'labels':labels,
      'all25used':len(labels)==25,'literal_replay':'PASS','transitions_tested':counts}
    (OUT/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:result[k] for k in ('status','domain','event_count','distinct_output_labels','all25used','transitions_tested')}),flush=True)
if __name__=='__main__': main()
