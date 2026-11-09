"""Hard-stop at an offset leaf; no plaintext search can run in this adapter."""
from jc1215_common import *
from jc1215_supervisor import run
def main():
    clock('root_only_build')
    src=(ROOT/'scripts/jc1215_root.cpp').read_text().replace('"jc1215_fast.h"','"jc1215_fast_root_only.h"')
    a=src.index(' bool exact(Dom d,Answer& out){');b=src.index(' bool offsetsDFS(',a)
    src=src[:a]+' bool exact(Dom d,Answer& out){exactEntries++;return false;}\n'+src[b:]
    src=src.replace('a.status==1?"SAT":a.status==0?"UNSAT":"CAPPED"','a.status==3?"ROOT_SURVIVES":a.status==0?"ROOT_REJECTED":"CAPPED"')
    fast=(ROOT/'scripts/jc1215_fast.h').read_text().replace('auto a=fastTrial();if(a.status==1)', 'auto a=fastTrial();if(exactEntries){a.status=3;return a;}if(a.status==1)')
    (ROOT/'scripts/jc1215_root_only.cpp').write_text(src);(ROOT/'scripts/jc1215_fast_root_only.h').write_text(fast)
    engine=(ROOT/'scripts/jc1215_engine.py').read_text().replace("G/'root' if instrument", "G/'root_only' if instrument")
    (ROOT/'scripts/jc1215_root_only_engine.py').write_text(engine)
    m=run(['/usr/bin/clang++','-O3','-std=c++17','scripts/jc1215_root_only.cpp','-o',str(G/'root_only')],120,'build_root_only');assert m['reason']=='EXIT',(G/'logs/build_root_only.log').read_text()
    from jc1215_root_only_engine import call
    from jc1215_models import rankperm
    base=read(G/'answers/CONTRAST_M1_BEATTY17_0.json');cfg=base['config'];k=base['key'];ct=base['ciphertext'];sig=base['sigma']
    good=dict(config=cfg,ct=ct,supplied=k,sigma=sig);o=call(good,10,'ROOT_ONLY_CONTROL_LEGAL',True);assert o['status']=='ROOT_SURVIVES' and o['branches']==0 and o['max_cell_depth']==0
    legal_sites={rankperm(cfg['base_name'],k['period']*k['rank'])[(k['multiplier']*pow(a+1,k['power'],83)+k['shift'])%83] for a in range(27)}
    bad=[row.copy() for row in ct];bad[0][0]=sig[next(x for x in range(83) if x not in legal_sites)]
    o=call(good|dict(ct=bad),10,'ROOT_ONLY_CONTROL_BOS_FAULT',True);assert o['status']=='ROOT_REJECTED' and o['branches']==0 and o['exact_entries']==0
    dump('ROOT_ONLY_ADAPTER1215',dict(utc=utc(),status='PASS',sources=[pin(ROOT/f'scripts/{n}') for n in ['jc1215_root_only.cpp','jc1215_fast_root_only.h','jc1215_root_only_engine.py']],binary=pin(G/'root_only'),legal_supplied_key_root_survives=True,independent_BOS_image_fault_rejected=True,plaintext_branches=0,scope='Same frozen necessary prefilter, Hall checks and body-offset search. Stop at first feasible offset leaf; exact plaintext DFS is replaced by a counter only. ROOT_SURVIVES is not full-model SAT.'))
    checkpoint('root-only observational adapter and physical admission controls')
if __name__=='__main__':main()
