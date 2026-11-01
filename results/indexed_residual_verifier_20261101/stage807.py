"""Serial prospective stages. This entry point is executed through boot754."""
from common807 import *
from domain807 import supplied,binary_units,adversarial,semantic,historical,OLD
from fixtures807 import construct
from index807 import build
from reference807 import oracle,validate
from chain807 import run_case,consume
from itertools import islice

def authenticate():
    pins=[]
    for name in ('INPUT_ALLOWLIST.json','DOMAIN_FREEZE.json','SPECIFICATION.md'):
        pins.append(digest(OLD/name))
    allow=read(OLD/'INPUT_ALLOWLIST.json');freeze=read(OLD/'DOMAIN_FREEZE.json')
    for pin in allow['files']+freeze['code_pins']+freeze['native_pins']:
        assert digest(pin['path'])==pin
    for item in freeze['scaling']:assert digest(item['input_pin']['path'])==item['input_pin']
    save(D/'INPUT_ALLOWLIST.json',dict(inherited_manifest_pins=pins,
        historical_pins=allow['files']+freeze['code_pins'],native_pins=freeze['native_pins'],
        scaling_pins=[i['input_pin'] for i in freeze['scaling']],
        discovery_only=['notes/IDEAS.md','data/research-map.json'],
        excluded=['Eye bytes','scratch','natural books','805/806','census','new source population']))
    return len(pins)+len(allow['files'])+len(freeze['code_pins'])+len(freeze['native_pins'])+len(freeze['scaling'])

def preflight():
    from controls807 import rehearse
    pins=authenticate();checkpoint('stage1_contract_proof_complete')
    result=rehearse();save(D/'CONTROLS.json',result)
    code=[digest(p) for p in sorted(D.glob('*.py'))]+[digest(D/'SPECIFICATION.md'),digest(D/'watch807.cpp')]
    save(D/'DOMAIN_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        code_pins=code,controls_pin=digest(D/'CONTROLS.json'),supplied=28,binary_evaluations=23814,
        alphabet='AB',body_lengths=list(range(6)),ordered_body_pairs=3969,settings=[[L,s] for L in (1,2,3) for s in (0,1)],
        adversarial_m=[48,192],adversarial_settings=[[24,0],[24,3]],adversarial_cases=16,
        pilot_k=[1,2],pilot_adversarial_m=48,pilot_binary_evaluations=384,margin=2,
        cpu_cap=600,proof_bound='A log A+W+n log^2 n+C+(E+sK)+N log N+Z',
        no_outcome_driven_resize=True,authenticated_pins=pins))

def check_seal():
    f=read(D/'DOMAIN_FREEZE.json')
    for pin in f['code_pins']+[f['controls_pin']]:assert digest(pin['path'])==pin
    for name,pin in zip(('INPUT_ALLOWLIST.json','DOMAIN_FREEZE.json','SPECIFICATION.md'),read(D/'INPUT_ALLOWLIST.json')['inherited_manifest_pins']):assert digest(OLD/name)==pin
    return f

def measure(unit,out,serialize=True):
    name,case,L,s=unit[:4];t=time.process_time()
    if serialize:
        cert,got,*_=run_case(case,L,s,name,out)
    else:
        cert=build(case,L,s,name);validate(case,cert)
    if len(unit)>4:historical(unit[4],cert)
    dt=time.process_time()-t
    n=list(map(len,case['bodies']));Q=sum(n[i]*n[j]-min(n[i],n[j]) for i in range(len(n)) for j in range(i+1,len(n)))
    op=cert['operations'];encoded=len((canonical(cert)+'\n').encode())
    assert op['lcp_byte_comparisons']<=3*op['index_n']
    assert op['lcp_queries']==op['K']
    assert op['provenance_pairs']<=2*(op['E']+s*op['K'])
    return cert,dict(id=name,L=L,s=s,cpu=dt,Q=Q,Z=encoded,operations=op,metrics=cert['metrics'],
                     categories=cert['categories'],label=cert['label'],semantic_sha256=sha(semantic(cert)))

