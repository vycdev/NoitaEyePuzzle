print('803_TASK_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import os,sys,signal,time,json,hashlib,resource,itertools,collections,datetime
from pathlib import Path
D=Path(__file__).resolve().parent;G=D/'generated'
sys.path.insert(0,str(D))
for key in ('TMPDIR','TMP','TEMP'):os.environ[key]=str(G/'tmp')
os.environ['XDG_CACHE_HOME']=str(G/'cache')
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[key]='1'
signal.alarm(0)
from observer803 import *
from engine803 import *
from verify803 import validate_observation,validate_pair,parse_render,exhaustive,graph as independent_graph,two_body_closures

def write(path,obj):path.write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
def cpu():
    a=resource.getrusage(resource.RUSAGE_SELF);b=resource.getrusage(resource.RUSAGE_CHILDREN)
    return a.ru_utime+a.ru_stime+b.ru_utime+b.ru_stime
def clock(stage):
    row=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),inclusive_cpu_seconds=cpu())
    with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
    print(json.dumps(row),flush=True)
    start=datetime.datetime.fromisoformat('2026-11-01T06:29:53+00:00')
    assert (datetime.datetime.now(datetime.timezone.utc)-start).total_seconds()<10800
def roundtrip(payload,path,kind='pair'):
    write(path.with_suffix('.json'),payload)
    saved=json.loads(path.with_suffix('.json').read_text());text=render(saved);path.with_suffix('.md').write_text(text)
    parsed=parse_render(path.with_suffix('.md').read_text())
    assert saved==parsed
    if kind=='pair':validate_pair(parsed)
    else:validate_counter(parsed)
    return parsed
def reject(fn):
    try:fn()
    except (AssertionError,KeyError,ValueError,TypeError):return True
    raise AssertionError('fault was not rejected')
def scalar(g):return [sum(map(len,g['components'])),len(g['components']),len(g['unions'])]
def common_prefix(a,b):return next((p for p,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))

def controls(out):
    out.mkdir(parents=True,exist_ok=False)
    fixtures=[]
    toy=[[[0,1,0,1,0],[1,0,1,0,1]],[[0,1,0,1,0],[1,0,1,2,1]]]
    known=roundtrip(pair_payload(toy,SCALED),out/'scaled')
    assert known['decision']['accepted']
    assert [s['observation']['raw_count'] for s in known['sides']]==[3,4]
    assert [s['observation']['raw_closure']['value'] for s in known['sides']]==[0,1]
    assert len(known['sides'][0]['observation']['G']['edges'])==11
    assert sorted(map(len,known['sides'][0]['observation']['G']['components']))==[4,6]
    fixtures.append('known_scaled_same_full_G_raw3_4_closure0_1')
    assert mapping(*[toy[1][0],toy[1][1],0,0,5]) is None
    fixtures.append('nonbijective_merged_union')
    a=list(range(21))+[0,1,2];b=[x+41 for x in a]
    cases=[('native_exact24_rich3',[a,b],True),('native_len23',[list(range(20))+[0,1,2],[x+41 for x in list(range(20))+[0,1,2]]],False),('native_rich2',[list(range(22))+[0,1],[x+41 for x in list(range(22))+[0,1]]],False)]
    literal=[x if 3<=x<=8 else x+41 for x in a]
    cases.extend([('literal_exact_quarter',[a,literal],True),('literal_above_quarter',[a,[x if 3<=x<=9 else x+41 for x in a]],False)])
    forward=b.copy();forward[23]=80
    inverse=b.copy();inverse[23]=b[21]
    cases.extend([('forward_conflict',[a,forward],False),('inverse_conflict',[a,inverse],False)])
    cutb=b.copy();cutb[:4]=a[:4];cases.append(('prefix_cuts',[a,cutb],False))
    for name,bodies,expected in cases:
        row=observe_row(bodies);validate_observation(bodies,NATIVE,row)
        assert any(w['d']==0 for w in row['raw'])==expected,(name,row)
        if name=='prefix_cuts':assert row['G']['cuts']==[0,4]
        h=guarded_H(bodies,row['G']);assert reconstruct_H(h,NATIVE)==row['raw']
        roundtrip(pair_payload([bodies,bodies]),out/name)
        fixtures.append(name)
    # Same scalars under simultaneous position reflection; exact named graph differs.
    changing=[[[0,1,0,1,0],[2,3,2,3,4]],[[0,1,0,1,0],[4,3,2,3,2]]]
    z=roundtrip(pair_payload(changing,SCALED),out/'same_scalars_changed_G')
    gg=[s['observation']['G'] for s in z['sides']]
    assert scalar(gg[0])==scalar(gg[1]) and gg[0]!=gg[1] and not z['decision']['accepted']
    planted=roundtrip(pair_payload([toy[0],changing[0]],SCALED),out/'graph_change_rejected')
    assert not planted['decision']['accepted'] and not planted['decision']['same_full_G']
    fixtures.extend(['same_scalars_changed_full_G','planted_graph_changing_pair'])
    relabel=[[(x+17)%83 for x in b] for b in toy[1]]
    z=roundtrip(pair_payload([toy[1],relabel],SCALED),out/'global_relabel')
    assert z['decision']['same_full_G'] and not z['decision']['accepted']
    fixtures.append('global_relabelling_not_new_equality_pattern')
    for s in known['sides']:
        obs=s['observation'];assert reconstruct_H(guarded_H(s['bodies'],obs['G']),SCALED)==obs['raw']
    # Deliberate removal of guards falsely allows extensions; real H uses original domains.
    w=[dict(i=0,j=1,d=0,s=0,e=3),dict(i=0,j=1,d=0,s=3,e=6)]
    assert len(full_graph([[0]*6,[1]*6],w)['unions'])==2
    w[1]['s']=2;assert len(full_graph([[0]*6,[1]*6],w)['unions'])==1
    fixtures.append('positive_overlap_vs_touching')
    # The ACTUAL 69 walk graph is counted, finalized, serialized, rendered, parsed, validated now.
    algebra=[dict(i=0,j=1,d=0,s=0,e=10) for _ in range(12)]+[dict(i=2,j=3,d=0,s=0,e=10) for _ in range(3)]
    assert two_body_closures(algebra)==69
    counter=[]
    for name,args,expected in [('exact',{},dict(value=69,status='EXACT')),('capped',dict(stop=69),dict(value=69,status='AT_LEAST')),('unknown',dict(node_limit=0),dict(value=0,status='UNKNOWN'))]:
        q=roundtrip(finalize_counter(algebra,**args),out/('actual69_'+name),'counter');assert q['result']==expected
        assert q['threshold69']==(name!='unknown');counter.append(q['result'])
    bad=finalize_counter(algebra,stop=69);bad['result']['status']='EXACT';reject(lambda:validate_counter(bad))
    bad=finalize_counter(algebra,node_limit=0);bad['threshold69']=True;reject(lambda:validate_counter(bad))
    bad=finalize_counter(algebra);bad['independent_information_claim']=True;reject(lambda:validate_counter(bad))
    bad=json.loads(json.dumps(known));bad['sides'][1]['observation']['G']=dict(R=10,J=2,M=3)
    reject(lambda:validate_pair(bad))
    bad=json.loads(json.dumps(known));bad['sides'][1]['observation']['raw'][1]['e']+=1
    reject(lambda:validate_pair(bad))
    fixtures.extend(['actual69_EXACT_AT_LEAST_UNKNOWN_complete_chain','cap_as_exact_rejected','unknown_as_exact_rejected','multiplicity_as_independent_information_rejected','scalar_hash_substitution_rejected','mapping_boundary_mutation_rejected'])
    return dict(status='PASS',fixtures=fixtures,fixture_count=len(fixtures),counter69=counter,expected_counts_checked=True,complete_before_pilot=True)

