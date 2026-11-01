print('STEP835_WORKER_FIRST_STATEMENT',flush=True)
import faulthandler;faulthandler.enable()
import signal;signal.alarm(0)
import os,sys,time,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
os.environ.update(TMPDIR=str(ROOT/'generated/tmp'),XDG_CACHE_HOME=str(ROOT/'generated/cache'),UV_THREADPOOL_SIZE='1')
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:os.environ[k]='1'
sys.path.insert(0,str(ROOT))
from model import build,seal,write_seal,canonical,work_bound
from consumer import consume

def checked(out,obj,mini=False,named=False,fault=None):
    seal(out,obj,fault)
    try:result=consume(out,mini,named)
    except Exception as e:result=dict(accepted=False,error=type(e).__name__+': '+str(e),parser='full report first')
    (out/'CONSUMER.json').write_text(canonical(result));write_seal(out)
    return result

def main():
    cmd=sys.argv[1]
    if cmd=='idle':
        def stop(s,f):print('OWN_CHILD_SIGINT_COLLECTIBLE',flush=True);raise SystemExit(130)
        signal.signal(signal.SIGINT,stop);print('OWN_CHILD_READY',flush=True);signal.pause();return
    out=Path(sys.argv[2]);require_new=not out.exists()
    if not require_new:raise RuntimeError('empty storage required')
    if cmd=='controls':
        out.mkdir();receipts=[];labels=rows=0
        physical=['omit_input_reversal','omit_output_reversal','forward_reset','read_after','virtual_boundary','suppress_discrepancy']
        interface=['fitted_rename_literal','omit_initial_cost','wrong_boundary']
        integrity=['omit_pair','omit_nochange','omit_zero','change_report','cap_exact','wrong_inverse','false_decision','truncated_report']
        for name,engine,named,fault,expected in [('lawful_A','A',False,None,True),('lawful_B','B',False,None,True),('legal_whole_rule_naming_and_suffix','A',True,None,True)]+[(f,'A',False,f,False) for f in physical+interface+integrity]:
            obj=build(engine,True,named,fault);res=checked(out/name,obj,True,named,fault)
            w=work_bound(True,named);labels+=w['labels'];rows+=w['physical_rows']
            receipts.append(dict(name=name,expected_accept=expected,consumer=res,
                                 route='physical transduction -> inverse/copy/header/boundary -> full report -> parser -> final consumer',
                                 classification='legal_no_sensitivity_credit' if expected else 'physical' if name in physical else 'theorem_interface' if name in interface else 'integrity'))
            if res['accepted']!=expected:
                (out/'CONTROLS.json').write_text(canonical(dict(pass_all=False,receipts=receipts,labels_bound=labels,physical_rows_bound=rows)))
                raise RuntimeError('FAILED_CONTROL '+name)
        final=dict(pass_all=True,receipts=receipts,labels_bound=labels,physical_rows_bound=rows)
        assert labels<=150000 and rows<=2000
        (out/'CONTROLS.json').write_text(canonical(final));print(canonical(dict(controls=len(receipts),labels_bound=labels,physical_rows_bound=rows)))
    elif cmd in ['A','B']:
        obj=build(cmd);res=checked(out,obj)
        if not res['accepted']:raise RuntimeError('CONSUMER_REJECTED '+str(res))
        print(canonical(dict(engine=cmd,consumer=res,bound=work_bound())))
    else:raise ValueError(cmd)

if __name__=='__main__':main()
