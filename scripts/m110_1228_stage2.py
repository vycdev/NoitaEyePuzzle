"""Frozen1216 admissions, physical witnesses, and disclosed Eye root screen."""
from m110_1228_root import *
import numpy as np
NAMS=NAMES;F=FORKS;E=EDGES
CELLS=np.asarray(eligible(9,F,E));AA,BB,TT,DD=CELLS.T
AD=read(ROOT/'results/marathon108_1216_20261109/ADMISSION_FREEZE1216.json')
TARGET=np.asarray(AD['targets']);ORDER=AD['features']
COPIES=[(a,ALIGN[a],b,ALIGN[b],34) for group in (range(3),range(3,9)) for a,b in itertools.combinations(group,2)]
defs(ROOT/'scripts/ac1217_stage2.py',{'feats','mask','physical_metrics'},globals())
def freeze():
    setup();clock('stage2_freeze');pushed('MARATHON1228')
    dump('ROOT_FREEZE1228',dict(utc=utc(),marathon=pin(R/'MARATHON1228.json'),stage2=pin(Path(__file__)),root=pin(ROOT/'scripts/m110_1228_root.py'),source=pin(ROOT/'scripts/m110_1228_sources.py'),models=pin(ROOT/'scripts/m110_1228_models.py'),
        Eye_access='One disclosed Stage2cohort Eye+the8pinned1222/1224parents. Geometry byte read is here, after pushed freeze. All12root screens are diagnostic; failed admission prevents retention regardless of root outcome.',
        admission=AD,features=ORDER,targets=TARGET.tolist(),physical_cap=60,root_positive_controls=200,
        root_rule='Exactly reachable unary images, source-class rank intersections and Hall naming matching. Necessary relaxation; each rejected orientation has a literal cell/tie certificate. No full-window map extension.'))
    checkpoint('stage2 freeze admission root and physical layout access')
def physical_layout(eye):
    x=read(ROOT/'data/derived/messages.json');msgs=x['messages'];coords=[];rows=[];identical=[]
    for b,name in enumerate(NAMES):
        m=msgs[name];tri=m['trigrams'];assert len(tri)==L[b]+1
        seen=set()
        for j,tr in enumerate(tri):
            assert tr['index']==j
            assert m['values'][j]==tr['value']
            for (r,c),digit in zip(tr['coordinates'],tr['digits']):
                assert (r,c) not in seen and m['rows'][r][c]==digit;seen.add((r,c))
        assert len(seen)==sum(map(len,m['rows']))
        coords.append([t['coordinates'] for t in tri[1:]]);rows.append(list(map(len,m['rows'])))
        identical.append(m['values'][1:]==eye[b])
    # Geometry ownership follows canonical trigram index, not digit label.
    assert all(identical),'CANONICAL_BODY_PACKET_LAYOUT_MISMATCH'
    p=G/'inputs/physical_layout.json';write(p,dict(names=NAMES,physical_row_lengths=rows,body_trigram_coordinates=coords,drop=1))
    dump('PHYSICAL_LAYOUT1228',dict(utc=utc(),source=pin(ROOT/'data/derived/messages.json'),artifact=pin(p),row_lengths=rows,canonical_order=NAMES,body_lengths=L,canonical_ciphertext_matches=identical,fit_parameters=0))
def verify_parents(packets):
    old=read(ROOT/'results/marathon109_1222_20261109/PARENTS1222.json');assert old['all_invariants_verified']
    eye=packets[0][1];rows=[]
    for (name,ct),cert in zip(packets[1:],old['certificates']):
        flat=sum(ct,[]);checks=dict(lengths=list(map(len,ct))==L,labels=set(flat)==set(range(83)),no_doubles=all(a!=b for r in ct for a,b in zip(r,r[1:])),
            histograms=all(collections.Counter(a)==collections.Counter(b) for a,b in zip(eye,ct)),
            forks=all(next((t for t,(x,y) in enumerate(zip(ct[a],ct[b])) if x!=y),min(L[a],L[b]))==f for (a,b),f in F.items()),
            S3_isomorphs=all(pattern(ct[w['i']][w['start']:w['end']])==pattern(ct[w['j']][w['other_start']:w['other_end']]) for w in s3()['windows']),
            historical_certificate=cert['label']=='NULL_CERTIFIED' and all(cert['checks'].values()))
        assert all(checks.values()),(name,checks);rows.append(dict(parent=name,checks=checks,mask_diagnostic=mask(ct),packet=pin(Path(read(R/'PINS1228.json')['parents_metadata_only'][len(rows)]['path']))))
    dump('PARENTS1228',dict(utc=utc(),status='PASS',parents=rows,builder_pins=pin(ROOT/'scripts/efrt959_nulls.py'),inherited_certificate=pin(ROOT/'results/marathon109_1222_20261109/PARENTS1222.json'),reuse='Exactly8parents used1222/1224; no regeneration, no new claimed sample.'))
