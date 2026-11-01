print('ENTRY823',flush=True)
import faulthandler,signal,sys,os,time,json,copy,tempfile
faulthandler.enable();signal.alarm(0)
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
os.environ['TMPDIR']=str(HERE/'generated/tmp');os.environ['XDG_CACHE_HOME']=str(HERE/'generated/cache')
tempfile.tempdir=os.environ['TMPDIR']
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[k]='1'
import common823 as C
import primary823 as A
import independent823 as B
from fractions import Fraction as F
start=time.process_time();mode=sys.argv[1]
def write_metrics(extra=None):
    C.save(HERE/(mode.upper()+'_METRICS.json'),{'utc':C.utc(),'cpu':time.process_time()-start,'states':C.states,'mode':mode,'extra':extra})
def controls():
    rows=A.catalogue();base,report=A.finish(rows);results=[]
    def check(name,p,r,want):
        got=B.consume(p,r)
        results.append({'name':name,'expected':want,'consumer':got,'report_sha256':__import__('hashlib').sha256(r.encode()).hexdigest()})
        C.save(HERE/'CONTROLS.json',results)
        if got['status']!=want:raise RuntimeError('INSTRUMENT_WEAK:'+name)
    check('baseline',base,report,'PASS')
    # Every fault traverses the real A finish -> B saved-report parser/consumer.
    for name in ['wrong_q_EOF_weight','renormalized_truncation','omitted_empty','leading_zero','randomized_reset','carry_replaced_reset','cap_mislabeled_exact','suppressed_discrepancy']:
        rr=copy.deepcopy(rows)
        if name=='wrong_q_EOF_weight':
            for v in rr:v['mass']=str(F(1,(v['a']+1)**len(v['word'])))
        elif name=='renormalized_truncation':
            for v in rr:v['mass']=str(F(v['mass'])/(1-C.tail(v['a'],8 if v['a']==2 else 5)[0]))
        elif name=='omitted_empty':rr.pop(0)
        elif name=='leading_zero':
            v=next(v for v in rr if len(v['digits'])>1 and v['digits'][0]==0);v['digits'].pop(0)
        elif name=='randomized_reset':
            v=rr[0];v['previous']=0;v['labels']=[d+1 for d in v['digits']];v['counts']=[v['labels'].count(j) for j in range(83)]
        elif name=='carry_replaced_reset':rr[0]['carry2']=rr[0]['labels']*2
        elif name=='cap_mislabeled_exact':rr[0]['complete']=False
        elif name=='suppressed_discrepancy':rr[0]['counts'][55]=0
        p,r=A.finish(rr)
        if name=='suppressed_discrepancy':p['summary']=base['summary'];p['decision']=base['decision'];r=report
        check(name,p,r,'FAILED_CONTROL')
    for name in ['upper_boundary','digit_uniform_promoted_label_uniform','ratio_of_expectations_confusion','missing_count_row','missing_mass_row','negative_tail','invalid_tail','altered_estimate','altered_report']:
        p,r=A.finish(copy.deepcopy(rows))
        if name=='upper_boundary':p['ancillary']['digits']=[81,0]
        elif name=='digit_uniform_promoted_label_uniform':p['decision']['micro'][0]['reset_aggregate']='FLAT'
        elif name=='ratio_of_expectations_confusion':p['summary'][0]['rho_intervals']=[[x,x] for x in p['summary'][0]['body_share_partial']]
        elif name=='missing_count_row':p['summary'][0]['counts'].pop()
        elif name=='missing_mass_row':p['summary'].pop()
        elif name=='negative_tail':p['summary'][0]['omitted_length_bound']='-1'
        elif name=='invalid_tail':p['summary'][0]['omitted_mass']='0'
        elif name=='altered_estimate':p['summary'][0]['rho_intervals'][55]=['0','0']
        elif name=='altered_report':r=r.replace('LABEL 2 55 ','LABEL 2 54 ',1)
        if name not in ('altered_report','missing_count_row','missing_mass_row'):
            r=A.render(p['summary'],p['decision'])
        check(name,p,r,'FAILED_CONTROL')
    p,r=A.finish(A.catalogue('rotate7'));check('legal_relabelling_NO_CHANGE',p,r,'PASS')
    p,r=A.finish(rows,True);check('valid_wide_intervals_NO_CHANGE',p,r,'PASS')
    return {'faults':17,'legal_companions':2,'baseline':1,'routes':len(results)}
