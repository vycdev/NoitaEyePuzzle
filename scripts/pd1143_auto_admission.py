"""Ordered PHASEDRIVE admission, including unchanged COUNTGATE1141."""
from pd1143_drive_source import *
from pd1143_countgate import admission_report
from pd1143_power_solver import solve_power as solve
import ctypes

def metrics_prepare():
    global METRICS
    METRICS=ctypes.CDLL(str(G/'metrics.dylib'));METRICS.cy_metrics.argtypes=[ctypes.c_void_p]*3+[ctypes.c_int,ctypes.c_void_p]
def measures(ct):
    from pd1143_admission import structural,arr
    out=(ctypes.c_int*(8+len(COPIES)))();assert METRICS.cy_metrics(arr(sum(ct,[])),arr(L),arr(sum(map(list,COPIES),[])),len(COPIES),out)==0
    return structural(ct)|dict(zip(['detected','non_identity','merged','closures','raw_closures','noncommuting','defined_comparisons','copies_found'],map(int,out[:8])))
defs(ROOT/'scripts/cy1135_measure.py',{'invariant_checks'},globals())

def freeze():
    clock('stage2_proposal_freeze_before')
    ledger=[ROOT/'notes/IDEAS.md',ROOT/'data/research-map.json',ROOT/'notes/MARATHON96_20261106.md']
    texts={str(p.relative_to(ROOT)):p.read_text() for p in ledger}
    terms=['ciphertext-driven','plaintext-driven','autokey','repeat-event','phase palette','copy-aligned','independent dials']
    hits={q:[dict(path=p,count=len(re.findall(re.escape(q),s,re.I))) for p,s in texts.items() if re.search(re.escape(q),s,re.I)] for q in terms}
    from pd1143_models import descriptor
    allbanks=[bank(i) for i in range(28)]
    orbits=[min(tuple(sorted((u*x+v)%83 for x in B)) for u in range(1,83) for v in range(83)) for B in allbanks]
    assert len(set(orbits))==len(orbits),'AFFINE_DUPLICATE_BANK'
    write(R/'NOVELTY_DRIVE1143.json',dict(designs=12,new_complete_rules=12,reviewed=[pin(p) for p in ledger],terms=hits,distinct_bank_affine_orbits=28,scope='Local complete rule novelty only. All12 public banks lie outside the16 earlier affine bank orbits; finite-feedback and autokey are old primitives. No claim of global invention. C/E collapse to a fixed post49 substitution on the declared noecho plants; those variants are not independent phase evidence.'))
    descriptions=[]
    for d in DESIGNS:
        descriptions.append(d|dict(phase_rule=['last earlier normalized glyph pair equality; lag2 equality; triple run; weighted adjacent-pair equalities','previous source rank; previous+2*second previous;3*previous+1; previous XOR second previous','cumulative sum of the four corresponding repeat triggers modulo49'][['C','P','E'].index(d['source'])],transport='Equal source suffixes give identical phase after1/2 source characters for P, then identical raw output and fixed chart transport. C/E noecho source makes every feedback trigger0 by induction, giving fixed post49 substitution transport at every copied position.',opening_prior='Clock t for0..48, post49 finite text clock. No54/57/60or50/52/...copy origin in this encoder. Known source copy geometry remains in source constructor.'))
    write(R/'PROPOSALS_DRIVE1143.json',dict(status='FROZEN_BEFORE_DEVELOPMENT',designs=descriptions,phase_sources=['earlier normalized ciphertext','earlier plaintext autokey','repeat-event cumulative clock'],paid_keys='Exactly49independentF83dials, all reached in the opening49. Namingfixed. Every output alphabet has exactly27images.',source='pd1143_drive_source.py: one book/key draw, seeded permutation of verbatim windows. Preserve known openings/copy source equality. P clocks active; C/E require no source lag1/2 repeats after49 and thus freeze. Accept only source inequalities and no emitted adjacent doubles, never flatness/recovery/domain scores.',development_seeds='1143240000+100*index+case0/1; knownTRAIN11/84, not owner gate books',admission_order=['COUNTGATE1141 unchanged','1100F existential witness','1054 unchanged two development packets','own exact first49 universal decision','projected full49mask witness'],ranking='First8 admitted in the frozen interleaved C,P,E catalogue order; no refill after power results.',random_horizon_budget='64 paired seeded strings/design, at most30wall seconds/string for P,10seconds per CP call; exact death only if bracket closes; unknown is disclosed and never UNSAT.',pilot='2 fully unknown plants1143100000+100*index+case;4strictnulls1143150000+100*index+case;10seconds/call, CP-SAT one thread. Nulls must actually differ within testedH.',owner_gate='Every FULL_POWERED gets4new cases1143400000..3 plus1143450000..3; inputs sealed before solve; outputs sealed before separate grading. >=3/4 at98% plus literal equivalence, exact re-encryption; no readable matchednull.',code=[pin(ROOT/'scripts'/n) for n in ['pd1143_drive_models.py','pd1143_drive_source.py','pd1143_drive_admission.py','pd1143_countgate.py']]))
    checkpoint('stage2 freeze twelve text clocks source contracts and prospective ranking')

