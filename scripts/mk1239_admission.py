"""Synthetic admission, full finite alias census, timing and pre-gate freeze."""
from mk1239_models import *
def keytable(d):
    disk('table:'+d['name']);p=G/'outputs'/(d['name']+'.namings.bin');t=time.monotonic();subprocess.run([str(G/'decoder'),'table',str(d['recipe']),'0',str(d['count']),str(p)],check=True);data=p.read_bytes();assert len(data)==83*d['count'];seen={};aliases=0
    for k in range(d['count']):
        s=data[k*83:(k+1)*83];assert sorted(s)==list(range(83))
        if s in seen:aliases+=1
        else:seen[s]=k
    return dict(nominal=d['count'],distinct_namings=len(seen),aliases=aliases,alias_bits=math.log2(len(seen)),paid_upper_bits=math.log2(d['count']),table=pin(p),seconds=time.monotonic()-t)
def prepare():
    setup();clock('stage1_prepare');pushed('RESERVATIONS1239');ds=designs();aud=[]
    for path in ['notes/IDEAS.md','data/research-map.json']:
        text=(ROOT/path).read_text()
        for term in [d['name'] for d in ds]+['Klein','Fisher-Yates','short key','seeded','Thue','Fibonacci','LFSR','residue']:
            hits=list(re.finditer(re.escape(term),text,re.I));aud.append(dict(path=path,term=term,count=len(hits),contexts=[text[max(0,m.start()-60):m.end()+130] for m in hits[:2]]))
    prior=['notes/MARATHON107_20261108.md']+['notes/MARATHON'+str(i)+'_20261109.md' for i in range(108,112)];persona=[]
    for path in prior:
        text=(ROOT/path).read_text().lower()
        for p in PERSONAS:assert p.lower() not in text;persona.append(dict(path=path,persona=p,occurrences=0))
    dump('NOVELTY1239',dict(utc=utc(),personas=PERSONAS,persona_checks=persona,designs=12,new_compositions=8,extensions=4,audit=aud,qualification='Eight scoped structured-naming/Klein-host compositions; generic seed shuffles, arithmetic namings, LFSRs, rational sorting and permutations are established primitives. The four generic naming recipes are extensions. All twelve share one physical action host, not twelve independent mechanisms. Earlier66/67/69 and986/989 restrict different action/copy geometries; old aligned-copy claims do not prove actualS3compatibility.'))
    dump('ADMISSION_FREEZE1239',dict(utc=utc(),designs=ds,n=200,languages=['EN','FI alternating'],seed=1239001000000,code=[pin(ROOT/'scripts'/p) for p in ('mk1239_common.py','mk1239_models.py','mk1239_native.cpp','mk1239_admission.py')],rule='For each design,200 independently seeded full physical witnesses must survive the adapted exact admission chain and both roots, and200prefix+200copy faults must die. Positive generator uses fresh iid inner letters under the disclosed late neutral-word/copy grammar, conditioning only on the stated physical facts:83labels,maxcount<=35,18actualS3isomorphs and nonliteral spans,17nonliteral entries,exactopenings/mask,nodoubles. Maximum500draws/case. This artificial source is for mechanical admission, never credited as natural recovery.',adapters='UNARY_SCREEN1100: construct cross-body adjacent-clock occupied-image witness F; no universal clean-bank premise assumed. Label-invariant: all27emissions distinct, all729adjacent-action combinations avoid doubles, exact83site reachability, actualS3pattern bijections. CORESCREEN1133 and MASKSAT1133: model-specific stronger full known-key chronological witnesses satisfy actual copy and exact49mask constraints; no transplant of unrelated old state envelopes. R and ownS3 root implementations are extracted unchanged from corrected1233; full candidate re-encryption is also checked.',nulls='For every positive, same exact protected-shuffle kernel as1233 preserves openings,mask,histograms,actualS3blocks,borders and entries; compare descriptive features. Equal-size fresh wrong-key random source packets are physically legal under the design. Exact1230Eyeparents are pinned but not read until a gate passes.',Eye_bytes=0))
    checkpoint('freeze twelve short-key designs and synthetic admission controls')
