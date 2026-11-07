"""Frozen exact free-naming legality and censored first-death horizon ranks."""
from pg1178_eye import *

def main():
    clock('stageF_start');check_pins();assert not (R/'FREEZE1178F.json').exists()
    freeze=dict(design='POLEFIX17',route='EXACT_FREE_NAMING_LEGALITY',packet_sha256=PACKET_SHA,framing='Same933/959 nine reset bodies; first symbol dropped',cap_full_seconds=900,all_full_packets=['eye','parent0','parent1','conditioned0','conditioned1','iid0','iid1'],parent_seeds=[1178300002,1178300003],conditioned_seeds=[1178600000,1178600001],iid_seeds=[1178650000,1178650001],prefix_horizons=[98,255,512,768],prefix_cap_seconds=30,first_death_rule='D is the first concatenated prefix length with no legal free-naming key. SAT at h proves D>h; exact UNSAT at h proves D<=h. CAPPED gives no bound. Report interval-censored D and conservative rank intervals, never treat a capped horizon as death.',detector=detector_ready(),solver=pin(ROOT/'scripts/np1174_solver.py'),pins=pin(R/'PINS1178.json'),crib=None,selection='Unchanged1174 first witness, no source/language ranking',prior_exposure='All9structural facts known; this is legality compared with equal-budget controls, not a held-out prediction or a fitted Eye language run',workers=2,threads=1,resource_cap_gib=6,unrun='Each900s full call launched only while a complete cap plus180s closeout reserve fits hard3.5h limit. Unrun entries remain UNRUN_TIME_LIMIT. Full calls precede optional prefix ranks.',scripts=[pin(p) for p in sorted((ROOT/'scripts').glob('pg1178_*')) if p.suffix in ('.py','.cpp')])
    write(R/'FREEZE1178F.json',freeze);commit=checkpoint('FREEZE1178F before free naming Eye legality import')
    ct=import_once('stageF',commit);parents=strict_parents(ct,freeze['parent_seeds'],'legality')
    packets=[('eye',ct)]+[(f'parent{i}',a) for i,a in enumerate(parents)]
    for cond in (True,False):
        seeds=freeze['conditioned_seeds'] if cond else freeze['iid_seeds']
        for i,seed in enumerate(seeds):
            a=nulls.random_packet(seed,cond);assert a==nulls.random_packet(seed,cond)
            packets.append((('conditioned' if cond else 'iid')+str(i),a))
    write(G/'inputs/LEGALITY_PACKETS1178.json',[dict(kind=k,ct=a) for k,a in packets]);rows=[]
    for h in [1027]+freeze['prefix_horizons']:
        cap=900 if h==1027 else 30
        for offset in range(0,7,2):
            clock('stageF_pair_before',horizon=h,offset=offset)
            pair=packets[offset:offset+2]
            if remaining()<cap+195:
                rows += [dict(kind=k,horizon=h,cap=cap,status='UNRUN_TIME_LIMIT') for k,a in pair]
            else:
                calls=pair_calls([dict(name='POLEFIX17',ct=solver.prefix(a,h)) for k,a in pair],[f'legality_{k}_{h}' for k,a in pair],cap)
                for (kind,a),(o,r) in zip(pair,calls):
                    r.update(kind=kind,horizon=h,cap=cap);rows.append(r);returned_text(o,r,kind,f'legality_{kind}_{h}')
            write(R/'EYE_LEGALITY1178.json',dict(rows=rows))
        clock('stageF_horizon_complete',horizon=h);checkpoint('stageF equal budget legality horizon '+str(h))
    bounds=[]
    for kind,a in packets:
        rr=[r for r in rows if r['kind']==kind];sat=[r['horizon'] for r in rr if r['status']=='SAT'];unsat=[r['horizon'] for r in rr if r['status']=='UNSAT']
        lower=max(sat,default=0)+1;upper=min(unsat,default=None)
        bounds.append(dict(kind=kind,first_death_lower=lower,first_death_upper=upper,scope='Exact satisfiability certificates only; unspecified upper means right-censored'))
    for x in bounds:
        lo=x['first_death_lower'];hi=x['first_death_upper']
        x['rank_lower']=1+sum(y['first_death_upper'] is not None and y['first_death_upper']<lo for y in bounds if y is not x)
        x['rank_upper']=7-sum(hi is not None and y['first_death_lower']>hi for y in bounds if y is not x)
    write(R/'FIRST_DEATH_RANKS1178.json',dict(rows=bounds,interpretation='Rank1 is earliest infeasibility. Overlapping/censored intervals do not order packets or establish an Eye-specific anomaly.'))
    clock('stageF_complete');checkpoint('stageF legality and interval censored first death ranks')
if __name__=='__main__':main()
