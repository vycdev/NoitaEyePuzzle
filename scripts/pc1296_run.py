"""PHASECOV1296: coverage diagnosis for synthetic Noita puzzle plants.

The frozen phase vector is never tuned. Historical generators are loaded as
definitions only, so their generated directories remain read-only.
"""
from pc1296_common import *
import argparse

OLD = ROOT/'results/phasefit_1295_20261111'
OG = ROOT/'generated/pf1295'
IX = [FEATURES.index(x) for x in ('w48:fourier28','w24:mod3','w48:mod3')]
ARMS = list(itertools.product(('en','fi'),('P','T')))
GRID = [dict(layout=r,width=w,advance=c) for r,w,c in itertools.product(
    ('regular','random','cluster'),(0,3,5,8,12,20),('one','constant','none'))]
TARGETS = [dict(layout='regular',width=3,advance='one'),dict(layout='random',width=8,advance='one')]
defs(ROOT/'scripts/pf1295_run.py', {'label','disposition','rank'}, globals())
DP=[[0,0,0] for _ in range(N)];DP[0][0]=1
for j in range(1,N): DP[j]=[DP[j-1][d]+(j*DP[j-1][d-1] if d else 0) for d in range(3)]
defs(ROOT/'scripts/pf1295_experiment.py', {'seed','narrow','derangement','independent_bank','key_for','vector'}, globals())
GEOM=geometry()
def geometry(): return GEOM
source.__globals__['geometry']=geometry

def guard(stage):
    clock(stage)
    assert (dt.datetime.now(dt.timezone.utc)-START).total_seconds()<8800, 'RESERVE_CLOSEOUT'