def pilot(out):
    assert json.loads((D/'CONTROLS.json').read_text())['status']=='PASS'
    out.mkdir(parents=True,exist_ok=False);start=cpu()
    # Length88 high-density surrogate; not a member or alteration of the frozen menu.
    a=[p%24 for p in range(88)];b=[x+41 for x in a];bodies=[a,b]
    timings={}
    t=cpu();row=observe_row(bodies);timings['observer_graph_closures']=cpu()-t
    t=cpu();validate_observation(bodies,NATIVE,row);timings['exhaustive_graph_closures']=cpu()-t
    t=cpu();h=guarded_H(bodies,row['G']);assert reconstruct_H(h,NATIVE)==row['raw'];timings['H_reconstruction']=cpu()-t
    t=cpu();roundtrip(pair_payload([bodies,bodies]),out/'longest_surrogate');timings['whole_pipeline']=cpu()-t
    t=cpu();second=observe_row(bodies);validate_observation(bodies,NATIVE,second);assert row==second;timings['empty_numerical_rebuild']=cpu()-t
    t=cpu();pair=template();assert all(len(b)==88 for side in pair for b in side);timings['construction']=cpu()-t
    cold=json.loads((G/'controls_0.watch.json').read_text())['cpu_seconds']
    # Includes duplicated sides, all observers, H and final rebuild; surplus cold starts and margin.
    workload=4*(sum(timings.values())+cold+0.25)
    forecast=2*workload
    result=dict(status='PASS' if forecast<=600 else 'PILOT_TOO_SLOW',timings_cpu_seconds=timings,actual_prior_cold_worker_cpu_seconds=cold,forecast_cpu_seconds_with_factor2=forecast,cap_cpu_seconds=600,surrogate='length88 periodic24, not menu',native_menu_evaluations=0,sensitivity_controls='native boundary, forward/inverse fault, scaled accept and graph-change reject all passed before timing',pilot_cpu_seconds=cpu()-start)
    assert result['status']=='PASS',result
    return result

