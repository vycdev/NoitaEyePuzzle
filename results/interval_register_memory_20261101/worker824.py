print('ENTRY824',flush=True)
import faulthandler,signal,os,sys,time,tempfile,json,copy
faulthandler.enable();signal.alarm(0)
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
os.environ.update(TMPDIR=str(HERE/'generated/tmp'),XDG_CACHE_HOME=str(HERE/'generated/cache'))
tempfile.tempdir=os.environ['TMPDIR']
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[k]='1'
import wire824 as W
import primary824 as A
import observer824 as O
from fractions import Fraction as F
mode=sys.argv[1];start=time.process_time()
def build(lib,path):
    path.mkdir(parents=True,exist_ok=False)
    rows=lib.catalogue();p,r=lib.finish(rows)
    W.save(path/'semantic.json',p);(path/'report.txt').write_text(r)
    W.save(path/'SEAL.json',W.seal(path))
def controls():
    rows=A.catalogue('controls');base,report=A.finish(rows,'controls');receipts=[]
    def check(name,p,r,status):
        got=O.consume(p,r)
        receipts.append(dict(name=name,expected=status,consumer=got,physical_rows_so_far=W.ROWS))
        W.save(HERE/'CONTROLS.json',receipts)
        if got['status']!=status:raise RuntimeError('INSTRUMENT_WEAK:'+name)
    check('baseline',base,report,'PASS')
    faults=['wrong_exclusion_endpoint','dropped_initial_register_empty','constant_called_synchronized','first_change_false_dependence',
       'wrong_run_parity','omitted_EOF_reward','reset_substituted_carry','independent_digit_factorization','truncation_renormalization',
       'forgetting_promoted_flatness','dropped_row','suppressed_discrepancy','altered_report','wrong_source_weight','invalid_tail','false_finite_B_reward']
    for fault in faults:
        rr=copy.deepcopy(rows)
        if fault=='wrong_exclusion_endpoint':
            z=next(r for r in rr if r['kind']=='U' and r['digits']==[0] and r['p']==0)
            z['labels']=[0];z['final']=0;z['counts']=[[0,1]]
        elif fault=='dropped_initial_register_empty':
            z=next(r for r in rr if r['kind']=='U' and not r['digits'] and r['p']==1);z['final']=0
        elif fault=='wrong_run_parity':
            z=next(r for r in rr if r['kind']=='U' and r['digits']==[0,0] and r['p']==0);z['counts']=[[0,2]]
        elif fault=='omitted_EOF_reward':
            z=next(r for r in rr if r['kind']=='S' and not r['word']);z['digits']=[];z['labels']=[];z['counts']=[];z['final']=z['p']
        elif fault=='reset_substituted_carry':
            for z in rr:
                if z['kind']=='S':
                    replacement=A.row('S',83,z['a'],z['word'],82)
                    for field in ('labels','counts','final'):z[field]=replacement[field]
        elif fault in ('truncation_renormalization','wrong_source_weight'):
            retained=sum((F(z['weight']) for z in rr if z['kind']=='S' and z['p']==82),F(0))
            for z in rr:
                if z['kind']=='S':z['weight']=str(F(z['weight'])/(retained if fault=='truncation_renormalization' else F(1,3)))
        elif fault=='dropped_row':rr.pop()
        elif fault=='suppressed_discrepancy':rr[0]['final']=1
        p,r=A.finish(rr,'controls')
        if fault=='constant_called_synchronized':p['summary']['statistics']['retaining_words']=0
        elif fault=='first_change_false_dependence':p['summary']['statistics']['forgetting_words']=0
        elif fault=='independent_digit_factorization':
            p['decision']['digit_factorization']=True;p['summary']['laws'][0]['beta'][0]='1/82'
        elif fault=='forgetting_promoted_flatness':p['decision']['state_forgetting_implies_flatness']=True;p['decision']['native_stationary_reward']='FLAT'
        elif fault=='invalid_tail':p['summary']['laws'][0]['reward_tail_bound']='0'
        elif fault=='false_finite_B_reward':p['summary']['laws'][0]['finite_B_contrast_sums'][2]['coefficient_sum']='999'
        if fault=='suppressed_discrepancy':p['summary']=base['summary'];p['decision']=base['decision'];r=report
        else:r=A.render(p['summary'],p['decision'])
        if fault=='altered_report':r=r.replace('REGISTER-MEMORY-824','REGISTER-MEMORY-825')
        check(fault,p,r,'FAILED_CONTROL')
    p,r=A.finish(A.catalogue('controls','rotate1'),'controls');check('legal_whole_relabelling_NO_CHANGE',p,r,'PASS')
    p,r=A.finish(rows,'controls',True);check('valid_wider_bound_NO_CHANGE',p,r,'PASS')
    return {'routes':len(receipts),'faults':len(faults),'legal_companions':2}
