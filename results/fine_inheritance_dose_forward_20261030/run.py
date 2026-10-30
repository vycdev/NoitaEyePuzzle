import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[v]='1'
import pathlib,json,sys,time,datetime,subprocess,hashlib,math,random,itertools,copy
import oracle,physical,report
P=pathlib.Path(__file__).resolve().parent;G=P/'generated'; START=1793352259

def ck(stage,**kw):
    with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'monotonic':time.monotonic(),**kw})+'\n')
def save(name,x): (P/name).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def jobs(start,n):
    nexts=[start+(r-start)%9 for r in range(9)];out=[]
    for i in range(n):
        r=(i//2)%3 if i%2==0 else 3+(i//2)%6;out.append(nexts[r]);nexts[r]+=9
    return out
def budget():
    left=START+9600-time.time()
    if left<=0:raise TimeoutError('20-minute delivery reserve reached')
    return left
def generate(tag,ids):
    budget();d=G/tag;d.mkdir();(d/'jobs.json').write_text(json.dumps(ids));env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(G/'factory'),EDIT_NAMESPACE='271000000',TMPDIR=str(G),XDG_CACHE_HOME=str(G))
    subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'generate.cjs'),str(d/'jobs.json'),str(d/'packets.jsonl')],env=env,check=True,timeout=budget())
    return [json.loads(x) for x in (d/'packets.jsonl').open()]
def run_packets(bs):
    rows=[]
    for b in bs:
        budget();oracle.check_block(b);oracle.source_check(b,json.loads((G/'books.json').read_text()))
        for c in b['carriers']:
            physical.physical(c)
            if c['dose']!=0:rows.append(oracle.row(b,c))
    return rows
def fixture_rows(k=32,plus=0,minus=0):
    rows=[]
    for i in range(k):
        a=i>=plus and i<plus+minus;b=i<plus
        for q,val in [(40,a),(100,b)]:
            h={x:True for x in oracle.FLOORS};h['passages']=val
            rows.append({'trial':i,'family':'K0','dose':q,'hits':h})
    return json.loads(json.dumps(rows))
def gate(controls_status,power_status,runtime_status):
    if controls_status!='PASS':return 'FAILED_CONTROL'
    if power_status!='PASS':return 'UNPOWERED'
    if runtime_status!='PASS':return 'BUDGET_STOP'
    return 'READY'

def gate_writer(controls_status,power_status,runtime_status):
    result={'verdict':gate(controls_status,power_status,runtime_status),'controls':controls_status,'power':power_status,'runtime':runtime_status}
    return json.dumps(result,sort_keys=True,indent=2)+'\n',f"# Gate\n\nVerdict: {result['verdict']}\n"

