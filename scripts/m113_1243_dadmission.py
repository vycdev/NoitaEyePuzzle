"""Model-specific exact admission witnesses and independent scalar controls."""
from m113_1243_dengine import *
import m113_1243_dreadability as rb
def controls():
    setup();pushed('MARATHON1243');clock('native_controls_start');disk('native_controls');rows=[]
    for d in designs():
        for j in range(4):
            seed=1243009000000+d['index']*100+j;ct,meta=header(seed);p=[random.Random(str(seed)+':payload').randrange(27)for _ in range(len(data_cells(d['recipe']))-checks(d['recipe']))]
            # A separate source stream is advanced for every symbol.
            rng=random.Random(str(seed)+':distinct_payload');p=[rng.randrange(27)for _ in p]
            key=17+j*13;ct=encode(d['recipe'],key,p,ct);r=census(d,ct,'oracle_'+str(d['index'])+'_'+str(j),first=0,count=64)
            assert r['status']=='COMPLETE';native=read(ROOT/r['output']['path'])['legal'];expected=[]
            for k in range(64):
                a=decode(d['recipe'],k,ct)
                if a['status']=='LEGAL':expected.append(dict(key=k,plaintext=a['plaintext']))
            assert native==expected and any(x['key']==key and x['plaintext']==p for x in native)
            for x in native:assert encode(d['recipe'],x['key'],x['plaintext'],ct)==ct
            rows.append(dict(design=d['name'],case=j,key=key,keys_checked=64,legal=len(native),receipt=r))
    dump('NATIVE_CONTROLS1243',dict(utc=utc(),cases=len(rows),complete_key_trials=len(rows)*64,rows=rows,status='PASS',independence='Python scalar forward encoder/decoder versus compiled complete chronological decoder; no actual input. Shared specification, distinct implementations.'))
    dump('IMPLEMENTATION_FREEZE1243',dict(utc=utc(),native=pin(ROOT/'scripts/m113_1243_native.cpp'),engine=pin(ROOT/'scripts/m113_1243_dengine.py'),admission=pin(Path(__file__)),controls=pin(R/'NATIVE_CONTROLS1243.json'),selection='Lowest integer legal key is the sole selected recovery output; retain all full legal texts. Every readable null candidate fails gate, independently of selected key.',field_legality='Every visible reference field satisfying R and ownS3 structural facts is legal; graph-colouring is only a public-field sampling prior. Its759visible symbols have at most759log2(83)=4838.52bits of public field entropy, not hidden fitted parameters. All are supplied verbatim to decoder and no prose is claimed at those cells.264..268characters are recovered, not1027.',time='Stage1 start is formal MARATHON1243 freeze; all controls/admission/framing must finish within60minutes of that freeze. Stage0b per-generator framing is evaluated immediately after admission because admitted designs were not known earlier. No additional Eye calibration.',code_change='Implementation and serialization, plus source/dictionary caches; no change to physical model, key counts, caps,12rootcells, seeds or success rule.'))
    checkpoint('native controls and concrete implementation freeze before admission plants')
def faulty(ct):
    a=[r.copy()for r in ct];a[1][0]=next(v for v in range(83)if v not in(a[0][0],a[1][1]));assert rootR(a)['status']=='REJECTS'
    b=[r.copy()for r in ct];w=skeleton()['windows'][0];xs=ct[w['i']][w['start']:w['end']];ys=ct[w['j']][w['other_start']:w['other_end']]
    pair=next(((u,v)for v in range(len(xs))for u in range(v)if xs[u]==xs[v]),None)
    if pair:
        u,v=pair;t=w['other_start']+v;row=b[w['j']];old=row[t];row[t]=next(g for g in range(83)if g not in {old,row[t-1],row[t+1]})
    else:
        u,v=next((u,v)for v in range(2,len(xs)-1)for u in range(v-1)if ys[u]not in(ys[v-1],ys[v+1]));b[w['j']][w['other_start']+v]=ys[u]
    assert rootS3(b)['status']=='REJECTS';return a,b
