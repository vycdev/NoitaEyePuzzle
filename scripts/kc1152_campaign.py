"""Frozen fresh puzzle pilot/gate. Source and answer files stay out of solve()."""
from kc1152_solver import *
OPEN=[24,24,24,5,9,5,20,20,20]
OFF=[sum(L[:i]) for i in range(9)]
TOPO=([0,1,2,3,4,5,6,7,8],2,[([0,1,2],24,[0,1,2]),([3,4,5,6,7,8],5,[3,5,([4,6,7,8],9,[4,([6,7,8],20,[6,7,8])])])])
GROUPS=[([0,1,2],[28,31,34]),([0,1,2],[64,67,70]),([3,4,5,6,7],[28,31,34,37,40]),([3,8],[65,73]),([5,8],[78,39])]
def source_api():
    ns=dict(globals(),CACHE={},ALPH={'A27':ABC},validate_framing=framing)
    defs('scripts/n1x995_source.py',['packet','provenance'],ns)
    return ns
def null_api():
    import numpy as np,ctypes as C
    def split(x):return [list(x[o:o+n]) for o,n in zip(OFF,L)]
    ns=dict(globals(),np=np,C=C,flatten=lambda x:sum(x,[]),split=split,validate_framing=framing,digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest())
    defs('scripts/n1x995_nulls.py',['array','ptr','Hit','pattern','discover','null904'],ns)
    return ns
def physical(pt,w,q):
    ns={};defs('scripts/n1x995_physical_a4.py',['encrypt'],ns)
    return ns['encrypt']('M61_A4',w,q,pt)
def build_null_library():
    clock('stage3_build_before')
    sources=[ROOT/'scripts/lfn981_null_kernel.cpp',ROOT/'scripts/lfn981_null_detect.cpp']
    subprocess.run(['clang++','-O2','-std=c++17','-shared','-fPIC',*map(str,sources),'-o',str(G/'null995.dylib')],check=True)
    write(R/'NULL_BUILD1152.json',dict(sources=[pin(p) for p in sources],binary=pin(G/'null995.dylib'),wrapper=pin(ROOT/'scripts/n1x995_nulls.py'),law='Unchanged904/759; owned IO, original n1x995 definitions extracted by AST.'))
    clock('stage3_build_checkpoint')