def compare(prefix,final=False):
    pa=HERE/'generated'/f'{prefix}_A';pb=HERE/'generated'/f'{prefix}_B'
    # B was independently built and sealed before this process opens A outcomes.
    assert W.seal(pa)==json.loads((pa/'SEAL.json').read_text())
    assert W.seal(pb)==json.loads((pb/'SEAL.json').read_text())
    equal={name:(pa/name).read_bytes()==(pb/name).read_bytes() for name in ('semantic.json','report.txt')}
    primary=json.loads((pa/'semantic.json').read_text());oracle=json.loads((pb/'semantic.json').read_text());report=(pa/'report.txt').read_text()
    con=O.consume(primary,report,oracle['rows'])
    if not all(equal.values()) or con['status']!='PASS':raise RuntimeError('INSTRUMENT_WEAK:complete_stream')
    # Cold consumer must reject retaining/forgetting reversal and false reward/flatness.
    checks=[]
    for name in ('retaining','forgetting','reward','flatness'):
        bad=copy.deepcopy(primary)
        if name=='retaining':bad['summary']['statistics']['retaining_words']=0
        elif name=='forgetting':bad['summary']['statistics']['forgetting_words']=0
        elif name=='reward':bad['summary']['laws'][0]['reference_reward'][0]='999'
        else:bad['decision']['native_stationary_reward']='FLAT';bad['decision']['state_forgetting_implies_flatness']=True
        result=O.consume(bad,A.render(bad['summary'],bad['decision']),oracle['rows'])
        checks.append({'fault':name,'consumer':result})
        if result['status']!='FAILED_CONTROL':raise RuntimeError('INSTRUMENT_WEAK:'+name)
    result={'byte_equal':equal,'bytes':sum((pa/n).stat().st_size for n in equal),'consumer':con,'cold_faults':checks,'summary':primary['summary'],'decision':primary['decision']}
    W.save(HERE/('FINAL.json' if final else 'PILOT_COMPARE.json'),result)
    if final:
        (HERE/'REPORT.txt').write_text(report)
        W.save(HERE/'BULK_MANIFEST.json',{x:W.seal(HERE/'generated'/x) for x in ('pilot_A','pilot_B','main_A','main_B')})
    return {'bytes':result['bytes'],'byte_equal':equal,'consumer':con,'cold_faults':len(checks)}
extra=None
if mode=='hold':print('READY824',flush=True);signal.pause()
elif mode=='controls':extra=controls()
elif mode in ('pilot_A','main_A'):build(A,HERE/'generated'/mode)
elif mode in ('pilot_B','main_B'):build(O,HERE/'generated'/mode)
elif mode=='pilot_compare':extra=compare('pilot')
elif mode=='main_compare':extra=compare('main',True)
else:raise ValueError(mode)
W.save(HERE/(mode.upper()+'_METRICS.json'),{'mode':mode,'utc':W.utc(),'cpu':time.process_time()-start,'physical_rows':W.ROWS,'extra':extra})
print('DONE824 '+mode+' rows='+str(W.ROWS),flush=True)
