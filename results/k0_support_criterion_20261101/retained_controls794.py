print('794_RETAINED_CONTROLS_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common794 import *
import criterion794 as C
import pipeline794 as P
from controls794 import STATE
from validator794 import validate
from observer794 import observe
from frameio794 import retained_frames

def run(outdir=None):
    outdir=D if outdir is None else Path(outdir)
    checkpoint('stage0_retained_controls_before')
    rows=[];jobs=[]
    for x,meta in retained_frames():
        a,row,f,text,parsed=P.chain(canonical(x),STATE)
        validate(a,row,parsed)
        failed=row['letters'][meta['failed_letter']]
        assert not failed['possible'] and failed['certificate']=='FIXED_READ_PREIMAGE'
        for letter,tape in enumerate(meta['completed_letter_pairs']):
            C.replay(a,tape)
            p=observe(a['S'],tape)
            assert p['inverse'][a['read'][letter]] not in a['read']
            jobs.append(dict(kind='replay',id=a['id']+'_completed_'+str(letter),S=a['S'],read=a['read'],letter=letter,tape=tape))
        # Replay a legal eight-step identity tape, which MUST remain rejected at
        # the obstructed letter; the historical cap is not used as a proof.
        tape=[(a['WF']+a['WN'])[:2]]*8
        _,U=C.replay(a,tape)
        assert U[failed['preimage']]==failed['target']
        jobs.append(dict(kind='replay',id=a['id']+'_obstructed',S=a['S'],read=a['read'],letter=failed['letter'],tape=tape))
        rows.append(dict(input=a,meta=meta,row=row,final=f,parsed=parsed))
    path=outdir/'generated/retained_controls';path.mkdir(parents=True,exist_ok=True)
    write(path/'native_input.json',jobs)
    node(D/'native794.cjs',[path/'native_input.json',path/'native_output.json'])
    got=read(path/'native_output.json')
    for q,z in zip(jobs,got,strict=True):
        phys=observe(q['S'],q['tape'])
        assert phys['action']==z['U']
        expected=not q['id'].endswith('_obstructed')
        assert z['accepted']==expected
    write(outdir/'RETAINED_CONTROLS.json',dict(status='PASS',frames=rows,native_tapes=len(jobs),
       actual_failed_letters=[v['meta']['failed_letter'] for v in rows],
       historical_plaintext_ciphertext_or_answer_files_opened=False,
       prefix_projection_stops_at_keys_K0=True))
    checkpoint('stage0_retained_controls_complete',frames=len(rows),native_tapes=len(jobs))
if __name__=='__main__':
    try:run(Path(sys.argv[1]) if len(sys.argv)>1 else None)
    except BaseException as e:
        write(D/'FAILED_CONTROL.json',dict(stage='stage0_retained',error=repr(e)))
        raise
