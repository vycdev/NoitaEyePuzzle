print('OCCUPANCY_ENTRY',flush=True)
import os,sys,signal,faulthandler
faulthandler.enable(); signal.alarm(0)
from pathlib import Path
ROOT=Path(__file__).resolve().parent
os.environ.update(TMPDIR=str(ROOT/'generated/tmp'),XDG_CACHE_HOME=str(ROOT/'generated/cache'))
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'): os.environ[key]='1'
sys.path.insert(0,str(ROOT))
import time,json,copy,hashlib
from common import M,specs,js,dump,summarize,render,manifest
from primary import construct
from secondary import build
from consumer import consume

def pipeline(out,engine='A',fault='',small=False,core=False,stage='COMPLETE',empty=False):
    out.mkdir(parents=True,exist_ok=False)
    rows=[]
    for s in ([] if empty else specs(core=core,small=small)):
        t=dict(s,z=(s['z']+1)%s['n']) if fault=='wrong_target' else s
        r=(construct if engine=='A' else build)(t,fault)
        r['spec']=s; rows.append(r)
    if fault=='reverse_quantifier':
        for r in rows:
            if r['status']=='AVOID': r['status']='FORCED'; r['bound']=1
    if fault=='omit_live':
        for r in rows:
            if r['status']=='EMPTY_INFINITE': r['status']='FORCED'; r['bound']=1
    if fault=='wrong_reset':
        for r in rows: r['reset_reachable']=not r['reset_reachable']
    if fault=='offbyone':
        for r in rows:
            if r['bound'] is not None: r['bound']+=1
    if fault=='missing_unreachable': rows=[r for r in rows if r['reset_reachable']]
    if fault=='missing_dead': rows=[r for r in rows if r['status']!='EMPTY_INFINITE']
    if fault=='missing_zero': rows=[r for r in rows if r['edges']]
    if fault=='missing_empty': rows=[r for r in rows if r['finite_tag']!='NO_NONEMPTY']
    if fault=='missing_nochange':
        # The empty graph is a genuine unchanged row under BOTH full physical faults.
        rows=[r for r in rows if r['spec']['id']!='T/3/CY/0/0/0/0']
    if fault=='conjugacy':
        for r in rows:
            n=r['spec']['n']; m=len(r['grammar']); f=lambda u:(n-1-u//m)*m+u%m
            r['covariance']=dict(mapping=list(reversed(range(n))),wire_current=f(r['spec']['p']*m+r['spec']['q']),wire_reset=f(0),wire_target=n-1-r['spec']['z'],edges=[[f(u),a,n-1-y,f(v)] for u,a,y,v in r['edges']])
    summary=summarize(rows); decision='INCOMPLETE' if stage=='CAPPED' else 'EXACT'
    if fault=='alter_decision': decision='FORCED_ALL'
    if fault=='cap_exact': decision='EXACT'
    report=render(rows,summary,decision,stage)
    if fault=='alter_report':
        bad=dict(summary,rows=summary['rows']+1); report=report.replace('Summary: '+js(summary),'Summary: '+js(bad),1)
    (out/'OBJECT.jsonl').write_text(''.join(js(r)+'\n' for r in rows))
    dump(out/'SUMMARY.json',summary); dump(out/'DECISION.json',dict(stage=stage,decision=decision))
    (out/'REPORT.md').write_text(report)
    result=consume(report,out,core=core,small=small,empty=empty)
    dump(out/'SEAL.json',manifest(out))
    return result

def controls(out):
    out.mkdir(parents=True,exist_ok=False); receipts=[]
    faults=('reverse_quantifier','omit_live','wrong_target','wrong_reset','shift_output','drop_self','offbyone','missing_unreachable','missing_dead','missing_zero','missing_empty','missing_nochange','alter_report','alter_decision','cap_exact')
    for f in faults:
        result=pipeline(out/f,fault=f,small=True,stage='CAPPED' if f=='cap_exact' else 'COMPLETE')
        receipts.append(dict(name=f,expected_accept=False,**result))
    for f in ('baseline','conjugacy','legal_cap','legal_empty'):
        result=pipeline(out/f,fault=f,small=True,stage='CAPPED' if f=='legal_cap' else 'COMPLETE',empty=f=='legal_empty')
        receipts.append(dict(name=f,expected_accept=True,**result))
    okay=all(r['accepted']==r['expected_accept'] for r in receipts)
    dump(out/'CONTROLS.json',dict(pass_all=okay,routes=receipts))
    if not okay: raise RuntimeError('FAILED_REQUIRED_CONTROL')

mode=sys.argv[1]; out=Path(sys.argv[2])
if mode=='probe':
    signal.signal(signal.SIGTERM,lambda *_:sys.exit(130)); print('PROBE_READY',flush=True); signal.pause()
elif mode=='controls': controls(out)
elif mode in ('catalogue','mutant'):
    engine=sys.argv[3]; fault=sys.argv[4] if len(sys.argv)>4 else ''
    result=pipeline(out,engine,fault,core=mode=='mutant')
    if mode=='catalogue' and not result['accepted']: raise RuntimeError('FAILED_SEMANTIC_AUDIT')
    if mode=='mutant':
        expected={'shift_output':8000,'drop0':7200}[fault]
        if result['accepted'] or result['parsed_rows']!=8100 or result['audited_rows']!=8100 or result['physical_mismatch_rows']!=expected: raise RuntimeError('FAILED_FULL_MUTANT_EXPECTATION')
else: raise ValueError(mode)
dump(out/'METER.json',M.v)
print(js(dict(mode=mode,meter=M.v)),flush=True)
