print('PROJECTION830_WORKER_ENTRY',flush=True)
import faulthandler,signal,os,sys
faulthandler.enable(); signal.alarm(0)
from pathlib import Path
BASE=Path(__file__).resolve().parent; sys.path.insert(0,str(BASE)); GEN=BASE/'generated'
for key in ('TMPDIR','TMP','TEMP'): os.environ[key]=str(GEN/'tmp')
os.environ['XDG_CACHE_HOME']=str(GEN/'cache')
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'): os.environ[key]='1'
import json,time,hashlib,copy,resource
from fractions import Fraction as F
from recipes import core,boundaries,words,reverse,fs
from algorithms import path_law,matrix_law
from consumer import consume

ROWS=0; WORK=0
def canonical(x): return json.dumps(x,sort_keys=True,separators=(',',':'))+'\n'
def write(p,x): p.write_text(canonical(x))
def pin(p): return dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def verdict(m,law):
    # Producer implementation, separate from the consumer's semantic calculation.
    P=[list(map(F,row)) for row in m['P']]; rho=list(map(F,m['rho'])); pi=list(map(F,m['pi'])); n=len(P); t=m['theta']
    def invariant(q):
        v=[F(0)]*n
        for i,row in enumerate(P):
            for j,x in enumerate(row): v[j]+=q[i]*x
        return v==q
    stationary=invariant(rho); pi_valid=invariant(pi)
    flow=[[rho[i]*P[i][j] for j in range(n)] for i in range(n)]
    balance=flow==[list(row) for row in zip(*flow)]
    generalized=[rho[t[i]] for i in range(n)]==rho and all(flow[i][j]==flow[t[j]][t[i]] for i in range(n) for j in range(n))
    if m['kind']=='state':
        edge_even=False; theta_even=all(not rho[i] or m['g'][t[i]]==m['g'][i] for i in range(n))
    else:
        edge_even=all(not flow[i][j] or m['e'][i][j]==m['e'][j][i] for i in range(n) for j in range(n))
        theta_even=all(not flow[i][j] or m['e'][i][j]==m['e'][t[j]][t[i]] for i in range(n) for j in range(n))
    bad=[dict(word=w,p=law[w],reverse_p=law[reverse(w)]) for w in words() if w in law and law[w]!=law[reverse(w)]]
    return dict(stationary=stationary,pi_valid=pi_valid,detailed_balance=balance,
                state_contract=stationary and balance and m['kind']=='state',edge_even=edge_even,
                edge_contract=stationary and balance and edge_even,generalized_balance=generalized,theta_even=theta_even,
                pair_symmetric=all(law[w]==law[reverse(w)] for w in ('00','01','10','11')),
                ordinary_symmetric=not bad,zero_words=sum(F(p)==0 for p in law.values()),witnesses=bad)
def total(objects,vs):
    return dict(schema=830,complete=True,models=len(objects),rows=sum(len(x['law']) for x in objects),
                state_contracts=sum(v['state_contract'] for v in vs.values()),edge_contracts=sum(v['edge_contract'] for v in vs.values()),
                asymmetric_models=sum(not v['ordinary_symmetric'] for v in vs.values()),zero_words=sum(v['zero_words'] for v in vs.values()),
                scope='EXACT_FINITE_CORROBORATION_ONLY')

def emit(root,objects,vs=None,report_fault=False):
    root=Path(root); root.mkdir(parents=True,exist_ok=False)
    vs=vs if vs is not None else {x['model']['id']:verdict(x['model'],x['law']) for x in objects}
    top=total(objects,vs); write(root/'OBJECT.json',dict(schema=830,objects=objects)); write(root/'DECISION.json',dict(verdicts=vs,total=top))
    lines=['# Step830 exact finite path report','```text']
    for item in objects:
        m=item['model']; mid=m['id']; lines.append('MODEL\t'+mid+'\t'+canonical(m).strip())
        for w in words():
            if w in item['law']: lines.append('WORD\t'+mid+'\t'+w+'\t'+item['law'][w])
        lines.append('VERDICT\t'+mid+'\t'+canonical(vs[mid]).strip())
    lines+=['TOTAL\t'+canonical(top).strip(),'```']
    if report_fault:
        target=next(i for i,line in enumerate(lines) if line.startswith('WORD\t') and '\t~\t' in line)
        lines[target]=lines[target].rsplit('\t',1)[0]+'\t1/2'
    (root/'REPORT.md').write_text('\n'.join(lines)+'\n')
    write(root/'SEAL.json',{name:pin(root/name) for name in ('OBJECT.json','DECISION.json','REPORT.md')})
    return root

def build(root,models,algorithm,cap=4):
    global ROWS,WORK
    objects=[]
    for m in models:
        law,work=(path_law if algorithm=='A' else matrix_law)(m,cap)
        ROWS+=len(law); WORK+=work; objects.append(dict(model=m,law=law))
        write(GEN/('heartbeat_'+os.environ.get('PROJECTION830_LABEL','worker')+'.json'),dict(cpu=time.process_time(),rows=ROWS))
    root=emit(root,objects); return root,objects

def fault(root,label,item,field=None,cap=False,report=False,oracle=None):
    global ROWS
    item=copy.deepcopy(item); m=item['model']; law=item['law']
    if label=='omit_zero': assert law['1']=='0/1'; del law['1']
    if label=='changed_probability': law['~']='1/2'
    vs={m['id']:verdict(m,law)}
    if field:
        for k,v in field.items(): vs[m['id']][k]=v
    ROWS+=len(law)
    dest=emit(root/label,[item],vs,report_fault=report)
    try:
        consume(dest,[m],oracle=oracle)
    except (AssertionError,KeyError,ValueError) as error:
        trace=json.loads((dest/'CONSUMER_TRACE.json').read_bytes())
        assert trace[:2]==['FINAL_CONSUMER_ENTERED','ACTUAL_REPORT_PARSED'],'CONTROL_DID_NOT_REACH_FINAL_CONSUMER'
        return dict(label=label,status='DETECTED',reason=str(error),trace=trace,seals=json.loads((dest/'SEAL.json').read_bytes()),rows=len(law))
    raise AssertionError('MISSED_CONTROL_'+label)

