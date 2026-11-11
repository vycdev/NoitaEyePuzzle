"""Independent Python replay of supplied-key packets, counts and hand-off."""
from pt1306_analyze import *

def verify_counts(prefix,n,indices,corpus,model):
    a=np.fromfile(str(prefix)+'.bin',dtype='<u2').reshape(-1,16,2);g=read(str(prefix)+'_aggregate.json');assert len(a)==n
    checks=[];hist=np.zeros((4,136,2),dtype=np.int64)
    for k in indices:
        file=Path(str(prefix)+f'_sample{k}.json');checks.append(replay_sample(file,corpus[k%2],model));s=read(file);cells=measure(s['ciphertext'],s['plaintext']);v=np.zeros((16,2),dtype=int)
        for r in cells:
            bs=[14,15] if r['already_tied'] else [14,0,r['run_bin']+1,r['distance_bin']+5,r['position_bin']+9,int(r['anchored_endpoint'])+12]
            for b in bs:v[b]+=[1,int(r['true'])]
            if not r['already_tied']:
                for fi,x in enumerate([r['run_length'],r['distance'],r['position'],int(r['anchored_endpoint'])]):hist[fi,x,int(r['true'])]+=1
        assert np.array_equal(v,a[k]),('COUNT_REPLAY',prefix,k)
    if len(indices)==n:assert np.array_equal(hist,np.array(g['hist'])),'HIST_REPLAY'
    for b in range(16):
        x=a[:,b,0].astype(np.int64);y=a[:,b,1].astype(np.int64)
        assert list(map(int,[x.sum(),y.sum(),x@x,y@y,x@y,(x>0).sum()]))==g['bins'][b]
    h=np.array(g['hist']);assert np.all(h.sum(axis=1).sum(axis=1)==g['bins'][0][0]);assert np.all(h[:,:,1].sum(axis=1)==g['bins'][0][1])
    return checks

def run():
    clock('verification_before')
    for p in read(R/'PINS.json')+read(R/'CODE_FREEZE.json')['pins']:assert pin(ROOT/p['path'])==p,('PIN',p['path'])
    c=corpora();checks=[];scalar_rows=0
    for phase,law,lang,model,n in [('stage0',law,'en','T4',3) for law in LAWS]+[('pilot',law,lang,model,10) for law in ('L1249','W8','C0nd') for lang in ('en','fi') for model in ('P','T4')]+[('main',m['law'],m['language'],m['source'],m['N']) for m in read(R/'MAIN_MANIFEST.json')]:
        pre=G/f'{phase}_{law}_{lang}_{model}_0';indices=list(range(n)) if phase!='main' else [0,1]
        checks.extend(verify_counts(pre,n,indices,c[lang],model));scalar_rows+=n
    soft=read(R/'SOFT_TIES.json');hard=read(R/'HARD_TIES.json');cal=read(R/'CALIBRATION.json');p=read(R/'PILOT.json');lookup={(r['index'],r['bin']):r for r in cal['rows']}
    for cell in soft['cells']:
        for r in cell['models']:
            model=soft['models'][r['model']]
            if cell['already_tied']:assert r['precision']==1 and r['working95']==[1,1]
            else:
                name=BIN_NAMES[cell['run_bin']+1] if p['backoff_use_run_bin'][model['law']][cell['run_bin']] else BIN_NAMES[0]
                old=lookup[r['model'],name];assert r['precision']==old['true']/old['agree'] and r['working95']==old['working95'] and r['estimator_bin']==name
        for plus in (False,True):
            selected=[r for r in cell['models'] if soft['models'][r['model']]['retained'] or (plus and soft['models'][r['model']]['heavier_probe'])]
            assert min(r['precision'] for r in selected)==cell['robust_precision_with_W16' if plus else 'robust_precision']
    assert [v['id'] for v in soft['cells'] if v['hard']]==[v['id'] for v in hard['cells']]
    assert all(v['left_class']==v['right_class'] for v in hard['cells'])
    # Independent graph traversal of the random control, rather than DSU.
    br=geometry()['S3'];ci={tuple(c):k for k,g in enumerate(br['classes']) for c in g};groups=collections.Counter((v['i'],v['j'],v['distance_bin']) for v in hard['cells']);rng=random.Random(1306030000000);reds=[]
    for trial in range(1000):
        graph=collections.defaultdict(set)
        for (i,j,binid),n in groups.items():
            d=opening(i,j);lo,hi=[(1,4),(5,15),(16,31),(32,135)][binid]
            positions=list(range(d+lo,min(d+hi+1,L[i],L[j])))
            for t in rng.sample(positions,n):
                a,b=ci[i,t],ci[j,t];graph[a].add(b);graph[b].add(a)
        seen=set();reduction=0
        for a in graph:
            if a in seen:continue
            stack=[a];seen.add(a);count=0
            while stack:
                a=stack.pop();count+=1
                for b in graph[a]:
                    if b not in seen:seen.add(b);stack.append(b)
            reduction+=count-1
        reds.append(reduction)
    control=read(R/'CLASS_CONTROL.json');assert dict(collections.Counter(reds))=={int(k):v for k,v in control['random_histogram'].items()}
    assert 100*(sum(r<0 for r in reds)+.5*sum(r==0 for r in reds))/len(reds)==control['percentile_midrank']
    dump('REPLAY',dict(passed=True,independent_source_key_roundtrip_and_physical_packets=len(checks),characters=len(checks)*1027,all_native_scalar_packets=scalar_rows,binary_moment_checks=scalar_rows and 16*6*(5+12+54),pilot_feature_histograms=12,main_second_book_replays=54,all98_per_model_precision_rows=True,hard_indexing_and_threshold=True,random_controls_graph_replayed=1000,historical_and_frozen_pins_unchanged=True,working95_note='Kish/Wilson working intervals are not a simultaneous or exact finite-sample coverage theorem. No independent 98-tie correctness claim is made.',samples=checks))
    clock('verification_checkpoint',packets=len(checks),scalar_packets=scalar_rows,controls=1000)
if __name__=='__main__':run()