def freeze():
    clock('stage3_freeze_before')
    d=read(R/'DECLARATIONS1152.json');route=next(r for r in d['routes'] if r['id']=='A4_BLOCK3')
    count=next(r for r in read(R/'COUNT1152.json')['reports'] if r['label']==route['id'])
    assert count['admitted'] and count['passes_both_screens']
    assert read(R/'CONTROLS1152.json')['status']=='PASS'
    paths=[ROOT/'scripts'/name for name in ['kc1152_common.py','kc1152_models.py','kc1152_solver.py','kc1152_campaign.py','n1x995_source.py','n1x995_physical_a4.py','n1x995_nulls.py']]
    write(R/'DECODER_FREEZE1152.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),route=route,implementation=[pin(p) for p in paths],count=pin(R/'COUNT1152.json'),controls=pin(R/'CONTROLS1152.json'),reservations=pin(R/'RESERVATIONS1152.json'),pilot_seeds=list(range(1152100000,1152100004)),pilot_null_seeds=list(range(1152150000,1152150004)),gate_seeds=list(range(1152400000,1152400004)),gate_null_seeds=list(range(1152450000,1152450004)),positive_cap_seconds=60,null_cap_seconds=30,first_plant_wall='UNKNOWN or no owner-pass on first selected full witness stops pilot before later plants. No tuning or alternate route after this wall.',owner='>=3of4 fresh plants >=98% correct, all residual differences certified by legal alternative key re-encrypting the same full ciphertext, all9bodies exact; matched nulls no readable output. Exact recovery separately counted. No uniqueness assumption.',selection='First full exact-reencrypting witness in ascending keyword/letter order. No language model in search; null acceptance is conservatively any full witness.',source='Unchanged n1x995.packet with recorded copied windows/shared opening trie; no greedy source builder. Fresh English books; separate gate pool. Procedural sealing in one executor, not OS-isolated blindness.',gate_condition='All4pilot plants owner-pass and all4strict nulls UNSAT; this stronger pilot rule grants FULL_POWERED.',eye='No Eye import before separateFREEZE1152. Ungated route may receive exact finite-model legality only; no fitted plaintext readout.'))
    clock('stage3_decoder_checkpoint')
def check_freeze():
    f=read(R/'DECODER_FREEZE1152.json')
    for p in f['implementation']:assert pin(ROOT/p['path'])==p
    return f
def make_case(kind,i):
    f=check_freeze();res=read(R/'RESERVATIONS1152.json');books=res['roles'][kind]
    bid=books[i%len(books)];seed=(1152100000 if kind=='pilot' else 1152400000)+i
    api=source_api();src=api['packet']('A27',bid,seed,conditioned=False);assert api['provenance'](src)==1027
    rng=random.Random(seed+10000);w=[rng.randrange(27),rng.randrange(27)];q=list(range(83))
    for c in sorted({color('BLOCK3',y) for y in range(83)}):
        group=[p for p in range(83) if color('BLOCK3',p)==c];shuffled=group[:];rng.shuffle(shuffled)
        for y,p in zip(group,shuffled):q[y]=p
    ct=encode(src['plaintext'],actions('A4',tuple(w)),q);assert physical(src['plaintext'],w,q)==ct;framing(ct)
    assert all(x!=y for row in ct for x,y in zip(row,row[1:]))
    answer=G/f'answers/{kind}{i}.json';inp=G/f'inputs/{kind}{i}.json'
    assert not answer.exists() and not inp.exists()
    write(answer,dict(word=w,q=q,source=src));write(inp,dict(ciphertext=ct,route=f['route'],cap=f['positive_cap_seconds']))
    write(G/f'inputs/{kind}{i}_meta.json',dict(seed=seed,book=bid,pairs=src['pairs']))
    return inp
def call(inp,kind,i,null=False):
    f=check_freeze();packet=read(inp);route=f['route'];out=G/f'outputs/{kind}{i}.json'
    assert not out.exists()
    result=solve(packet['ciphertext'],route['words'],route['model'],route['naming'],cap=f['null_cap_seconds'] if null else f['positive_cap_seconds'])
    write(out,result)
    write(G/f'outputs/{kind}{i}_seal.json',dict(output=pin(out),before_answer_read=True,utc=dt.datetime.now(dt.timezone.utc).isoformat()))
    return dict(case=i,status=result['status'],seconds=result['seconds'],nodes=result['nodes'],witnesses=len(result['keys']),input=pin(inp),output=pin(out))
def grade(kind,i,rec):
    result=read(ROOT/rec['output']['path']);truth=read(G/f'answers/{kind}{i}.json');ct=read(ROOT/rec['input']['path'])['ciphertext']
    if not result['keys']:return dict(case=i,correct=None,of=1027,owner_pass=False,exact=False,selected=False)
    got=result['keys'][0];pt=got['plaintext'];correct=sum(x==y for p,q in zip(pt,truth['source']['plaintext']) for x,y in zip(p,q))
    assert len(got['word'])==2 and all(0<=v<27 for v in got['word'])
    assert sorted(got['q'])==list(range(83)) and all(color('BLOCK3',y)==color('BLOCK3',p) for y,p in enumerate(got['q']))
    assert encode(pt,actions('A4',tuple(got['word'])),got['q'])==ct
    assert physical(pt,got['word'],got['q'])==ct
    assert physical(truth['source']['plaintext'],truth['word'],truth['q'])==ct
    exact=correct==1027
    return dict(case=i,correct=correct,of=1027,owner_pass=correct>=math.ceil(.98*1027),exact=exact,selected=True,reencrypted_characters=1027,residual_equivalence='Trivial exact plaintext' if exact else 'Both planted and selected complete named texts reproduce identical ciphertext under independently replayed legal keys.',selected_key=dict(word=got['word'],q=got['q']))
def pilot():
    clock('stage4_pilot_before');f=check_freeze();rows=[];grades=[];nulls=[]
    for i in range(4):
        inp=make_case('pilot',i);r=call(inp,'pilot',i);rows.append(r);g=grade('pilot',i,r);grades.append(g)
        print('PILOT',i,r['status'],r['nodes'],g['correct'],flush=True)
        if i==0 and (r['status']=='UNKNOWN' or not g['owner_pass']):
            write(R/'PILOT1152.json',dict(status='WALL',plants_called=1,rows=rows,grades=grades,nulls=[],nulls_called=0,gate_calls=0,other_plants='NOT_RUN_FIRST_PLANT_WALL',first_output_sealed_before_answer=True))
            write(R/'REQUEST_DRAFT_1152_READY.json',dict(status='DRAFT_ONLY_NOT_SUBMITTED',route=f['route']['id'],measured_first_plant_seconds=r['seconds'],measured_nodes=r['nodes'],suggested_queue='Lane3longjob queue, subject to orchestrator scheduling.',requested_seconds_per_plant=1800,total_serial_upper_bound_seconds=4*1800+4*300,scope='Same frozen synthetic route on fresh reserved pilot cases; no Eye fit. Longer runtime is an unproved price, not a completion forecast.',remaining='Complete frozen4plant/4nullpowerpilot then fresh owner gate if full-powered.'))
            clock('stage4_pilot_checkpoint',outcome='WALL',plants=1);return
    # Strict matched nulls preserve parent isomorphs, openings, histograms and no doubles.
    na=null_api()
    for i in range(4):
        ct=read(G/f'inputs/pilot{i}.json')['ciphertext'];pairs=read(G/f'inputs/pilot{i}_meta.json')['pairs']
        child,cert=na['null904'](ct,1152150000+i,pairs);assert child is not None,cert
        ip=G/f'inputs/pilot_null{i}.json';write(ip,dict(ciphertext=child));write(G/f'outputs/pilot_null{i}_cert.json',cert)
        nulls.append(call(ip,'pilot_null',i,null=True));print('PILOT_NULL',i,nulls[-1]['status'],flush=True)
    full=all(g['owner_pass'] for g in grades) and all(r['status']=='UNSAT' for r in nulls)
    write(R/'PILOT1152.json',dict(status='FULL_POWERED' if full else 'NOT_FULL_POWERED',plants_called=4,rows=rows,grades=grades,nulls=nulls,nulls_called=4,exact=sum(g['exact'] for g in grades),owner_passes=sum(g['owner_pass'] for g in grades),gate_calls=0))
    clock('stage4_pilot_checkpoint',outcome='FULL_POWERED' if full else 'NOT_FULL_POWERED')
def gate():
    clock('stage4_gate_before');assert read(R/'PILOT1152.json')['status']=='FULL_POWERED';check_freeze()
    rows=[];nulls=[];na=null_api()
    for i in range(4):
        ip=make_case('gate',i);rows.append(call(ip,'gate',i))
        ct=read(ip)['ciphertext'];pairs=read(G/f'inputs/gate{i}_meta.json')['pairs']
        child,cert=na['null904'](ct,1152450000+i,pairs);assert child is not None,cert
        np=G/f'inputs/gate_null{i}.json';write(np,dict(ciphertext=child));write(G/f'outputs/gate_null{i}_cert.json',cert)
        nulls.append(call(np,'gate_null',i,null=True));print('GATE',i,rows[-1]['status'],nulls[-1]['status'],flush=True)
    write(R/'GATE_OUTPUT_SEAL1152.json',dict(rows=rows,nulls=nulls,all8sealed_before_answers=True))
    grades=[grade('gate',i,r) for i,r in enumerate(rows)]
    success=sum(g['owner_pass'] for g in grades)>=3 and all(r['status']=='UNSAT' for r in nulls)
    write(R/'OWNER_GATE1152.json',dict(status='PASS' if success else 'FAIL',plants_called=4,nulls_called=4,rows=rows,nulls=nulls,grades=grades,owner_passes=sum(g['owner_pass'] for g in grades),exact=sum(g['exact'] for g in grades),all8sealed_before_answers=True))
    clock('stage4_gate_checkpoint',outcome='PASS' if success else 'FAIL')
if __name__=='__main__':
    if sys.argv[1]=='build':build_null_library()
    elif sys.argv[1]=='freeze':freeze()
    elif sys.argv[1]=='pilot':pilot()
    elif sys.argv[1]=='gate':gate()