def rename(m):
    x=copy.deepcopy(m); n=len(m['P']); p=list(reversed(range(n))); inv={old:new for new,old in enumerate(p)}
    x['id']+='_renamed'; x['P']=[[m['P'][i][j] for j in p] for i in p]
    for key in ('rho','pi'): x[key]=[m[key][i] for i in p]
    x['theta']=[inv[m['theta'][i]] for i in p]
    if m['kind']=='state': x['g']=[m['g'][i] for i in p]
    else: x['e']=[[m['e'][i][j] for j in p] for i in p]
    return x

def controls(root):
    root=Path(root); root.mkdir(exist_ok=False); models=list(boundaries())
    a,items=build(root/'base_A',models,'A'); consume(a,models)
    b,_=build(root/'base_B',models,'B'); consume(b,models,oracle=a)
    indexed={x['model']['id']:x for x in items}; records=[]
    # Wrong supplied stationary weights are an actual physical initial-law mutation.
    wrong=next(m for m in core() if m['id']=='C2_110_01')
    wrong['id']='wrong_stationary'; wrong['rho']=wrong['pi']=['1/2','1/2']
    wr,wi=build(root/'wrong_stationary_physical',[wrong],'A')
    records.append(fault(root,'wrong_stationary',wi[0],dict(stationary=True,pi_valid=True,detailed_balance=True,state_contract=True)))
    records.append(fault(root,'drop_detailed_balance',indexed['R6_directed'],dict(state_contract=True)))
    records.append(fault(root,'edge_as_even',indexed['R3_edge'],dict(edge_even=True,edge_contract=True,state_contract=True)))
    records.append(fault(root,'omit_zero',indexed['R2_reset_hidden']))
    records.append(fault(root,'pair_promoted',indexed['R6_directed'],dict(ordinary_symmetric=True,witnesses=[])))
    records.append(fault(root,'changed_probability',indexed['R1_reset']))
    records.append(fault(root,'changed_report',indexed['R1_reset'],report=True))
    records.append(fault(root,'suppressed_discrepancy',indexed['R3_edge'],dict(witnesses=[])))
    caproot,capitems=build(root/'cap_physical',[models[0]],'A',cap=3)
    records.append(fault(root,'cap_as_exact',capitems[0]))
    companions=[]
    for label,m,original,rev in (
        ('naming',rename(models[5]),indexed['R6_directed'],False),
        ('edge_transpose',copy.deepcopy(models[2]),indexed['R3_edge'],True),
        ('theta_reader',copy.deepcopy(models[4]),indexed['R5_odd'],True)):
        if label=='edge_transpose': m['id']+='_transpose'; m['e']=[list(r) for r in zip(*m['e'])]
        if label=='theta_reader': m['id']+='_theta'; m['g']=[m['g'][i] for i in m['theta']]
        dest,one=build(root/label,[m],'B'); consume(dest,[m])
        expected={w:original['law'][reverse(w) if rev else w] for w in words()}
        assert one[0]['law']==expected,label
        companions.append(dict(label=label,status='NO_CHANGE_AFTER_DECLARED_TRANSFORM',null_sensitivity_credit=0))
    write(BASE/'CONTROLS.json',dict(status='PASS',faults=records,companions=companions,boundary_verdicts={m['id']:verdict(m,indexed[m['id']]['law']) for m in models},physical_rows=ROWS,work_units=WORK,route='physical -> full path probabilities -> assumptions/verdict -> object/decision/report -> parser -> independent consumer -> optional oracle'))

def pilot_claims(root):
    root=Path(root); root.mkdir(exist_ok=False)
    models=[m for m in boundaries() if m['id'] in ('R1_reset','R6_directed')]
    a,items=build(root/'alternative_A',models,'A'); consume(a,models)
    b,_=build(root/'alternative_B',models,'B'); consume(b,models,oracle=a)
    records=[fault(root,'false_reset_claim',items[0],dict(ordinary_symmetric=True,witnesses=[])),
             fault(root,'false_pair_to_path_claim',items[1],dict(ordinary_symmetric=True,witnesses=[]))]
    write(BASE/'PILOT_CLAIMS.json',dict(status='PASS',claims=records,physical_rows=ROWS,work_units=WORK,meaning='exact algebraic false-claim sensitivity; not statistical family power'))

def main():
    mode=sys.argv[1]
    if mode=='waitsignal':
        def finish(sig,frame): raise SystemExit(23)
        signal.signal(signal.SIGTERM,finish); signal.signal(signal.SIGINT,finish)
        Path(sys.argv[2]).write_text('ready\n'); signal.pause(); return
    resource.setrlimit(resource.RLIMIT_CPU,(180,181))
    started=time.process_time()
    if mode=='controls': controls(sys.argv[2])
    elif mode=='claims': pilot_claims(sys.argv[2])
    elif mode=='catalogue':
        models=list(core()); root,_=build(sys.argv[3],models,sys.argv[2]); consume(root,models)
        assert len(models)==380 and ROWS==11780,'FROZEN_DOMAIN_COUNT'
    else: raise ValueError(mode)
    stats=dict(mode=mode,cpu=time.process_time()-started,physical_rows=ROWS,work_units=WORK)
    write(Path(sys.argv[-1])/'WORK.json',stats); print(canonical(stats),flush=True)
if __name__=='__main__': main()
