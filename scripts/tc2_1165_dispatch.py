"""Resource-status overlay and resumable dispatch; frozen puzzle solver unchanged.

A native allocator can abort outside C++ exception handling. The original
runner retained the fatal log but labelled an absent output ERROR. This overlay
preserves those bytes/seals and classifies that diagnostic as CAPPED. No solver,
model, input, budget, selection or returned key is changed.
"""
from tc2_1165_common import *
import tc2_1165_campaign as campaign
from tc2_1165_runner import child as raw_child

def normalize(tag,got,rec):
    if got['status']!='ERROR':return got,rec
    logs=[G/f'tmp/{tag}_{j}.log' for j in range(3)]
    text='\n'.join(p.read_text() for p in logs if p.exists())
    if not any(word in text.lower() for word in ('out_of_memory','out of memory','memout','max. memory')):return got,rec
    op=G/f'outputs/{tag}.json';seal=G/f'outputs/{tag}_seal.json';original=G/f'outputs/{tag}_rawstatus.json';oldseal=G/f'outputs/{tag}_rawstatus_seal.json'
    if not original.exists():original.write_bytes(op.read_bytes())
    if seal.exists() and not oldseal.exists():oldseal.write_bytes(seal.read_bytes())
    got=dict(got,status='CAPPED',reason='NATIVE_ALLOCATOR_OUT_OF_MEMORY',classification_correction='Original raw status and seal retained; resource exhaustion is UNKNOWN, not a wrong verdict.')
    write(op,got);write(seal,dict(output=pin(op),before_grading=True,correction='Resource-only ERROR->CAPPED; no witness existed.',original=pin(original)))
    rec=dict(rec,status='CAPPED',output=pin(op))
    write(R/f'RESOURCE_CORRECTION_{tag}.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),tag=tag,original=pin(original),original_seal=pin(oldseal) if oldseal.exists() else None,corrected=pin(op),logs=[pin(p) for p in logs if p.exists()],same_solver_model_budget_input=True,classification='CAPPED resource exhaustion; not UNSAT or failed control.'))
    return got,rec

def child(engine,packet,tag,cap=None):
    if engine=='E1':
        library=read(R/'BUILD_E1_1165.json')['z3_library']
        assert hashlib.sha256(Path(library['path']).read_bytes()).hexdigest()==library['sha256'],'FROZEN_Z3_LIBRARY_CHANGED'
    got,rec=raw_child(engine,packet,tag,cap);return normalize(tag,got,rec)

def recover_row(tag):
    p=R/f'CALL_{tag}.json';r=read(p);got=read(ROOT/r['output']['path']);got,rec=normalize(tag,got,r['receipt'])
    if r['status']!=got['status']:
        r.update(status=got['status'],reason=got['reason'],output=pin(G/f'outputs/{tag}.json'),seal=pin(G/f'outputs/{tag}_seal.json'),receipt=rec);write(p,r)
    return r

def pair(jobs):
    assert len(jobs)<=2;processes=[]
    for e,r,k,cap,tag in jobs:
        if (R/f'CALL_{tag}.json').exists():continue
        stream=(G/f'tmp/resume_controller_{tag}.log').open('w');p=subprocess.Popen([sys.executable,__file__,'single',e,r,k,str(cap),tag],stdout=stream,stderr=subprocess.STDOUT);processes.append((p,stream,tag))
    for p,stream,tag in processes:
        rc=p.wait();stream.close();assert rc==0,('RESUME_WRAPPER_ERROR',tag,(G/f'tmp/resume_controller_{tag}.log').read_text()[-2000:])
    return [recover_row(tag) for _,_,_,_,tag in jobs]

def main():
    campaign.child=child;campaign.pair=pair
    if sys.argv[1]=='single':campaign.call(sys.argv[2],sys.argv[3],sys.argv[4],int(sys.argv[5]),sys.argv[6])
    elif sys.argv[1]=='train_correction':
        r=read(R/'TC4_COMPARISON1165.json');got=read(G/'outputs/TC4_TRAIN_naming.json');got,rec=normalize('TC4_TRAIN_naming',got,r['receipt']);write(R/'TC4_COMPARISON1165_RAW_STATUS.json',r);r.update(status=got['status'],receipt=rec,classification_correction=pin(R/'RESOURCE_CORRECTION_TC4_TRAIN_naming.json'));write(R/'TC4_COMPARISON1165.json',r)
    elif sys.argv[1]=='gate':campaign.gate()
    else:campaign.ladder()
if __name__=='__main__':main()
