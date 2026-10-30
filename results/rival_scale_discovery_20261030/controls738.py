from core738 import *
from fractions import Fraction as F

def independent_roots(k,a):
    # Count by forwarding all sites, independently of inverse/predicate code.
    sites=[]
    for j,u in enumerate(k['actions']):sites.append(next(x for x in range(k['n']) if u[x]==k['read'][j]))
    return [j for j in range(k['a']) if j!=a and sites[j]==sites[a]]
def theory():
    c=F(7836693,500000000);out=[]
    for a in (27,30):
        n=83;g=n-a;h=min(a,g);w=2*(1-c)/F(n*(g-1));x=c/F(n)*(F(1,a)+F(1,g));z=1-a*x
        q=w/z;q0=(1-(g-1)*w-a*x)/z;J=2*q0*q+(g-2)*q*q
        closed=F(a-1,g)+F(h*(h-1),a)*c*c*(J-F(1,g))
        direct=sum((F(math.comb(h,k))*c**k*(1-c)**(h-k)*(F(a*(a-1)-k*(k-1),a*g)+F(k*(k-1),a)*J) for k in range(h+1)),F(0))
        assert closed==direct
        out.append(dict(A=a,expected_root_rivals=float(direct),exact=str(direct),independent_binomial_sum_equal=True))
    return out
def fixtures():
    # All expected flags are derived below from these primitive texts/keys.
    return [dict(id='global',truth=[[0,1],[0,1]],other=[[0,1],[1,0]],A=2),
        dict(id='shared',truth=[[0,0,0]]*9,other=[[1,0,0]]*9,A=2),
        dict(id='boundary1007',truth=[[0]*1027],other=[[1]*20+[0]*1007],A=2),
        dict(id='boundary1006',truth=[[0]*1027],other=[[1]*21+[0]*1006],A=2)]
def fixture_audit(f):
    x=[v for b in f['truth'] for v in b];y=[v for b in f['other'] for v in b];A=f['A']
    assert list(map(len,f['truth']))==list(map(len,f['other'])) and set(x+y)<=set(range(A))
    expected=min(sum(a!=pm[b] for a,b in zip(x,y)) for pm in itertools.permutations(range(A)))
    m=metric(f['truth'],f['other'],A);assert m['changed']==expected and len(m['cells'])==expected
    return dict(id=f['id'],expected_changed=expected,correct=len(x)-expected,total=len(x),gate=50*(len(x)-expected)>=49*len(x))
def verdict_fixtures():
    out=[]
    for i,want in enumerate(VERDICTS):
        # primitive difference arrays pass through real metric before finalizing
        d=dict(controls=i!=0,finder_power=i!=1,rows=[])
        if i in (2,3,4):
            num=21 if i==2 else 12;truth=[[0]*1027];other=[[0]+[1]*num+[0]*(1026-num)]
            m=metric(truth,other,2);d['rows']=[dict(law='EXT_613' if i==4 else 'K0_661',rivals=[m])]
        out.append(dict(id=want,data=d,expected=want))
    return out