def unary_witness(d):
    histories={0:[]};prev=None
    for t in range(49):
        if t in boundaries(d,0):histories={0:next(iter(histories.values()))}
        occupied={};nxt={}
        for s,h in histories.items():
            for a in range(27):
                g=emit(d,0,0,t,s,a);occupied.setdefault(g,h+[a]);nxt.setdefault(advance(d,0,t,s,a),h+[a])
        if prev is not None and (common:=prev.keys()&occupied.keys()):
            g=min(common);pt=[prev[g],occupied[g]];ct=encode(d,0,list(range(83)),pt)
            assert ct[0][-1]==ct[1][-1]
            p=G/f'outputs/unary_{d["name"]}.json';write(p,dict(plaintext=pt,ciphertext=ct,clock_pair=[t-1,t],glyph=g))
            return dict(status='WITNESS',clock_pair=[t-1,t],artifact=pin(p))
        prev=occupied;histories=nxt
    return dict(status='NO_WITNESS_KEY0',exclusion=False)
def physical_witness(d,cap=60):
    tick=time.monotonic();rng=random.Random(1228660000+d['index']);k,sig=draw(1228665000+d['index'],d)
    # S3classes fix exactly the committed equality source contract. Remaining
    # source characters are free; this is a physical, not a language witness.
    owner={(b,t):(b,t) for b,n in enumerate(L) for t in range(n)}
    for cl in s3()['classes']:
        for b,t in cl:owner[b,t]=tuple(cl[0])
    roots=sorted(set(owner.values()));v={x:rng.randrange(27) for x in roots}
    def evaluate():
        pt=[[v[owner[b,t]] for t in range(n)] for b,n in enumerate(L)];checksums(d,pt)
        if any(len({pt[b][t] for b,t in cl})!=1 for cl in s3()['classes']):return 100000,pt,None,None
        ct=encode(d,k,sig,pt);m=physical_metrics(ct);actual=sum(pattern(ct[w['i']][w['start']:w['end']])==pattern(ct[w['j']][w['other_start']:w['other_end']]) for w in s3()['windows'])
        bad=sum(a==b for r in ct for a,b in zip(r,r[1:]));badfork=sum(next((t for t,(x,y) in enumerate(zip(ct[a],ct[b])) if x!=y),min(L[a],L[b]))!=f for (a,b),f in F.items())
        badmask=sum((a==b)!=want for a,b,want in zip(ct[0][:49],ct[1][:49],MASK))
        score=bad+4*(83-m['labels'])+10*badfork+5*badmask+8*(18-m['isomorphs'])+8*(18-actual)+sum(max(0,x-35) for x in collections.Counter(sum(ct,[])).values())
        return score,pt,ct,m|dict(actual_S3_isomorphs=actual)
    cur=evaluate();best=cur[0];steps=0;last_disk=tick
    while time.monotonic()-tick<cap:
        if time.monotonic()-last_disk>=30:
            assert disk('physical_running:'+d['name'],False)>=3*1024**3,'BELOW_3_GiB'
            last_disk=time.monotonic()
        if cur[0]==0:
            assert replay(d,k,sig,cur[1])==cur[2]
            p=G/f'answers/physical_{d["name"]}.json';write(p,dict(plaintext=cur[1],ciphertext=cur[2],key=k,sigma=sig))
            return dict(status='WITNESS',seconds=time.monotonic()-tick,steps=steps,metrics=cur[3],artifact=pin(p))
        x=rng.choice(roots);old=v[x];v[x]=rng.randrange(27);nxt=evaluate();temp=1.5*(1-steps%400/400)+.1
        if nxt[0]<=cur[0] or rng.random()<math.exp(max(-100,(cur[0]-nxt[0])/temp)):cur=nxt
        else:v[x]=old
        best=min(best,cur[0]);steps+=1
    return dict(status='UNKNOWN_CONSTRUCTION_CAP',seconds=time.monotonic()-tick,steps=steps,best_score=best,current_metrics=cur[3],family_exclusion=False)