def build(which,out):
    lib=A if which=='A' else B
    out=Path(out);out.mkdir(parents=True,exist_ok=False)
    rows=lib.catalogue();p,r=lib.finish(rows)
    C.save(out/'semantic.json',p);(out/'report.txt').write_text(r)
    C.save(out/'native_first.json',[lib.native(a) for a in (27,30)])
    C.save(out/'SEAL.json',C.seal(out))
    return p,r,json.loads((out/'native_first.json').read_text())
def verify_toy():
    # Unary q2 stopped law, independent reward exactly n+1: sum is 2 by series.
    finite_mass=sum((F(1,2**(n+1)) for n in range(5)),F(0))
    finite_reward=sum((F(n+1,2**(n+1)) for n in range(5)),F(0))
    R,T=C.tail(1,4)
    assert 1-finite_mass==R==F(1,32) and 2-finite_reward==T==F(7,32)
    return {'law':'unary geometric q2; toy reward n+1','depth':4,'omitted_mass':str(R),'omitted_reward':str(T),'independent_total_reward':'2'}
if mode=='hold':
    print('READY823',flush=True);signal.pause()
elif mode=='controls':
    result=controls();write_metrics(result)
elif mode=='pilot':
    t=time.process_time();p,r,native=build('A',HERE/'generated/pilot_A')
    assert B.consume(p,r)['status']=='PASS'
    other=[B.native(a) for a in (27,30)];assert native==other
    bad=copy.deepcopy(p);bad['decision']['micro'][0]['reset_aggregate']='FLAT'
    assert B.consume(bad,A.render(bad['summary'],bad['decision']))['status']=='FAILED_CONTROL'
    toy=verify_toy();elapsed=time.process_time()-t
    # Pilot includes full A source path + B consumer + two complete native trees
    # in both arithmetic expressions. Main cold A+B+consumer cost <=2 pilots
    # by counted operations; double that forecast, plus comparison and delivery.
    C.save(HERE/'PILOT.json',{'status':'PASS','false_flatness_detected':True,'toy':toy,'cpu':elapsed,
        'remaining_factor2_cpu_forecast':4*elapsed+120,'state_envelope_total':95000,
        'gate':'supervisor must add all prior inclusive CPU and30 preparation allowance; <600 required'})
    write_metrics()
elif mode in ('A','B'):
    build(mode,HERE/('generated/production_'+mode));write_metrics()
elif mode=='compare':
    da=HERE/'generated/production_A';db=HERE/'generated/production_B'
    # Both complete semantic/report outputs were sealed before opening either.
    equal={name:(da/name).read_bytes()==(db/name).read_bytes() for name in ('semantic.json','report.txt','native_first.json')}
    p=json.loads((da/'semantic.json').read_text());r=(da/'report.txt').read_text();con=B.consume(p,r)
    assert all(equal.values()) and con['status']=='PASS'
    native=json.loads((da/'native_first.json').read_text())
    assert all(x['certificate']=='CERTIFIED' for x in native)
    compact={'decision':p['decision'],'summary':p['summary'],'native_first':native,'comparison':equal,'consumer':con,'toy':verify_toy()}
    C.save(HERE/'FINAL.json',compact)
    (HERE/'REPORT.txt').write_text(r)
    C.save(HERE/'BULK_MANIFEST.json',{'A':C.seal(da),'B':C.seal(db),'pilot':C.seal(HERE/'generated/pilot_A'),
        'regenerate':'absolute python -I -S -B unchanged boot754.py runner823.py controls; pilot; A; B; compare in empty generated subdirectories'})
    write_metrics({'byte_equal':equal,'consumer':con})
else:raise ValueError(mode)