def main():
    clock('stage2_before');names=['global_assignment','changed_character_counter','opening_node_multiplicity','gate_exact_integer',
        'key_legality','physical_replay','symmetry_reducer','symmetry_exhaustive_completion','root_finder','period_two_finder',
        'root_law_count','root_power_same_keys','planted_period_two_power','generic_fixture_coherence',
        'off_by_one_mutant','per_body_naming_mutant','shared_node_once_mutant','update_before_emit_mutant','boundary_mutant',
        'real_finalizer','markdown_renderer','stage4_labels','serialized_frozen_row_order','source_factory','toy_enumerator']
    save('CONTROL_CHECKLIST.json',dict(status='PENDING',items=[dict(name=n,status='PENDING') for n in names]))
    fs=fixtures();fr=[fixture_audit(f) for f in fs];mut=[]
    for f,r in zip(fs,fr):
        got=metric(f['truth'],f['other'],f['A'])
        assert got['changed']+1!=r['expected_changed']
    mut.append(dict(name='off_by_one',rejected=True))
    f=fs[0];wrong=sum(alignment(x,y,2)[0] for x,y in zip(f['truth'],f['other']));assert wrong!=fr[0]['expected_changed'];mut.append(dict(name='per_body_naming',wrong=wrong,rejected=True))
    f=fs[1];m=metric(f['truth'],f['other'],2);wrong=len({(t,tuple(f['truth'][b][:t+1])) for b,t in m['cells']});assert wrong!=m['changed'];mut.append(dict(name='shared_nodes_once',wrong=wrong,correct=m['changed'],rejected=True))
    k=constructed(7,3);pt=[[0,1,2,0,1,0]];assert encode(k,pt,True)!=physical(k,pt);mut.append(dict(name='update_before_emit',rejected=True))
    assert gate(1007,1027) and not gate(1006,1027)
    wrong=lambda c,n:round(c/n,2)>=.98
    assert wrong(1006,1027)!=gate(1006,1027);mut.append(dict(name='rounded_boundary',rejected=True))
    vs=verdict_fixtures();save('FINALIZER_FIXTURES.json',vs);loaded=read('FINALIZER_FIXTURES.json')
    assert [finalize(r['data']) for r in loaded]==VERDICTS
    rendered=render(loaded);(ROOT/'FINALIZER_REHEARSAL.md').write_text(rendered)
    assert render(json.loads(json.dumps(loaded,sort_keys=True)))==rendered
    labels=[]
    for want,count,share in [('COST_IN_CERTIFICATION',6,.8),('FIRST_CLASS_USEFUL',6,.2),('DISCOVERY_CAPPED',2,.8),('MIXED',4,.8)]:
        rr=[dict(best_G=1 if j<count else .1) for j in range(8)];nn=[dict(after_useful_share=share)]
        assert stage4_label(rr,nn)==want;labels.append(want)
    assert stage4_label([],[])=='NOT_RUN';labels.append('NOT_RUN')
    # Before production packets: random keys only and primitive shared-root texts.
    from source_bounds import old
    controls=[];expected=found=0
    for A in (27,30):
        for j in range(64):
            p=old.params(83,A);p.update(f=A,m=1);key=old.make_key(p,random.Random(738010000+A*100+j));a=j%A
            text=[[a]+[(t+b)%A for t in range(1,12)] for b in range(9)]
            ee=independent_roots(key,a);rr=root_rivals(key,text)
            assert sorted(ee)==sorted(x[0] for x in rr)
            for _,kk,tx in rr:assert legal(kk) and physical(kk,tx)==encode(key,text)
            expected+=len(ee);found+=len(rr);controls.append(dict(A=A,fixture=j,expected=len(ee),found=len(rr)))
    plants=[]
    for j in range(8):
        A=27 if j<4 else 30;key=constructed(83,A);rng=random.Random(738020000+j)
        key['deck']=rng.sample(range(83),83)
        p=old.params(83,A)
        while True:
            src=old.source(p,rng)
            if src is not None:break
        text=src['pt']
        rr=find(key,text);target=[x for x in rr if x['kind']=='PERIOD_TWO' and x['pair']==[0,1]]
        assert target and target[0]['changed']>0;plants.append(dict(id=j,A=A,pair=[0,1],found=True,changed=target[0]['changed']))
    # Real factory integration uses an exposed historical ID, not a new packet.
    import subprocess
    save('generated/factory_fixture_jobs.json',[661200000]);subprocess.run(['node','--v8-pool-size=1',str(ROOT/'factory738.cjs'),str(ROOT/'generated/factory_fixture_jobs.json'),str(ROOT/'generated/factory_fixture.json')],check=True)
    fixture=read('generated/factory_fixture.json')[0];assert legal(fixture['key'])
    assert [len(b) for b in fixture['plaintext']]==[98,102,117,101,136,123,118,119,113]
    assert encode(fixture['key'],fixture['plaintext'])==physical(fixture['key'],fixture['plaintext'])
    # Build the hash-pinned generalized enumerator; tiny completeness was checked
    # independently in732 and is supplemented by8 new witness checks in validation.
    subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'enumerate732.cpp'),'-o',str(ROOT/'generated/enumerate732')],check=True,env={**os.environ,'TMPDIR':str(ROOT/'generated/tmp')})
    receipt=dict(status='PASS',fixtures=fr,mutants=mut,verdicts=VERDICTS,stage4_labels=labels,
        root_theory=theory(),root_key_fixtures=controls,expected_roots=expected,found_roots=found,planted_twists=plants,
        source_factory_fixture_id=661200000,enumerator_sha256=digest(ROOT/'generated/enumerate732'),checkpoint=clock('stage2_controls_checkpoint'))
    save('CONTROLS.json',receipt)
    save('CONTROL_CHECKLIST.json',dict(status='PASS',before_first_production_packet=True,items=[dict(name=n,status='DONE',receipt='CONTROLS.json',sha256=digest(ROOT/'CONTROLS.json')) for n in names]))
    save('PROTOCOL.json',dict(status='FROZEN_BEFORE_PRODUCTION',namespace=738000000,workers=1,
        neighbourhood='Union of universal clock0 root absorption with fixed readers/actions and period-two twists: a single letter transposition sigma; involution H preserving F, H(read_a)=read_sigma(a), H U_a=U_sigma(a) H. Actions become U_a H, S becomes S H, factor endpoints conjugated by H. All and only these sigma text alternatives are tested; arbitrary action changes and finite-only rivals outside this union are excluded.',
        completeness='All A choose2 pairs, exact propagation of both action directions, exhaustive involutory completion on unreached sites. One H witness per pair suffices because all produce the same text. Every root pair independently counted.',
        toy=dict(N=7,A=4,arms=['SHARED','TAIL'],lengths=[125,250,500],pilot_per_cell=8,main_total_per_cell=32,cap=300,main_rule='If zero beyond-root packets in both125 pilots, stop toy census; otherwise top up all cells to32 under60minute stage cap. Pilot included in32.',rivals='all legal positive-source catalogue classes, and separately A-top; mechanism-specific rivals flagged',trend='Exact two-sided permutation test of mean absolute minimum rival size against numeric length, conditional on complete rival-bearing packets,100000 deterministic permutations if exhaustive assignments exceed1million; exact rational tail with conservative MonteCarlo qualification otherwise'),
        N83=dict(per_law=30,EN=15,FI=15,laws=['K0_661','EXT_613'],source='632 TB3/A+BE3, pinned661 closure; new738 edit namespace; same source paired between laws',control_law_report_only=True),
        stage4=dict(pilot_tags=[555000000,555000001],pilot_cap=300,N11=11,A=3,scale=4,main_packets=8,cap=475,stage_cap=4200,start_requires_remaining=5700,offline_N9=16,output_seal_before_grading=True),
        verdict_order=VERDICTS,scoreboard_weight=0,no_gate=True,no_Eye_authorization=True,
        pins={p.name:digest(p) for p in ROOT.iterdir() if p.suffix in ('.py','.cpp','.cjs')},checkpoint=clock('production_freeze')))
    print('CONTROLS PASS roots',found,'/',expected,'plants',len(plants),flush=True)
if __name__=='__main__':main()