def horizon(d,row,audit):
    if d['source']!='P':return first_death(d,row)
    # Monotone exact full-prefix feasibility, bracketed by literal solver calls.
    started=time.monotonic();lo=49;hi=len(row)+1;calls=[]
    for h in [len(row)]:
        out=solve(d,[row[:h]],seconds=10);calls.append(dict(h=h,status=out['status']))
        if out['status']=='UNSAT':hi=h
        elif out['status']=='SAT':audit.append(dict(status='SURVIVES_1027',calls=calls));return None
        else:audit.append(dict(status='WALL',calls=calls));return None
    while hi-lo>1 and time.monotonic()-started<30:
        mid=(lo+hi)//2;o=solve(d,[row[:mid]],seconds=min(10,max(.01,30-(time.monotonic()-started))));calls.append(dict(h=mid,status=o['status']))
        if o['status']=='UNSAT':hi=mid
        elif o['status']=='SAT':lo=mid
        else:break
    audit.append(dict(status='EXACT_DEATH' if hi-lo==1 else 'WALL',last_sat=lo,first_proved_unsat=hi,calls=calls))
    return hi if hi-lo==1 else None

def run():
    clock('stage2_admission_before');metrics_prepare();reports=read(R/'COUNTGATE_AUTO_DRIVE1143.json')['reports'] if (R/'COUNTGATE_AUTO_DRIVE1143.json').exists() else [];rows=read(R/'ADMISSION_PROGRESS_AUTO_DRIVE1143.json')['rows'] if (R/'ADMISSION_PROGRESS_AUTO_DRIVE1143.json').exists() else []
    for d in DESIGNS:
        if any(x['id']==d['id'] for x in rows):continue
        clock('stage2_auto_design_before',design=d['id']);audit=[];P=d['period'];cache={}
        def query(x):
            k=tuple(x)
            if k not in cache:cache[k]=horizon(d,x,audit)
            return cache[k]
        reaches=[len({chart(b)[(bank(d['bank_recipe'])[a]+k)%83] for a in range(27)}) for b in range(9) for k in range(83)]
        r=admission_report(label=d['id'],mechanical_count=83**P,naming_count=1,alias_classes=83**P,reach=reaches,first_death=query,seed_base=1143200000+1000*d['index'],proof=dict(paid='All49 independent dials each reached at openingclockj; no unused padding.',reach='For fixed key and every reachable history, the current phase is decided from earlier data; translation and body chart bijections give27 distinct output images.',aliases='Different dialj changes fixed source rank0 at openingclockj. Thus all-text key alias classes are singletons.',expectation='Every fixed key accepts the next iid uniform glyph with probability27/83 conditional on its legal prefix; sum over keys. Does not require independent keys.'))
        r['bounded_horizon_audit']=audit;r['unknown_wall_horizons']=sum(a['status']=='WALL' for a in audit);r['none_means']='See per-call audit: WALL and actual survives1027 are distinct; no unproved death is credited.';reports.append(r)
        row=dict(id=d['id'],source=d['source'],countgate=r['admitted'],cases=[])
        if not r['admitted']:row.update(verdict='COUNTGATE_REJECT',kill=['expectations']);rows.append(row);continue
        key=[0]*P;key[0]=key[1]=(-bank(d['bank_recipe'])[0])%83
        assert encode(d,key,[[0],[0,0]])[0][0]==encode(d,key,[[0],[0,0]])[1][1]
        row['F1100']=dict(admits_F=True,source_rank=0,clocks=[0,1],same_glyph=0,independent_dials=[0,1])
        for case,bid in enumerate([11,84]):
            seed=1143240000+100*d['index']+case;key=key_draw(d,seed);pt,prov=source(d,key,(G/f'books/TRAIN{bid}.txt').read_text()[:25000],seed)
            p=G/f'answers/drive_development_{d["id"]}_{case}.json'
            if pt is None:write(p,dict(design=d,key=key,seed=seed,provenance=prov));row['cases'].append(dict(case=case,status=prov['status'],artifact=pin(p)));continue
            ct=encode(d,key,pt);assert literal(d,key,pt)==ct;ms=measures(ct);checks=invariant_checks(ms)
            activity=[]
            for b,rr in enumerate(pt):
                hist=rr if d['source']=='P' else [raw(g,b,t) for t,g in enumerate(ct[b])]
                activity.extend(driven_phase(d,b,t,hist) for t in range(49,len(rr)))
            write(p,dict(design=d,key=key,seed=seed,plaintext=pt,ciphertext=ct,provenance=prov,metrics=ms,checks=checks))
            row['cases'].append(dict(case=case,status='WITNESS',artifact=pin(p),metrics=ms,checks=checks,post49_distinct_phases=sorted(set(activity)),nonzero_phase_visits=sum(x!=0 for x in activity)))
        bad=sorted({k for c in row['cases'] for k,v in c.get('checks',{'source':False}).items() if not v})
        if bad:row.update(verdict='1054_SOURCE_CONTRACT_REJECT',kill=bad)
        else:
            row['own_exact49']=dict(status='UNIVERSALLY_SAT',construction='Set dialt=ct[t]-B[0] for t0..48; each free. No Eye glyph needed.')
            pt=[[0]*49,[0 if x else 1 for x in MASK]];key=[0]*P;ct=encode(d,key,pt);assert [a==b for a,b in zip(*ct)]==MASK
            p=G/f'outputs/drive_mask_{d["id"]}.json';write(p,dict(plaintext=pt,key=key,ciphertext=ct));row['masksat']=dict(status='SAT',witness=pin(p));row.update(verdict='ADMITTED',kill=[])
        rows.append(row);print('DRIVE_ADMISSION',d['id'],row['verdict'],row['kill'],flush=True)
        write(R/'COUNTGATE_AUTO_DRIVE1143.json',dict(reports=reports,frozen_rule='E49>=1 and Eclasses1027<=1e-6',synthetic_only=True))
        write(R/'ADMISSION_PROGRESS_AUTO_DRIVE1143.json',dict(rows=rows))
    admitted=[r['id'] for r in rows if r['verdict']=='ADMITTED'];selected=admitted[:8]
    write(R/'KILL_TABLE_AUTO_DRIVE1143.json',dict(proposed=12,new_complete=12,rows=rows,admitted=admitted,selected=selected,ranking='First8 admitted frozen interleaved C/P/E catalogue, no refill.',source_failure_scope='1054 rejects this fixed source contract only. C/E freeze on declared noecho plants. Not a universal cipher exclusion.'))
    clock('stage2_complete',proposed=12,admitted=len(admitted),selected=selected)
    checkpoint('stage2 exact countgate twelve-design kill table before any new power pilot')
if __name__=='__main__':run()