def controls():
    ck('before_controls'); assertions={}
    def check(name,observed,expected):
        assert observed==expected,(name,observed,expected);assertions[name]={'observed':observed,'expected':expected}
    check('zero_s2',oracle.lag([[1,1],[1,1]])['S2'],0)
    check('undefined_e8',oracle.lag([[1,1],[1,1]])['E8'],None)
    for k in (2,9,32,64):
        a=[0]+[1]*66;b=[0]+[2]*66;b[k+1]=1
        check('lag_'+str(k),oracle.lag([a,b])['lag_counts'][k-1],1)
    check('literal_union',oracle.coverage([list(b'xabcde'),list(b'yabcdz')],3),{'covered':8,'denominator':12,'rate':2/3})
    order=oracle.mask_order(624900000,0,60);check('truncated_order_length',len(order),35);check('truncated_order_permutation',sorted(order),list(range(25,60)))
    check('truncated_budgets',[len(set(order[:q*35//100])) for q in (40,60,70,80,90,100)],[14,21,24,28,31,35])
    h=dict.fromkeys(oracle.FLOORS,True);h['closures']=None;check('unknown',oracle.joint(h),None);h['passages']=False;check('false_overrides_unknown',oracle.joint(h),False)
    h=dict.fromkeys(oracle.FLOORS,True);h['max_offsets']=False;check('offset_only',[oracle.joint(h),oracle.joint(h,tuple(oracle.FLOORS))],[True,False]);check('offset_only_corners',[oracle.corner(h,70,6/144,8/144,oracle.FIVE),oracle.corner(h,70,6/144,8/144,tuple(oracle.FLOORS))],[True,False])
    check('zero_discordance',report.test([(True,True)]*32)['p'],1.0);check('five_positive',report.test([(False,True)]*5)['p'],.03125)
    for n,pl,mi,want in [(32,5,0,'ENDPOINT_JOINT_RESTORATION'),(32,0,0,'RESTORATION_UNRESOLVED'),(0,0,0,'MISSING_MAIN'),(31,5,0,'MISSING_MAIN')]:
        d,md=report.decision_writer(fixture_rows(n,pl,mi));check('writer_'+str((n,pl,mi)),d['verdict'],want);assert want in md
    empty=report.render([],32);check('empty_rebuild',empty,report.render(json.loads('[]'),32));check('empty_main_json',json.loads(empty[0])['verdict'],'MISSING_MAIN');check('empty_main_markdown','MISSING_MAIN' in empty[1],True);check('narrative_empty_status','MISSING_MAIN' in report.narrative(json.loads(empty[0])),True)
    for states,want in [(('FAIL','PASS','PASS'),'FAILED_CONTROL'),(('PASS','FAIL','PASS'),'UNPOWERED'),(('PASS','PASS','FAIL'),'BUDGET_STOP'),(('PASS','PASS','PASS'),'READY')]:
        check('gate_'+want,gate(*states),want);gate_json,gate_md=gate_writer(*states);check('serialized_gate_'+want,json.loads(gate_json)['verdict'],want);assert want in gate_md
    try:report.core(fixture_rows(1)+fixture_rows(1));duplicated=False
    except ValueError:duplicated=True
    check('duplicate_group_rejected',duplicated,True)
    # Three overlapping maps; one transposition creates exactly two violations
    # in each of the six oriented triangles.
    def passage(i,j,arrows):return {'i':i,'j':j,'start':0,'end':3,'other_start':0,'other_end':3,'length':3,'offset':0,'arrows':arrows}
    identity=[[0,0],[1,1],[2,2]];swap=[[0,1],[1,0],[2,2]]
    tri=oracle.graph([[0,1,2]]*3,[passage(0,1,identity),passage(1,2,identity),passage(0,2,swap)])
    check('triangle_conflicts',tri['graph']['triangle_failures'],12);check('triangle_support',tri['graph']['triangle_agreements'],0)
    check('graph_closure_cap',oracle.graph([[0,1,2]]*3,[passage(0,1,identity),passage(1,2,identity),passage(0,2,identity)],cap=0)['hits']['closures'],None)
    check('zero_opportunities',oracle.lag([[0,1],[2,1]])['bins'][0]['rate'],None)
    # Coincident donor tokens do not turn selection into measured agreement.
    nat=list(range(60));ind=nat[:25]+[x+100 for x in nat[25:]];ind[25]=nat[25]
    for q in (40,60,70,80,90,100):
        chosen=set(order[:q*35//100]);mixed=[nat[j] if j in chosen else ind[j] for j in range(60)]
        check('fixed_prefix_'+str(q),mixed[:25],nat[:25]);check('selected_budget_'+str(q),len(chosen),q*35//100)
        check('coincident_agreement_'+str(q),sum(mixed[j]==nat[j] for j in range(25,60)),len(chosen)+int(25 not in chosen))
    prior=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/k0_source_order_equivalence_v2_20261030/generated/main/raw.jsonl')
    old=[json.loads(x) for x in prior.open()];t=old[0]['trial'];b=generate('control_569',[t])[0];exp={x['arm']:x for x in old if x['trial']==t}
    oracle.check_block(b);oracle.source_check(b,json.loads((G/'books.json').read_text()))
    check('independent_source_positions',sum(len(x)-25 for x in b['indep']),sum(len(x)-25 for x in b['nat']))
    for arm,q in [('INDEP',0),('NAT',100)]:
        c=next(c for c in b['carriers'] if c['dose']==q and c['family']=='K0');check(arm+'_plaintext',c['pt']==exp[arm]['pt'],True);check(arm+'_ciphertext',c['S']==exp[arm]['S'],True);check(arm+'_key',c['key']==exp[arm]['key'],True)
    for c in b['carriers']:physical.physical(c)
    mutant=copy.deepcopy(b);mutant['orders'][0][0],mutant['orders'][0][-1]=mutant['orders'][0][-1],mutant['orders'][0][0]
    try:oracle.check_block(mutant);caught=False
    except AssertionError:caught=True
    check('mask_mutant',caught,True)
    mutant=copy.deepcopy(b);mutant['nat'],mutant['indep']=mutant['indep'],mutant['nat']
    try:oracle.check_block(mutant);caught=False
    except AssertionError:caught=True
    check('endpoint_swap_mutant',caught,True)
    # Historical 592 physical endpoint pair with pre-existing low/high five-floor decisions.
    archive=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/inheritance_dose_curve_20261030/generated/main/packets.jsonl')
    oldrows=json.loads(pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/inheritance_dose_curve_20261030/ROWS.json').read_text())
    by={}
    for r in oldrows:
        if r['family']=='K0' and r['dose'] in (0,4):by.setdefault(r['trial'],{})[r['dose']]=r
    tid=next(t for t,v in by.items() if set(v)=={0,4} and v[0]['joint'] is False and v[4]['joint'] is True)
    packet=next(json.loads(s) for s in archive.open() if json.loads(s)['trial']==tid)
    for q in (0,100):
        c=next(c for c in packet['carriers'] if c['family']=='K0' and c['dose']==(0 if q==0 else 4));physical.physical(c);r=oracle.row(packet,c);check('historical_592_joint_'+str(q),r['joint'],bool(q));check('historical_592_hits_'+str(q),r['hits'],by[tid][0 if q==0 else 4]['hits'])
    physical_rows=[oracle.row(b,c) for c in b['carriers'] if c['dose']!=0]
    check('physical_packet_row_count',len(physical_rows),12)
    packet_json,packet_md=report.render(physical_rows,required=1)
    check('physical_packet_writer_n',json.loads(packet_json)['n'],1)
    check('physical_packet_writer_markdown','MISSING_MAIN' in packet_md,False)
    fixture=[]
    for i in range(32):
        for source0 in physical_rows:
            r=copy.deepcopy(source0);q=r['dose'];r.update(trial=i,language='en' if i%2==0 else 'fi')
            if r['family']=='K0' and q in (40,100):
                source=by[tid][0 if q==40 or i>=5 else 4];r['hits']=source['hits'];r['joint']=oracle.joint(r['hits']);r['six_joint']=oracle.joint(r['hits'],tuple(oracle.FLOORS))
            fixture.append(r)
    partial=json.loads(json.dumps(fixture[:-1]));partial_json,partial_md=report.render(partial);check('partial_main_json',json.loads(partial_json)['verdict'],'MISSING_MAIN');check('partial_main_markdown','MISSING_MAIN' in partial_md,True)
    report_start=time.monotonic();full_json,full_md=report.render(fixture);full_report_seconds=time.monotonic()-report_start;full=json.loads(full_json);check('physical_endpoint_fixture_verdict',full['verdict'],'ENDPOINT_JOINT_RESTORATION');check('physical_endpoint_fixture_p',full['primary']['p'],.03125);assert 'ENDPOINT_JOINT_RESTORATION' in full_md
    save('CONTROLS.json',{'status':'PASS','checks':assertions,'historical_569_trial':t,'historical_592_trial':tid,'physical_569_carriers':14,'historical_592_endpoint_physical_carriers':2,'full_report_seconds':full_report_seconds,'fixture':'32 paired report blocks from physical 592 low/high rows; five discordant'})
    ck('controls_complete',historical_592_trial=tid)

def power():
    ck('before_power');n=32
    def prob(plus,minus):
        total=0
        for a in range(33):
            for b in range(33-a):
                if report.test([(False,True)]*a+[(True,False)]*b)['p']<=.05:
                    total+=math.factorial(n)/math.factorial(a)/math.factorial(b)/math.factorial(n-a-b)*plus**a*minus**b*(1-plus-minus)**(n-a-b)
        return total
    exact=prob(.25,0);null=prob(.2,.2);rng=random.Random(624900001);N=10000;counts=[]
    for pp,pm in ((.25,0),(.2,.2)):
        wins=0
        for _ in range(N):
            rows=[]
            for i in range(n):
                x=rng.random();a=x>=pp and x<pp+pm;b=x<pp
                for q,val in ((40,a),(100,b)):
                    h=dict.fromkeys(oracle.FLOORS,True);h['passages']=val
                    rows.append({'trial':i,'family':'K0','dose':q,'hits':h})
            d,md=report.decision_writer(json.loads(json.dumps(rows)));assert d['verdict'] in md;wins+=d['verdict']=='ENDPOINT_JOINT_RESTORATION'
        counts.append(wins)
    def check(k,p):return abs(k/N-p)<=4*math.sqrt(p*(1-p)/N)+1/N
    passed=exact>=.8 and counts[0]/N>=.8 and null<=.05 and check(counts[0],exact) and check(counts[1],null)
    save('POWER.json',{'status':'PASS' if passed else 'UNPOWERED','n_simulations_each':N,'alternative_exact':exact,'alternative_wins':counts[0],'null_exact':null,'null_wins':counts[1],'acceptance':'four exact-standard-errors plus 1/N; exact null <= .05; no nominal point cutoff for simulated size'})
    ck('power_complete',passed=passed);return passed

def sample(tag,ids):
    start=time.monotonic();packets=generate(tag,ids);rows=run_packets(packets);(G/tag/'rows.json').write_text(json.dumps(rows,sort_keys=True,allow_nan=False));j,m=report.render(rows,len(ids));(G/tag/'tables.json').write_text(j);(G/tag/'tables.md').write_text(m);return packets,rows,time.monotonic()-start

def pilot():
    assert json.loads((P/'CONTROLS.json').read_text())['status']=='PASS' and json.loads((P/'POWER.json').read_text())['status']=='PASS'
    ck('before_pilot');_,rows,elapsed=sample('pilot',jobs(624000000,8));forecast=2*(elapsed*5+2*json.loads((P/'CONTROLS.json').read_text())['full_report_seconds'])+1200
    remaining=10800-(time.time()-START);target=5400-(time.time()-START)
    passed=forecast<=remaining and forecast<=target
    gate_json,gate_md=gate_writer('PASS','PASS','PASS' if passed else 'FAIL');(P/'GATE.json').write_text(gate_json);(P/'GATE.md').write_text(gate_md)
    save('PILOT_GATE.json',{'status':'PASS' if passed else 'BUDGET_STOP','excluded_blocks':8,'full_pipeline_seconds':elapsed,'twice_32_main_and_8_regeneration_plus_reserve':forecast,'remaining_hard_seconds':remaining,'remaining_target_seconds':target})
    ck('pilot_complete',passed=passed,seconds=elapsed);return passed

def main():
    assert json.loads((P/'PILOT_GATE.json').read_text())['status']=='PASS'
    ck('before_main');packets,rows,elapsed=sample('main',jobs(624100000,32));(P/'ROWS.json').write_text(json.dumps(rows,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n');j,m=report.render(rows);(P/'TABLES.json').write_text(j);(P/'TABLES.md').write_text(m);(G/'main/report.md').write_text(report.narrative(json.loads(j)))
    ck('main_complete',seconds=elapsed);return packets,rows

def rebuild():
    ck('before_rebuild');original=[json.loads(x) for x in (G/'main/packets.jsonl').open()];ids=[x['trial'] for x in original[:8]];p,r,elapsed=sample('rebuild',ids);by={b['trial']:b for b in original}
    assert all(x==by[x['trial']] for x in p)
    allrows=json.loads((P/'ROWS.json').read_text());idx={(x['trial'],x['family'],x['dose']):x for x in allrows};assert all(x==idx[x['trial'],x['family'],x['dose']] for x in r)
    j,m=report.render(allrows);assert j==(P/'TABLES.json').read_text() and m==(P/'TABLES.md').read_text()
    rebuilt_report=report.narrative(json.loads(j));assert rebuilt_report==(G/'main/report.md').read_text();(P.parent.parent/'notes/FINE_INHERITANCE_DOSE_FORWARD_20261030.md').write_text(rebuilt_report)
    save('REBUILD.json',{'status':'PASS','regenerated_blocks':len(ids),'balanced_languages':{lang:sum(b['language']==lang for b in p) for lang in ('en','fi')},'packet_and_rows_equal':True,'full_json_and_markdown_equal':True,'complete_report_equal':True,'seconds':elapsed})
    ck('rebuild_complete',seconds=elapsed)

if __name__=='__main__':
    command=sys.argv[1]
    if command=='controls':controls()
    elif command=='power':power()
    elif command=='pilot':pilot()
    elif command=='main':main()
    elif command=='rebuild':rebuild()
