from common662 import *
from graph662 import measure
from certify662 import certify
import numpy as np

def summarize(rows):
    table={}
    for arm in sorted({r['id'] for r in rows}):
        for lang in ('pooled','en','fi'):
            for rep in ('pooled',0,1,2,3):
                rr=[r for r in rows if r['id']==arm and (lang=='pooled' or r['language']==lang) and (rep=='pooled' or r['replica']==rep)]
                if not rr:continue
                table[f'{arm}/{lang}/{rep}']={k:np.quantile([r[k] for r in rr],[0,.25,.5,.75,1]).tolist() for k in ('U','lower','upper','packing_lower')}
                table[f'{arm}/{lang}/{rep}'].update(n=len(rr),exact=sum(r['exact'] for r in rr),maxU=max(r['U'] for r in rr),maxOCTupper=max(r['upper'] for r in rr))
    return table

def main():
    packets=[json.loads(s) for s in (G/'reference.jsonl').open()];rows=[]
    stage_start=datetime.datetime.fromisoformat('2026-10-30T10:45:35.233249+00:00').timestamp();stage_end=stage_start+2400
    stream=(G/'reference_rows.jsonl').open('w')
    for i,q in enumerate(packets):
        assert time.time()<stage_end,'stage2 time limit'
        r=measure(q['S'],min(2,max(.01,stage_end-time.time()-2)));certify(q['S'],r)
        r.update({k:q[k] for k in ('id','trial','replica','language','book')});rows.append(r);stream.write(json.dumps(r)+'\n');stream.flush()
        if q['id']=='DICE24':assert r['U']<=11 and r['upper']<=11,('READING_WRONG',q['trial'],r)
        if q['id']=='R_BATCH_SUM':assert r['U']==0 and r['lower']==r['upper']==0
        if (i+1)%20==0:print(json.dumps(dict(done=i+1,total=len(packets),exact=sum(x['exact'] for x in rows),seconds=time.time()-stage_start)),flush=True)
    stream.close()
    save(P/'REFERENCE_TABLE.json',summarize(rows))
    save(P/'REFERENCE_STATUS.json',dict(status='PASS',groups=len(rows),exact=sum(r['exact'] for r in rows),unresolved=sum(not r['exact'] for r in rows),remaining_stage_seconds=stage_end-time.time(),certificates_checked=len(rows)))
    seal('REFERENCE_SEAL.json',[P/'REFERENCE_TABLE.json',P/'REFERENCE_STATUS.json',G/'reference_rows.jsonl',P/'graph662.py',P/'certify662.py',P/'PROTOCOL.json'])
    clock('stage2_checkpoint')
if __name__=='__main__':main()