def main():
    setup();pushed('ADMISSION_FREEZE1239');clock('stage1_admission');rows=[];start=time.monotonic()
    # Import only the pure protected-null kernel; no legacy module initializer.
    import mk1239_common as C
    defs('scripts/m111_1233_bridge_admission.py',{'shuffle'});shuffle=C.shuffle
    for d in designs():
        clock('admission:'+d['name']);assert time.monotonic()-start<3600;keys=keytable(d);records=[];prefix=copy=0;unary=None;maxdraw=0;totaldraw=0;null_changes=[]
        for j in range(200):
            seed=1239001000000+d['index']*100000+j*500;key=random.Random(str(seed)+':key').randrange(d['count']);sig=sigma(d,key)
            for attempt in range(500):
                p=source(d,seed+attempt,lang='EN' if j%2==0 else 'FI',iid=True);ct=encode(d,sig,p['plaintext']);m=bridge_metrics(ct,p['plaintext'])
                if m['physical']:break
            else:raise RuntimeError('PHYSICAL_ADMISSION_CONSTRUCTION_CAP')
            totaldraw+=attempt+1;maxdraw=max(maxdraw,attempt+1)
            assert rootR(d,ct)['status']==rootOwn(d,ct)['status']=='SURVIVES';assert independent_decode(d,sig,ct)==p['plaintext']
            f=[row.copy() for row in ct];f[1][0]=next(g for g in range(83) if g not in (ct[1][0],ct[1][1]));assert rootR(d,f)['status']=='REJECTS';prefix+=1
            w=windows()[0];x=ct[w['i']][w['start']:w['end']];y=ct[w['j']][w['other_start']:w['other_end']];pair=next(((u,v) for u in range(len(x)) for v in range(u+1,len(x)) if x[u]==x[v]),None);bad=[r.copy() for r in ct];b=w['j']
            if pair:
                u,v=pair;pos=w['other_start']+v;used={bad[b][pos],bad[b][pos-1],bad[b][pos+1]};bad[b][pos]=next(g for g in range(83) if g not in used)
            else:bad[b][w['other_start']+3]=y[0]
            assert rootOwn(d,bad)['status']=='REJECTS';copy+=1
            if unary is None:
                hit=next(((a,b,t) for a in range(9) for b in range(9) if a!=b for t in range(1,49) if ct[a][t-1]==ct[b][t]),None)
                if hit:unary=dict(case=j,bodies=hit[:2],clocks=[hit[2]-1,hit[2]],glyph=ct[hit[0]][hit[2]-1])
            nc,cert=shuffle(ct,seed+100000000);assert rootOwn(d,nc)['status']=='SURVIVES';null_changes.append(cert['changes']);records.append(dict(seed=seed,attempt=attempt,key=key,R='SURVIVES',S3='SURVIVES',mask=m['mask'],strict=m['strict'],labels=m['labels'],max_count=m['max_count'],null=cert))
            if j==0:
                write(G/'answers'/('development_'+d['name']+'.json'),p|dict(key=key,sigma=sig,ct=ct));timing=scan(d,ct,'price_'+d['name'],count=min(d['count'],16384));forecast=timing['seconds']/timing['count']*d['count'];assert independent_decode(d,sig,ct)==p['plaintext']
        aa=bridge_actions(d['law']);assert all(a[0]!=a[1][z] for a in aa for z in range(27));assert max(images(d['law']))==(1<<83)-1
        bulk=G/'outputs'/('admission_'+d['name']+'.json');write(bulk,records);admitted=bool(unary and forecast<=2700 and keys['paid_upper_bits']<=44)
        row=dict(name=d['name'],admitted=admitted,positives=200,R_survive=200,S3_survive=200,CORESCREEN_full_witness=200,MASKSAT_full_witness=200,UNARY=unary,prefix_fault_deaths=prefix,copy_fault_deaths=copy,draws=totaldraw,maxdraw=maxdraw,nulls=200,null_changes=[min(null_changes),max(null_changes)],key_census=keys,price=timing,forecast_seconds=forecast,receipt=pin(bulk));rows.append(row);dump('ADMISSION_PROGRESS1239',dict(utc=utc(),rows=rows));print('ADMISSION',d['name'],admitted,'distinct',keys['distinct_namings'],'price',forecast,flush=True)
    dump('ADMISSION1239',dict(utc=utc(),rows=rows,admitted=[r['name'] for r in rows if r['admitted']],seconds=time.monotonic()-start,Eye_reads=0));checkpoint('complete short-key admission, exact aliases and measured prices')
if __name__=='__main__':globals()[sys.argv[1]]()