def isolation(pair):
    # Complete finite combinatorial certificate for every possible offset; no string observer used.
    cert=[]
    for bodies in pair:
        a,b=bodies;occ_a=collections.defaultdict(list);occ_b=collections.defaultdict(list)
        for p,x in enumerate(a):occ_a[x].append(p)
        for p,x in enumerate(b):occ_b[x].append(p)
        assert max(map(len,occ_a.values()))==2 and max(map(len,occ_b.values()))==2
        pa=sorted(v[0] for v in occ_a.values() if len(v)==2);pb=sorted(v[0] for v in occ_b.values() if len(v)==2)
        assert all(v[1]-v[0]==24 for v in list(occ_a.values())+list(occ_b.values()) if len(v)==2)
        offsets=[]
        for d in range(-87,88):
            matched=[p for p in pa if p+d in pb]
            triples=list(itertools.combinations(matched,3));valid=[];blocked=[]
            for triple in triples:
                s,e=min(triple),max(triple)+25
                # Any interval with these three repeated pairs contains this span.
                f={};inv={};fault=None
                for p in range(s,e):
                    x,y=a[p],b[p+d]
                    if (x in f and f[x]!=y) or (y in inv and inv[y]!=x):fault=[p,x,y];break
                    f[x]=y;inv[y]=x
                if fault is None:valid.append(list(triple))
                else:blocked.append(dict(triple=list(triple),minimal_span=[s,e],conflict=fault))
            if len(matched)>=3:offsets.append(dict(d=d,matched_repeat_starts=matched,possible_triples=valid,blocked=blocked))
        possible=[q['d'] for q in offsets if q['possible_triples']]
        assert possible==[-60,0,60],possible
        cert.append(dict(source_repeat_starts=pa,target_repeat_starts=pb,offsets_with_at_least_three_matches=offsets,possible_native_offsets=possible))
    return cert

def main_run(out):
    assert json.loads((D/'CONTROLS.json').read_text())['status']=='PASS'
    assert json.loads((D/'PILOT.json').read_text())['status']=='PASS'
    out.mkdir(parents=True,exist_ok=False);start=cpu();pair=template();cert=isolation(pair)
    payload=roundtrip(pair_payload(pair),out/'candidate001')
    hs=[]
    for s in payload['sides']:
        h=guarded_H(s['bodies'],s['observation']['G']);assert reconstruct_H(h,NATIVE)==s['observation']['raw'];hs.append(h)
    write(out/'H.json',hs);write(out/'isolation.json',cert)
    accepted=validate_pair(payload,True)
    fields=list(payload['sides'][0]['observation']['G'])
    failed=[k for k in fields if payload['sides'][0]['observation']['G'][k]!=payload['sides'][1]['observation']['G'][k]]
    hist=[[dict(sorted(collections.Counter(b).items())) for b in side] for side in pair]
    summary=dict(label='NATIVE_LEGAL_COUNTEREXAMPLE' if accepted else 'NO_NATIVE_WITNESS_IN_MENU',frozen_templates=1,completed=1,censored=0,failed_G_fields=failed,full_G_hashes=[s['observation']['G_sha256'] for s in payload['sides']],raw_counts=[s['observation']['raw_count'] for s in payload['sides']],raw_closures=[s['observation']['raw_closure'] for s in payload['sides']],merged_counts=[s['observation']['merged_count'] for s in payload['sides']],merged_closures=[s['observation']['merged_closure'] for s in payload['sides']],G_scalars=[scalar(s['observation']['G']) for s in payload['sides']],first_symbols=[[b[0] for b in side] for side in pair],distinct_labels=[[len(set(b)) for b in side] for side in pair],histograms_equal=hist[0]==hist[1],protected_openings_common_prefix=[common_prefix(pair[0][j],pair[1][j]) for j in range(2)],inclusive_cpu_seconds=cpu()-start,readable_text=False)
    write(out/'histograms.json',hist)
    assert summary['inclusive_cpu_seconds']<600
    return summary

mode=sys.argv[1]
if mode=='interrupt_demo':
    signal.signal(signal.SIGTERM,lambda s,f:sys.exit(0));print('803_READY_TO_FORWARD',flush=True);time.sleep(20);sys.exit(3)
clock('before_'+mode)
if mode=='controls':write(D/'CONTROLS.json',controls(G/'controls'))
elif mode=='pilot':write(D/'PILOT.json',pilot(G/'pilot'))
elif mode=='main':write(D/'RESULT.json',main_run(G/'main'))
elif mode=='rebuild':
    controls_result=controls(G/'rebuild_controls');expected=json.loads((D/'CONTROLS.json').read_text());assert controls_result==expected
    rebuilt=main_run(G/'rebuild_main');old=json.loads((D/'RESULT.json').read_text());rebuilt.pop('inclusive_cpu_seconds');old.pop('inclusive_cpu_seconds');assert rebuilt==old
    paths=[]
    for folder in ('controls','main'):
        for p in sorted((G/folder).iterdir()):
            q=G/('rebuild_'+folder)/p.name;assert q.read_bytes()==p.read_bytes();paths.append(str(p.relative_to(G)))
    write(D/'REBUILD.json',dict(status='PASS',byte_identical_files=paths,independent_expected_counts=True,completed_candidates=1))
else:raise ValueError(mode)
clock('checkpoint_'+mode)
