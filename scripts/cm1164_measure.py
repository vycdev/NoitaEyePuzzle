"""Pinned raw-count copy diagnostics; no target import at module load."""
from cm1164_common import *
import numpy as np
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect','frozen_detect','getmaps','commutation','closure','merged'},globals())
defs(ROOT/'scripts/cc1071_rule.py',{'trim','incompatible','certify'},globals())
COUNT_NS=dict(globals());defs(ROOT/'scripts/tp1057_commute.py',{'count'},COUNT_NS)
def build():
    for src,dst in [('rt1065_native.cpp','independent.dylib'),('m61_core751.cpp','frozen751.dylib')]:
        subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts'/src),'-o',str(G/dst)],check=True)
def measure(ct):
    hits=independent_detect(ct);assert hits==frozen_detect(ct)
    hits=[h|dict(original_id=j) for j,h in enumerate(hits)]
    cores=certify(ct,hits,read(ROOT/'results/copy_cores_1071_20261105/CERTRULE1071.json')['selected']['rule'])
    full=commutation(hits,legacy=True);sq=COUNT_NS['count'](hits);core=COUNT_NS['count'](cores['cores'])
    assert (sq['failures'],sq['comparisons'])==tuple(commutation(hits)[k] for k in ('noncommuting','defined'))
    merge=merged(hits)
    return dict(S_full=full['noncommuting'],S_full_defined=full['defined'],S_sq=sq['failures'],S_sq_defined=sq['comparisons'],S_core=core['failures'],S_core_defined=core['comparisons'],passages=len(hits),cores=len(cores['cores']),merged_windows=len(merge['windows']),merged_conflicts=len(merge['conflicts']),closures={k:v for k,v in merge['closures'].items() if k!='words'},raw_closures={k:v for k,v in closure(hits).items() if k!='words'},offsets=sorted(set(h['d'] for h in hits)),doubles=sum(x==y for row in ct for x,y in zip(row,row[1:])),labels=len(set(sum(ct,[])))),dict(hits=hits,trim=cores,merge=merge)
def eye_import():
    # Exact public framed paths only, with a deterministic public-source fallback.
    candidates=['results/c1k1_eye_run_20261102/generated/EYE_INPUT.json','results/redteam_invariant_1065_20261105/generated/packet1065.json']
    for lane in [ROOT,*[ROOT.with_name('NoitaEyePuzzle-lane'+str(i)) for i in range(2,16)]]:
        for rel in candidates:
            p=lane/rel
            if p.is_file():
                raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==PACKET_SHA
                return json.loads(raw)['ciphertext'],dict(source=str(p),sha256=PACKET_SHA,bytes=len(raw),source_content_reads=1)
    p=ROOT/'data/derived/messages.json';raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
    x=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[x[n]['values'][1:] for n in names]
    canonical=(json.dumps(dict(ciphertext=ct),sort_keys=True,indent=2)+'\n').encode();assert hashlib.sha256(canonical).hexdigest()==PACKET_SHA
    return ct,dict(source=str(p),source_sha256=hashlib.sha256(raw).hexdigest(),sha256=PACKET_SHA,bytes=len(canonical),source_content_reads=1,framed_cache_regenerated=True)
if __name__=='__main__':build()