def digest(b): return hashlib.sha256(b).hexdigest()
def canonical(x): return (json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n').encode()

def generate(corpus,ai,c,seeds,indices,tag):
    """One shared physical/source path; seed and book index are explicit inputs."""
    dest=G/(tag+'.npy');meta_dest=G/(tag+'_meta.json')
    if dest.exists():
        meta=read(meta_dest)
        assert meta['seeds']==list(seeds) and meta['indices']==list(indices)
        assert meta['cell']==c and meta['arm']==list(ARMS[ai])
        assert pin(dest)==meta['features']
        return np.load(dest),meta
    lang,model=ARMS[ai];rows=[];books=[];offsets=[];packets=[];source_hashes=[]
    for j,(s,i) in enumerate(zip(seeds,indices)):
        if j%40==0: guard(tag+'_'+str(j))
        book,body=corpus[lang][i%len(corpus[lang])]
        pt,provenance=source(body,s,model)
        if c['layout']=='C0nd': key,rs,moves,km=draw_key(s+10**13,'C0nd')
        else: key,rs,moves,km=key_for(c,s+10**13)
        ct=encode(pt,key,rs,moves)
        check(ct,pt,key,rs,moves)
        v=vector(ct);rows.append(v);books.append(book)
        offsets.append(provenance['prose_draw_offsets'])
        source_hashes.append(digest(canonical(pt)))
        if j in (0,len(seeds)-1):
            assert np.max(abs(v-statistics(ct)[IX]))<1e-10
            packet=G/(tag+f'_packet{j}.json')
            write(packet,dict(seed=s,book=book,ciphertext=ct,plaintext=pt,key=key,readers=rs,moves=moves,metadata=km,source=provenance))
            packets.append(pin(packet))
    rows=np.asarray(rows);np.save(dest,rows)
    meta=dict(arm=list(ARMS[ai]),cell=c,seeds=list(seeds),indices=list(indices),books=books,
              prose_draw_offsets=offsets,source_hashes=source_hashes,features=pin(dest),packets=packets,
              plants=len(rows),roundtrip_characters=len(rows)*sum(L))
    write(meta_dest,meta)
    return rows,meta

def newseeds(ai,gi,stage,n):
    return [1296000000000+ai*100000000+stage*1000000+gi*10000+i for i in range(n)]

def setup():
    guard('setup_before_stage0')
    dump('START',dict(start_utc=START.isoformat(),limit_seconds=9000,max_numerical_workers=1,max_task_processes=2,
        initial_head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        time_accounting='UTC elapsed charged as awake; owner states this Mac never sleeps'))
    dump('DIAGNOSIS_PROTOCOL',dict(
        features=[FEATURES[i] for i in IX],rank=read(OLD/'PROTOCOL.json')['rank'],
        old_seed_rule=read(OLD/'PROTOCOL.json')['seeds'],
        split='Per arm/target 240 old-reference-generator plants, old stage1 indices1000..1239, ten seeded random40/200 splits. Report individual and pooled coverage; pooled90..99 percent is the stated coverage check.',
        swap='240 old-heldout-generator plants, old stage2 indices1000..1239. Ten seeded random40 heldout-bank/200 reference-query draws. Also forward40 reference-bank/200 heldout-query draws. Both generators use exactly the same source/key functions.',
        permutation='Two-sided absolute difference of each feature mean, 2000 label permutations, plus-one p; report raw and Holm24 for eight generator contrasts. Book contrasts separately within each law/arm.',
        book_dominance='Within each arm, compare Euclidean mean-book spread (maximum across two targets) to narrow-vs-W8 mean gap after scaling each frozen feature by its pooled standard deviation. Report per-feature ratios too. Dominance if the vector book spread exceeds law gap; no feature tuning.',
        bank_size='Disjoint fresh 200-reference/200-query shared-generator pools, nested banks40/100/200; report fresh own coverage and old31/40 cohort placements separately. Select smallest of100/200 giving90..99 percent fresh coverage in all eight arm/target rows; preserve40 as comparator.',
        cause_rule='Generator mismatch requires a code/distribution difference; small-bank instability requires sound split coverage, no book dominance and corrected larger-bank coverage. Otherwise unexplained. Under book dominance or unexplained stop; no Eye cell ranks.',
        no_decoder=True,no_key_fit=True))

def stage0():
    guard('stage0_before');corpus=corpora();old=read(OLD/'STAGE1.json');replayed=[];array_pins=[]
    for p in read(OLD/'PROTOCOL.json')['code_pins']: assert pin(ROOT/p['path'])==p
    for ai in range(4):
        for c in TARGETS:
            gi=GRID.index(c)
            for stage in (1,2):
                tag=f's{stage}_{ARMS[ai][0]}_{ARMS[ai][1]}_{label(c)}'
                rows,meta=generate(corpus,ai,c,[seed(ai,stage,gi,i) for i in range(40)],range(40),'replay_'+tag)
                old_path=OG/(tag+'.npy')
                assert np.array_equal(rows,np.load(old_path)), 'STAGE0_FEATURE_ARRAY_DIFFERS: '+tag
                assert (G/('replay_'+tag+'.npy')).read_bytes()==old_path.read_bytes(), 'STAGE0_ARRAY_BYTES_DIFFER: '+tag
                array_pins.append(dict(batch=tag,sha256=digest(old_path.read_bytes()),byte_equal=True))
    for r in old['comparisons']:
        ai=[f'{a}_{b}' for a,b in ARMS].index(r['arm'])
        ref=np.load(G/f'replay_s1_{r["arm"]}_{r["reference_law"]}.npy')
        rows=np.load(G/f'replay_s2_{r["arm"]}_{r["heldout_law"]}.npy')
        rr=[rank(ref,x) for x in rows];accepted=sum(v['accept'] for v in rr)
        rebuilt=dict(r,ranks=rr,accepted=accepted,rejected=40-accepted,
            passed=accepted>=36 if r['own'] else 40-accepted>=20)
        assert canonical(rebuilt)==canonical(r), 'STAGE0_TABLE_BYTES_DIFFER'
        replayed.append(rebuilt)
    x=read(ROOT/'data/derived/messages.json')['messages']
    eye=[x[k]['values'][1:] for k in ('east1','west1','east2','west2','east3','west3','east4','west4','east5')]
    values=statistics(eye);prior=read(OLD/'STAGE0.json')
    assert np.array_equal(values,np.array(read(ROOT/'results/phasepos_1293_20261111/EYE.json')['values']))
    assert values[IX].tolist()==prior['eye_vector']
    mod3=[float(values[FEATURES.index(f'w{w}:mod3')]) for w in WINDOWS]
    assert mod3==prior['eye_mod3_three_windows']
    packet=read(G/'replay_s1_en_P_regular_W3_one_packet0.json')
    check(packet['ciphertext'],packet['plaintext'],packet['key'],packet['readers'],packet['moves'])
    assert base['encrypt'](packet['plaintext'],packet['key'],N)==packet['ciphertext']
    assert base['decrypt'](packet['ciphertext'],packet['key'],N)==packet['plaintext']
    dump('STAGE0',dict(passed=True,arrays=array_pins,comparisons=replayed,
        table_byte_equal=True,table_sha256=digest(canonical(replayed)),eye_all144_exact=True,
        eye_vector=values[IX].tolist(),eye_mod3_three_windows=mod3,
        p83_known_key_roundtrip_characters=1027,key_fit=False,decoder=False))
    guard('stage0_complete')

def accepts(bank,queries):
    rr=[rank(bank,x) for x in queries]
    return dict(accepted=sum(r['accept'] for r in rr),total=len(rr),ranks=[r['rank'] for r in rr],denominator=len(bank)+1)

def permutation(a,b,s):
    rng=np.random.default_rng(s);z=np.vstack((a,b));n=len(a)
    delta=np.abs(a.mean(0)-b.mean(0));exceed=np.zeros(3,dtype=int)
    for _ in range(2000):
        ix=rng.permutation(len(z));d=np.abs(z[ix[:n]].mean(0)-z[ix[n:]].mean(0))
        exceed+=d>=delta-1e-12
    return dict(mean_a=a.mean(0).tolist(),mean_b=b.mean(0).tolist(),a_minus_b=(a.mean(0)-b.mean(0)).tolist(),
                p=((exceed+1)/2001).tolist(),permutations=2000)

def stage1():
    guard('stage1_before');assert read(R/'STAGE0.json')['passed'];corpus=corpora();out=[];pools={}
    for ai in range(4):
        for ti,c in enumerate(TARGETS):
            gi=GRID.index(c);name=f'{ARMS[ai][0]}_{ARMS[ai][1]}_{label(c)}';data=[]
            for stage in (1,2):
                indices=list(range(1000,1240))
                rows,meta=generate(corpus,ai,c,[seed(ai,stage,gi,i) for i in indices],indices,f'diag_old{stage}_'+name)
                data.append(rows)
            ref,held=data;pools[(ai,ti)]=ref
            rng=np.random.default_rng(1296010000+ai*10+ti);splits=[];swap=[];forward=[]
            for k in range(10):
                ix=rng.permutation(240);jx=rng.permutation(240)
                splits.append(accepts(ref[ix[:40]],ref[ix[40:]]))
                swap.append(accepts(held[jx[:40]],ref[ix[40:]]))
                forward.append(accepts(ref[ix[:40]],held[jx[40:]]))
            contrast=permutation(ref,held,1296020000+ai*10+ti)
            booktest=permutation(ref[::2],ref[1::2],1296030000+ai*10+ti)
            bank,mb=generate(corpus,ai,c,newseeds(ai,gi,3,200),range(200),'bank_size_ref_'+name)
            query,mq=generate(corpus,ai,c,newseeds(ai,gi,4,200),range(200),'bank_size_query_'+name)
            oldheld=np.load(OG/f's2_{ARMS[ai][0]}_{ARMS[ai][1]}_{label(c)}.npy')
            sizes=[dict(bank_size=n,**accepts(bank[:n],query),old_heldout=accepts(bank[:n],oldheld)) for n in (40,100,200)]
            def summarize(items):
                rates=[z['accepted']/z['total'] for z in items]
                return dict(pooled_accepted=sum(z['accepted'] for z in items),pooled_total=sum(z['total'] for z in items),
                    coverage=float(np.mean(rates)),minimum=min(rates),maximum=max(rates),splits=items)
            out.append(dict(arm=list(ARMS[ai]),target=label(c),split=summarize(splits),swap=summarize(swap),
                forward=summarize(forward),generator_feature_test=contrast,book_feature_test=booktest,bank_sizes=sizes))
            dump('STAGE1_CHECKPOINT',dict(rows=out,complete=False))
            guard('stage1_'+name+'_complete')
    bookspread=[]
    for ai in range(4):
        a,b=pools[(ai,0)],pools[(ai,1)];scale=np.vstack((a,b)).std(0,ddof=1)
        gap=np.abs(a.mean(0)-b.mean(0));spreads=[np.abs(z[::2].mean(0)-z[1::2].mean(0)) for z in (a,b)]
        law=float(np.linalg.norm(gap/scale));book=max(float(np.linalg.norm(s/scale)) for s in spreads)
        bookspread.append(dict(arm=list(ARMS[ai]),law_gap=law,max_book_spread=book,
            book_dominates=book>law,scale=scale.tolist(),per_feature_law_gap=gap.tolist(),
            per_feature_max_book_spread=np.maximum(*spreads).tolist()))
    tests=[(p,ri,fi) for ri,r in enumerate(out) for fi,p in enumerate(r['generator_feature_test']['p'])]
    prev=0
    for j,(p,ri,fi) in enumerate(sorted(tests)):
        q=min(1,max(prev,p*(24-j)));prev=q
        out[ri]['generator_feature_test'].setdefault('holm24',[None]*3)[fi]=q
    split_ok=all(.90<=r['split']['coverage']<=.99 for r in out)
    sizes_ok=[n for n in (100,200) if all(.90<=next(z for z in r['bank_sizes'] if z['bank_size']==n)['accepted']/200<=.99 for r in out)]
    # Inspect the old-bank exchangeability dependence separately from fresh selection.
    old_coverage=[]
    for ai in range(4):
        for ti,c in enumerate(TARGETS):
            ref=np.load(OG/f's1_{ARMS[ai][0]}_{ARMS[ai][1]}_{label(c)}.npy')
            old_coverage.append(dict(arm=list(ARMS[ai]),target=label(c),**accepts(ref,pools[(ai,ti)])))
    mismatch=False # Same loaded functions and source/key priors; stages only alter PRNG seeds.
    cause='iii' if any(x['book_dominates'] for x in bookspread) else 'ii' if split_ok and sizes_ok else 'iv'
    dump('STAGE1',dict(complete=True,rows=out,book_spread=bookspread,split_sound=split_ok,
        selected_bank_size=min(sizes_ok) if sizes_ok else None,bank_sizes_meeting_all_arms=sizes_ok,
        cause_class=cause,generator_code_mismatch=mismatch,
        code_path_audit=dict(shared_functions=['source','tree_source','key_for','vector'],
            source_q=.75,books='same alternating two books per language',
            tree_node_reuse='same tree_source and S3 projection per plant; no state between plants',
            seeds='stage1 and stage2 offsets only; independent random.Random constructed per plant'),
        old_bank_fresh_reference_queries=old_coverage,
        interpretation='Full conformal95% coverage is marginal over the random bank and query; the40 old queries share one bank, so a binomial five-sigma calculation is not justified. Ten split estimates also reuse one pool and are dependent.',
        next_stage_allowed=cause in ('i','ii'),eye_cell_scored=False))
    guard('stage1_complete')

def freeze():
    guard('stage2_refreeze_before');diag=read(R/'STAGE1.json');assert diag['next_stage_allowed']
    assert not (R/'PROTOCOL.json').exists()
    dump('PROTOCOL',dict(features=[FEATURES[i] for i in IX],rank=read(OLD/'PROTOCOL.json')['rank'],
        cause_class=diag['cause_class'],pilot_bank=diag['selected_bank_size'],pilot_queries=40,
        pilot_gate='Every arm and both targets: own accepted>=36/40, opposite rejected>=20/40; any failure stops Eye pass.',
        generator='Shared generate() source/key path copied from1295, same books/q/tree/S3/readers/disturbance/advance laws; only larger pilot bank fixes diagnosed random-bank instability.',
        seeds='1296000000000 + arm*100000000 + stage*1000000 + grid_index*10000 + index; stages5 pilot bank,6 pilot query,7 main bank,8 C0nd bank,9 C0nd query. Source seed as listed; key seed+10^13; book index parity.',
        main_reference_count=200,grid=read(OLD/'PROTOCOL.json')['grid'],
        controls='20 fresh C0nd queries per arm against200 own C0nd references; report calibration, no posthoc threshold change.',
        eye='One saved-vector pass after successful fresh pilot; union any arm, intersection all arms; necessary-only, no naming/key fit/decoder/gate credit.',
        code_pins=[pin(ROOT/'scripts/pc1296_common.py'),pin(Path(__file__))]))
    guard('stage2_refreeze_complete_commit_required')

def pilot():
    guard('stage2_fresh_pilot_before');p=read(R/'PROTOCOL.json')
    assert subprocess.check_output(['git','status','--porcelain','--',str(R/'PROTOCOL.json'),str(Path(__file__)),str(ROOT/'scripts/pc1296_common.py')],text=True)==''
    assert subprocess.check_output(['git','ls-files',str(R/'PROTOCOL.json')],text=True).strip()
    for pin0 in p['code_pins']: assert pin(ROOT/pin0['path'])==pin0
    corpus=corpora();out=[];metas=[]
    for ai in range(4):
        refs={};queries={}
        for c in TARGETS:
            gi=GRID.index(c);name=f'{ARMS[ai][0]}_{ARMS[ai][1]}_{label(c)}'
            refs[label(c)],m=generate(corpus,ai,c,newseeds(ai,gi,5,p['pilot_bank']),range(p['pilot_bank']),'pilot_ref_'+name);metas.append(m['features'])
            queries[label(c)],m=generate(corpus,ai,c,newseeds(ai,gi,6,40),range(40),'pilot_query_'+name);metas.append(m['features'])
        for query in TARGETS:
            for ref in TARGETS:
                own=query==ref;r=accepts(refs[label(ref)],queries[label(query)])
                out.append(dict(arm=list(ARMS[ai]),query=label(query),reference=label(ref),own=own,
                    **r,rejected=40-r['accepted'],passed=r['accepted']>=36 if own else 40-r['accepted']>=20))
    dump('STAGE2',dict(passed=all(r['passed'] for r in out),comparisons=out,features=metas,
        protocol_commit=subprocess.check_output(['git','log','-1','--format=%H','--',str(R/'PROTOCOL.json')],text=True).strip(),eye_cell_scored=False))
    guard('stage2_fresh_pilot_complete')

def main():
    guard('stage3_before');assert read(R/'STAGE2.json')['passed'];assert not (R/'EYE_COMPATIBILITY.json').exists()
    corpus=corpora();refs={};manifests=[];controls=[]
    for ai in range(4):
        for gi,c in enumerate(GRID):
            if disposition(c)!='run':continue
            name=f'{ARMS[ai][0]}_{ARMS[ai][1]}_{label(c)}'
            rows,m=generate(corpus,ai,c,newseeds(ai,gi,7,200),range(200),'main_'+name)
            refs[(ai,label(c))]=rows;manifests.append(m['features'])
        c=dict(layout='C0nd',width=83,advance='one');name=f'{ARMS[ai][0]}_{ARMS[ai][1]}_C0nd'
        bank,m=generate(corpus,ai,c,newseeds(ai,99,8,200),range(200),'main_'+name);manifests.append(m['features']);refs[(ai,'C0nd')]=bank
        query,m=generate(corpus,ai,c,newseeds(ai,99,9,20),range(20),'control_'+name);manifests.append(m['features'])
        controls.append(dict(arm=list(ARMS[ai]),**accepts(bank,query)))
    guard('stage3_all_plants_before_single_eye_pass')
    x=np.array(read(R/'STAGE0.json')['eye_vector']);comparisons=[]
    for (ai,name),ref in refs.items(): comparisons.append(dict(arm=list(ARMS[ai]),cell=name,**rank(ref,x)))
    cells=[label(c) for c in GRID if disposition(c)=='run']
    union=[c for c in cells if any(r['accept'] for r in comparisons if r['cell']==c)]
    intersection=[c for c in cells if all(r['accept'] for r in comparisons if r['cell']==c)]
    def departure(name):
        c=next(c for c in GRID if label(c)==name);axes=sum(c[k]!=TARGETS[0][k] for k in ('layout','width','advance'))
        return axes,('regular','random','cluster').index(c['layout']),(3,0,5,8,12,20).index(c['width']),('one','constant','none').index(c['advance'])
    dump('EYE_COMPATIBILITY',dict(eye_vector=x.tolist(),comparisons=comparisons,compatible_union=union,
        compatible_all_arms=intersection,narrow_accepted='regular_W3_one' in union,
        nearest_compatible=min(union,key=departure) if union else None,
        C0nd_controls=controls,reference_arrays=manifests,eye_passes=1,key_fit=False,decoder=False,
        necessary_only=True,recovery_gate_credit=0))
    guard('stage3_complete')

def audit():
    """Independent direct complex-sum statistic and fixed-cloud rank checks."""
    guard('audit_before');npacket=0;maxerr=0.0;roundtrip_chars=0
    for path in sorted(G.glob('*_packet*.json')):
        p=read(path);ct=p['ciphertext'];pt=p['plaintext'];rs=p['readers'];moves=p['moves']
        # Track each card's position rather than pulling a deck array.
        pos={card:i for i,card in enumerate(p['key']['q'])}
        for row,text in zip(ct,pt):
            loc=pos.copy()
            for y,a in zip(row,text):
                assert loc[y]==rs[a]
                push={v:i for i,v in enumerate(moves[a])}
                loc={g:push[x] for g,x in loc.items()}
                roundtrip_chars+=1
        direct=[]
        for w in (24,48):
            events=[(ct[b][t],t) for b,t in CELLS if t<w]
            ex=collections.Counter(t%3 for y,t in events);ng=collections.Counter(y for y,t in events)
            obs=collections.Counter((y,t%3) for y,t in events)
            direct.append(math.fsum((obs[(y,r)]-n*ex[r]/len(events))**2/(n*ex[r]/len(events)) for y,n in ng.items() for r in range(3)))
            if w==48:
                angles=[complex(math.cos(-2*math.pi*28*t/N),math.sin(-2*math.pi*28*t/N)) for y,t in events]
                mu=sum(angles)/len(angles);sums=collections.defaultdict(complex)
                for (y,t),z in zip(events,angles):sums[y]+=z
                power=math.fsum(abs(sums[y]-n*mu)**2/n for y,n in ng.items())/(1-abs(mu)**2)
        error=float(np.max(abs(np.array([power,*direct])-vector(ct))));maxerr=max(maxerr,error)
        assert error<1e-9;npacket+=1
    cloud=np.load(G/'replay_s1_fi_T_regular_W3_one.npy')
    query=np.load(G/'replay_s2_fi_T_regular_W3_one.npy')[0]
    cloud=np.vstack((cloud,query));rr=[]
    for i in range(len(cloud)):rr.append(rank(np.delete(cloud,i,0),cloud[i]))
    assert sorted(r['rank'] for r in rr)==list(range(1,42))
    assert sum(r['accept'] for r in rr)==39
    # Changing input order cannot change a query's conformal rank.
    assert rank(cloud[:40],cloud[-1])['rank']==rank(cloud[:40][::-1],cloud[-1])['rank']
    dump('AUDIT',dict(passed=True,synthetic_packets=npacket,independent_position_characters=roundtrip_chars,
        independent_statistic_max_error=maxerr,fixed_cloud_accepted=39,fixed_cloud_total=41,
        fixed_cloud_ranks_exact_permutation=True,bank_order_invariant=True,eye_key_fit=False,eye_decoder=False))
    guard('audit_complete')

def details():
    """Describe the historical finite-bank failure without changing the vector."""
    guard('details_before');rows=[]
    for ai in range(4):
        for ti,c in enumerate(TARGETS):
            name=f'{ARMS[ai][0]}_{ARMS[ai][1]}_{label(c)}'
            oldbank=np.load(OG/f's1_{name}.npy');oldquery=np.load(OG/f's2_{name}.npy')
            freshbank=np.load(G/f'bank_size_ref_{name}.npy')
            def covariance(z):
                v=np.cov(z.T);return .95*v+.05*np.diag(np.diag(v))
            cov0,cov1=covariance(oldbank),covariance(freshbank)
            rows.append(dict(arm=list(ARMS[ai]),target=label(c),
                original_bank_vs_original_heldout=permutation(oldbank,oldquery,1296040000+ai*10+ti),
                original_bank_mean=oldbank.mean(0).tolist(),fresh200_bank_mean=freshbank.mean(0).tolist(),
                original_heldout_mean=oldquery.mean(0).tolist(),
                old_to_fresh_feature_variance_ratio=(np.diag(cov0)/np.diag(cov1)).tolist(),
                old_to_fresh_ellipsoid_volume_ratio=float(np.sqrt(np.linalg.det(cov0)/np.linalg.det(cov1))),
                original_heldout_old_bank=accepts(oldbank,oldquery),
                original_heldout_fresh200_bank=accepts(freshbank,oldquery)))
    dump('HISTORICAL_DIAGNOSIS',dict(rows=rows,descriptive_only=True,
        note='Historical40-vs40 mean tests describe the selected failure; fresh generator tests and predeclared coverage/book rules control the next-stage decision.'))
    guard('details_complete')

if __name__=='__main__':
    args=argparse.ArgumentParser();args.add_argument('stage',choices=['setup','stage0','stage1','freeze','pilot','main','audit','details']);a=args.parse_args()
    globals()[a.stage]()