def main():
    setup();pushed('IMPLEMENTATION_FREEZE1243');clock('stage1_admission_start');disk('stage1_admission');rb.prepare();rows=[];framing=[]
    frozen=dt.datetime.fromisoformat(read(R/'MARATHON1243.json')['utc']);stage_limit=frozen+dt.timedelta(minutes=60)
    for d in designs():
        clock('admission:'+d['name']);disk('admission:'+d['name']);rr=[];up=None;maximum=0;labels=[]
        for j in range(200):
            assert dt.datetime.now(dt.timezone.utc)<stage_limit,'STAGE1_60_MIN_LIMIT'
            seed=1243009100000+d['index']*10000+j;ct,meta=header(seed);p,prov=rb.natural(('EN','FI')[j%2],(j//2)%2,'development',len(data_cells(d['recipe']))-d['checks'],seed)
            key=random.Random(str(seed)+':independent_key').randrange(d['count']);ct=encode(d['recipe'],key,p,ct)
            a=rootR(ct);b=rootS3(ct);a0=decode(d['recipe'],key,ct,12);q=decode(d['recipe'],key,ct)
            assert a['status']==b['status']=='SURVIVES'and a0['status']=='ROOT_SURVIVES'and q['status']=='LEGAL'and q['plaintext']==p
            assert encode(d['recipe'],key,q['plaintext'],ct)==ct
            f,g=faulty(ct);assert rootR(f)['status']=='REJECTS'and rootS3(g)['status']=='REJECTS'
            counts=collections.Counter(sum(ct,[]));labels.append(len(counts));maximum=max(maximum,max(counts.values()))
            if up is None:
                hit=next(((a,b,t)for a in range(9)for b in range(9)if a!=b for t in range(1,49)if ct[a][t-1]==ct[b][t]),None)
                if hit:up=dict(case=j,bodies=list(hit[:2]),clocks=[hit[2]-1,hit[2]],glyph=ct[hit[0]][hit[2]-1])
            rr.append(dict(case=j,seed=seed,key=key,source=prov,header=meta,R=a['status'],S3=b['status'],root12=a0['status'],exact_replay=True,prefix_fault=rootR(f),copy_fault=rootS3(g),plaintext=p,ct=ct))
        path=G/'answers'/('admission_'+d['name']+'.json');write(path,rr)
        assert up is not None
        known=sum(actual_S3(c['ct'])['status']=='SURVIVES'for c in rr)
        stats=dict(name=d['name'],index=d['index'],admitted=known==200,actual_S3_survive=known,expanded_window_count=25,positives=200,R_survive=200,S3_survive=200,keyed_root_survive=200,exact_full_witnesses=200,prefix_fault_deaths=200,copy_fault_deaths=200,unary_occupied_image=up,label_count_range=[min(labels),max(labels)],max_glyph_count=maximum,receipt=pin(path),source_characters=len(p),model_adapters='UNARY_SCREEN1100 occupied-image witness; label-invariant R/S3 equality/inequality tests,27distinct readers and causal neighbour exclusion,83symbol reach via first-reader ranks. CORESCREEN1133/MASKSAT1133 by stronger complete physical witnesses under this redundant-code framing, not a deck envelope.')
        rows.append(stats);dump('ADMISSION_PROGRESS1243',dict(utc=utc(),rows=rows));print('ADMITTED',d['name'],len(p),min(labels),maximum,flush=True)
        fs=[]
        for j in range(20):
            seed=1243009250000+d['index']*1000+j;p,prov=rb.natural(('EN','FI')[j%2],(j//2)%2,'development',len(data_cells(d['recipe']))-d['checks'],seed);ct,_=header(seed);key=random.Random(str(seed)+':key').randrange(d['count']);ct=encode(d['recipe'],key,p,ct);q=decode(d['recipe'],key,ct);assert q['plaintext']==p
            rng=random.Random(str(seed)+':random');null=[rng.randrange(27)for _ in p];fs.append(dict(case=j,language=('EN','FI')[j%2],source=prov,A27=rb.score(q['plaintext']),random_A27=rb.score(null),lexical=rb.lexical(q['plaintext']),random_lexical=rb.lexical(null)))
        framing.append(dict(name=d['name'],n=20,source_characters=len(p),unedited_source=True,generator_accepted=sum(x['A27']['accepted_v3']for x in fs),random_accepted=sum(x['random_A27']['accepted_v3']for x in fs),lexical_natural=sum(x['lexical']['screen_readable']for x in fs),lexical_random=sum(x['random_lexical']['screen_readable']for x in fs),rows=fs));dump('A27_FRAMING1243',dict(utc=utc(),baseline=read(R/'A27_FRAMING1243_BASELINE.json'),designs=framing,interpretation='Unchanged full1027thresholds are misframed at264..268payloadcharacters. Report every legal text; do not use A27 acceptance alone as readability or gate credit. The reference field is cipher redundancy, not projected plaintext.'))
    dump('ADMISSION1243',dict(utc=utc(),rows=rows,admitted=[d['name']for d in rows if d['admitted']],seconds_since_freeze=(dt.datetime.now(dt.timezone.utc)-frozen).total_seconds(),Eye_parent_bytes=0));clock('stage1_complete');checkpoint('stage1 twelve admissions and A27 framing complete')
if __name__=='__main__':controls()if len(sys.argv)>1 and sys.argv[1]=='controls'else main()