def main():
    setup();clock('stage2_start');start=min(x['charged_awake_seconds'] for x in (json.loads(s) for s in (R/'CLOCK1228.jsonl').read_text().splitlines()) if x['stage']=='stage2_start');pushed('MARATHON1228');pushed('ROOT_FREEZE1228');disk('stage2_start')
    packets=load_packets();physical_layout(packets[0][1]);verify_parents(packets);ds=designs();ads=[];roots=[]
    for i,d in enumerate(ds):
        clock('admission:'+d['name']);disk('admission:'+d['name']);rec=dict(name=d['name'],languages={})
        for li,lang in enumerate(('EN','FI')):
            vals=[];masks=[]
            for j in range(200):
                if j%50==0:assert clock('admission_draw')-start<2100;disk('admission_draw')
                seed=1228000000+i*1000+li*200+j;pt,_=source_packet(lang,seed,book=book(lang,'panel',j));checksums(d,pt);k,sig=draw(seed+500000,d);ct=encode(d,k,sig,pt)
                assert replay(d,k,sig,pt)==ct
                vals.append(feats(ct));masks.append(mask(ct))
            a=np.asarray(vals);lo,hi=np.quantile(a,[.025,.975],axis=0,method='inverted_cdf');ok=bool(np.all((lo<=TARGET)&(TARGET<=hi)));inside=np.all((lo<=a)&(a<=hi),axis=1)
            p=G/f'outputs/admission_{d["name"]}_{lang}.json';write(p,dict(features=vals,masks=masks))
            rec['languages'][lang]=dict(n=200,joint_pass=int(np.sum(inside&masks)) if ok else 0,mask_pass=sum(masks),target_misses=[ORDER[z] for z in range(13) if not lo[z]<=TARGET[z]<=hi[z]],bands=list(map(list,zip(lo.tolist(),hi.tolist()))),bulk=pin(p))
        rec['unary']=unary_witness(d);rec['physical']=physical_witness(d,60)
        cc=read(R/'COUNTING1228.json')['rows'][i];rec['counting']=cc['passes_counting'] or cc['literal_exemption']
        rec['admitted']=rec['counting'] and rec['unary']['status']=='WITNESS' and rec['physical']['status']=='WITNESS' and all(x['joint_pass']>=10 for x in rec['languages'].values())
        ads.append(rec);dump('ADMISSION_PROGRESS1228',dict(rows=ads));print('ADMISSION',d['name'],rec['admitted'],[(lang,x['joint_pass'],x['target_misses']) for lang,x in rec['languages'].items()],rec['physical']['status'],flush=True)
        ctrl=[]
        for j in range(200):
            if j%20==0:assert clock('root_positive')-start<2100;disk('root_positive')
            lang=('EN','FI')[j%2];pt,_=legal_source(d,lang,1228100000+i*1000+j,iid=True);k,sig=draw(1228190000+i*1000+j,d);ct=encode(d,k,sig,pt)
            rr,dom=keyroot(d,k,ct);inv={g:z for z,g in enumerate(sig)}
            assert rr['status']=='SURVIVES' and all((dom[g]>>inv[g])&1 for g in dom),(d['name'],j,rr)
            z=root(d,ct);assert z['status']=='SURVIVES',(d['name'],j,z)
            ctrl.append(dict(case=j,key=k,unknown=z['status'],true_inverse_preserved=True))
        p=G/f'outputs/root_controls_{d["name"]}.json';write(p,ctrl);rows=[]
        for name,ct in packets:
            assert clock('root:'+d['name']+':'+name)-start<2100;disk('root:'+name);rr=root(d,ct,all_keys=True)
            p1=G/f'outputs/root_{d["name"]}_{name}.json';write(p1,rr);rows.append(dict(packet=name,status=rr['status'],seconds=rr['seconds'],keys=rr['keys_tested'],first_death=next((x for x in rr['rows'] if x.get('constraint')),None),artifact=pin(p1)))
        eye=rows[0]['status'];parents=collections.Counter(x['status'] for x in rows[1:]);contrast=(eye=='SURVIVES' and parents['REJECTS']>=6) or (eye=='REJECTS' and parents['SURVIVES']>=6)
        roots.append(dict(name=d['name'],admitted=rec['admitted'],route=d['route'],Eye=eye,parents=dict(parents),EYE_CONTRAST1228=contrast,controls=200,control_artifact=pin(p),packets=rows))
        dump('ROOT_PROGRESS1228',dict(rows=roots));print('ROOT',d['name'],eye,dict(parents),flush=True)
    eligible=[x for x in roots if x['admitted'] and x['route']!='c'];rank={'SURVIVES':0,'UNKNOWN':1,'REJECTS':2}
    ranked=sorted(eligible,key=lambda x:(rank[x['Eye']],next(d['paid_mechanical_bits']+d['paid_naming_bits'] for d in ds if d['name']==x['name']),next(i for i,d in enumerate(ds) if d['name']==x['name'])))
    retained=[] if eligible and all(x['Eye']=='REJECTS' for x in eligible) else [x['name'] for x in ranked[:3]]
    dump('ADMISSION1228',dict(utc=utc(),rows=ads,admitted=[x['name'] for x in ads if x['admitted']]))
    dump('EYE_CONTRAST1228',dict(utc=utc(),rows=roots,retained=retained,EYE_CONTRAST1228=any(x['EYE_CONTRAST1228'] for x in roots),disclosed_calibration=True))
    dump('DEATH_CERTIFICATES1228',dict(rows=[dict(name=x['name'],death=x['packets'][0]['first_death'],one_line=x['name']+': '+str(x['packets'][0]['first_death'])) for x in roots if x['Eye']=='REJECTS']))
    dump('STAGE2_1228',dict(utc=utc(),seconds=clock('stage2_complete')-start,proposed=len(ds),admitted=len(eligible),retained=retained,positive_controls=2400))
    checkpoint('stage2 bilingual admission 2400 positive roots and Eye contrast')
if __name__=='__main__':globals()[sys.argv[1]]()