def pilot():
    check_seal();rows=[]
    for u in supplied()[16:]:
        if int(u[0].split('_')[1]) in (1,2):rows.append(measure(u,G/'pilot')[1])
    for u in adversarial(True):rows.append(measure(u,G/'pilot')[1])
    t=time.process_time();tiny=[]
    for u in islice(binary_units(),384):tiny.append(measure(u,G/'pilot_binary',False)[1])
    binary_cpu=time.process_time()-t
    # Recheck actual output faults through final reporting on pilot, not only in rehearsal.
    from copy import deepcopy
    faults=[]
    for name,kind in [('k_1_s0','omission'),('equal_48_s0','boundary'),('same_body_48_s0','separator'),('k_2_s3','graph')]:
        path=G/'pilot'/(name+'.certificate.json');inp=G/'pilot'/(name+'.input.json');bad=deepcopy(read(path))
        if kind=='omission':bad['runs']=bad['runs'][:-1]
        elif kind=='boundary':bad['runs'][0][4]+=1
        elif kind=='separator':bad['runs'].append([0,2,1,0,192])
        else:bad['links'].pop()
        mutant=G/'pilot'/(name+'.fault.json');save(mutant,bad)
        got=consume(inp,digest(inp),mutant);assert got['row']['label']=='FAILED_CONTROL'
        faults.append(dict(kind=kind,label=got['row']['label']))
    # Closed conservative resource proxy: upper operations of bounded window/reference
    # path, primary candidate/graph expansion, reverse writes and context extension.
    # Pilot rate extrapolation plus a fixed 60CPU delivery allocation, all doubled.
    def work(case,L,s):
        lens=list(map(len,case['bodies']));P=sum(lens);T=L+s
        Q=sum(lens[i]*lens[j]-min(lens[i],lens[j]) for i in range(len(lens)) for j in range(i+1,len(lens)))
        return (P+len(lens))**2+Q*(T+2)+P*(len(case['plan'])+1)
    pilot_units=[u for u in supplied()[16:] if int(u[0].split('_')[1]) in (1,2)]+list(adversarial(True))
    pilot_work=sum(work(u[1],u[2],u[3]) for u in pilot_units)
    full_work=sum(work(u[1],u[2],u[3]) for u in supplied()+list(adversarial()))
    rate=sum(r['cpu'] for r in rows)/max(1,pilot_work)
    # All two-body tiny inputs have <=10 positions and no writes. Include full
    # primary+oracle and independent oracle rebuild, with factor2 at the end.
    binary_forecast=binary_cpu*(23814/384)*2
    full_forecast=rate*full_work*2
    cold=read(G/'cold_0.watch.json')['cpu_seconds']
    used=sum(read(p)['cpu_seconds'] for p in G.glob('*.watch.json'))+time.process_time()
    forecast=2*(binary_forecast+full_forecast+60+cold*3)
    result=dict(rows=rows,binary_pilot=384,binary_cpu=binary_cpu,rate_cpu_per_work=rate,
                full_work=full_work,pilot_work=pilot_work,full_forecast=full_forecast,
                binary_forecast=binary_forecast,cold_cpu=cold,prior_plus_pilot_cpu=used,
                factor2_remaining_forecast=forecast,total_forecast=used+forecast,faults=faults,
                pass_budget=used+forecast<600,pass_detection=True,
                rule='INSTRUMENT_WEAK/PILOT_TOO_SLOW if detection or budget fails; frozen sizes never shrink')
    save(D/'PILOT.json',result);assert result['pass_budget'],'PILOT_TOO_SLOW'

def main_stage():
    check_seal();assert read(D/'PILOT.json')['pass_budget'];rows=[];table=[]
    for u in supplied()+list(adversarial()):
        cert,row=measure(u,G/'main');rows.append(row)
        if len(u)>4:table.append(dict(id=u[0],label=cert['label'],**cert['metrics']))
    text=render(table);(G/'main/TABLE.md').write_text(text);assert parse(text)==table
    save(D/'MAIN.json',dict(rows=rows,supplied=28,adversarial=16,metadata_complete=26,incomplete=2,table_sha256=sha(table)))
    t=time.process_time();h=hashlib.sha256();count=0;totals=dict(K=0,E=0,C=0)
    for u in binary_units():
        cert,row=measure(u,G/'binary',False);h.update((u[0]+row['semantic_sha256']).encode());count+=1
        for k in totals:totals[k]+=row['operations'][k]
    assert count==23814
    save(D/'BINARY.json',dict(evaluations=count,semantic_stream_sha256=h.hexdigest(),totals=totals,cpu=time.process_time()-t,analytic='(1+2+4+8+16+32)^2*3*2'))

def empty_rebuild():
    check_seal();out=G/'empty_rebuild';assert not out.exists(),'rebuild directory must start empty'
    out.mkdir();rows=[];table=[]
    for u in supplied()+list(adversarial()):
        name,case,L,s=u[:4];t=time.process_time();truth=oracle(case,L,s)
        cert=read(G/'main'/(name+'.certificate.json'))
        assert canonical(semantic(cert))==canonical(semantic(truth)),name
        # Distinct literal windows, reverse-write provenance and BFS, without index calls.
        core=semantic(truth);save(out/(name+'.semantic.json'),core)
        rows.append(dict(id=name,semantic_sha256=sha(core),cpu=time.process_time()-t,reference_operations=truth['reference_operations']))
        if len(u)>4:
            st=passing();st['complete']=not truth['reference_operations']['missing_provenance']
            table.append(dict(id=name,label=finalizer(st),**truth['metrics']))
    text=render(table);(out/'TABLE.md').write_text(text)
    assert text==(G/'main/TABLE.md').read_text() and parse(text)==table
    t=time.process_time();h=hashlib.sha256();count=0
    for name,case,L,s in binary_units():
        truth=oracle(case,L,s);h.update((name+sha(semantic(truth))).encode());count+=1
    binary=read(D/'BINARY.json');assert count==binary['evaluations'] and h.hexdigest()==binary['semantic_stream_sha256']
    save(D/'REBUILD.json',dict(rows=rows,supplied_agreements=28,adversarial_agreements=16,binary_agreements=count,
        binary_semantic_sha256=h.hexdigest(),binary_cpu=time.process_time()-t,table_byte_identical=True,
        distinct_literal_enumeration='T-windows',distinct_graph='BFS',new_index_invocations=0))

if __name__=='__main__':
    setup();used=arm_budget();stage=sys.argv[1];checkpoint(stage+'_before')
    if stage=='cold':print('COLD_START_READY',flush=True)
    elif stage=='preflight':preflight()
    elif stage=='pilot':pilot()
    elif stage=='main':main_stage()
    elif stage=='rebuild':empty_rebuild()
    else:raise ValueError(stage)
    checkpoint(stage+'_after')
