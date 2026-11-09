"""Prospective complete fault pilot and fresh structural controls.

The first diagnostic pilot used only a cheap square witness, which missed
faults. Those receipts remain exploratory. This fresh pilot uses complete
finite assignment enumeration before its new200-case validation cohort.
"""
from ck1225_dihedral import *
GROUPS=[('C83',[83]),('D83',[83]),('C41_42',[41,42]),('C27_28_28',[27,28,28]),('IDENTITY',[1]*83),('MULTIPLY',[1,82]),('TWO_CYCLE',None)]
def count(mm,group,lens,cap=30):
    if group=='IDENTITY':return (1 if all(g==h for m in mm for g,h in m.items())else 0),dict(method='Literal identity')
    if group=='D83':aa,r=dihedral_assignments(mm,cap_seconds=cap)
    else:aa,r=assignments(mm,lens,cap_seconds=cap)
    return len(aa),r
def fault(mm,a):
    bad=[m.copy()for m in mm];lens=a['lens'];inv={g:z for z,g in enumerate(a['names'])};big=max(lens);off=sum(lens[:lens.index(big)]);kk=[g for g in sorted(bad[0])if off<=inv[g]<off+big]
    if big==1:kk=sorted(bad[0])
    assert len(kk)>=2;g,h=kk[:2];bad[0][g],bad[0][h]=bad[0][h],bad[0][g]
    return bad,dict(window=0,swapped_inputs=[g,h],largest_orbit=big,law='Swap two images after the planted window transport on its largest orbit. For orbit length>2 this is outside that cyclic group; forD83 one transposition is outside the83-point dihedral group. Identity is corrupted directly.',scope='Map-table fault only, not a ciphertext mutation across overlapping windows.')
def main():
    clock('stage2_complete_pilot_start');assert read(R/'TRANSPORT_ORACLE1225.json')['status']=='PASS'
    freeze=dict(utc=utc(),code=[pin(ROOT/('scripts/'+p))for p in ('ck1225_transport.py','ck1225_dihedral.py','ck1225_validate.py','ck1225_transport_qa.py')],oracle=pin(R/'TRANSPORT_ORACLE1225.json'),groups=GROUPS,pilot_per_language=20,pilot_required_detected=18,validation_per_language=100,budget='Stage2ends2026-11-09T10:56:15Z; per exact count30s; cap or incomplete count is UNKNOWN, never a false exclusion.',seeds=dict(pilot=[1262530000,1262536439],validation=[1262570000,1262576199]),source_pins=pin(R/'SOURCES1225.json'),correction='The preliminary diagnostic200-case panels and weak square-only fault counts were generated before the full fault pilot. They are exploratory implementation checks, preserved without regrading. This prospective pilot precedes all new validation draws.',no_owner_recovery_credit=True)
    dump('TRANSPORT_VALIDATION_FREEZE1225',freeze);dump('RESERVATIONS_SUPPLEMENT1225',dict(utc=utc(),validation=[1262570000,1262576199],fresh=True,reason='New validation cohort after complete fault pilot; the earlier diagnostic order is preserved as a deviation.',initial_tail_family_seed_spill='Preliminary TWO_CYCLE seeds1262520000..1262520199 lay in the reserved fault range, not the narrower transport range; no seed or packet collision occurred.'))
    checkpoint('stage2 freeze complete fault pilot after finite oracle');pushed('TRANSPORT_VALIDATION_FREEZE1225')
    rows=[]
    for j,(group,lens0) in enumerate(GROUPS):
        clock('full_pilot:'+group);pil=[]
        for i in range(40):
            lens=lens0 if lens0 else [1+i%41,82-i%41];lang=('EN','FI')[i%2];seed=1262530000+j*1000+i;ct,a=plant(lang,seed,lens);mm=mapset(ct);bad,fc=fault(mm,a)
            try:n,cc=count(bad,group,lens);detected=n==0;status='EXACT'
            except RuntimeError as ex:n=None;cc=dict(reason=str(ex));detected=False;status='UNKNOWN'
            ip=G/f'inputs/fresh_fault_{group}_{i}.json';write(ip,dict(maps=bad,language=lang,seed=seed,fault=fc))
            pil.append(dict(i=i,language=lang,detected=detected,admissible_count=n,status=status,packet=pin(ip),counter=cc));clock('fault:'+group)
        detected={lang:sum(x['detected']for x in pil if x['language']==lang)for lang in ('EN','FI')};passed=min(detected.values())>=18
        write(G/f'outputs/fresh_fault_{group}.json',pil);rec=dict(group=group,pilot=dict(detected=detected,status='PASS'if passed else'FAIL',receipt=pin(G/f'outputs/fresh_fault_{group}.json')))
        print('FULLFAULT',group,detected,flush=True)
        rr=[]
        if passed:
            for i in range(200):
                clock('validation:'+group)
                if dt.datetime.now(dt.timezone.utc)>=dt.datetime.fromisoformat('2026-11-09T10:56:15+00:00'):
                    rec['external_blocker']='Stage2 45minute time limit';break
                lens=lens0 if lens0 else [1+i%41,82-i%41];lang=('EN','FI')[i%2];seed=1262570000+j*1000+i;ct,a=plant(lang,seed,lens);mm=mapset(ct)
                try:n,cc=count(mm,group,lens);assert n>0;status='SURVIVES_EXACT_COUNT'
                except RuntimeError as ex:n=None;cc=dict(reason=str(ex));status='SURVIVES_KNOWN_WITNESS_COUNT_UNKNOWN'
                inv={g:z for z,g in enumerate(a['names'])}
                for w,m in enumerate(mm):
                    p=permutation(lens,a['window_powers'][w]);assert all(p[inv[g]]==inv[h]for g,h in m.items())
                ip=G/f'inputs/fresh_{group}_{i}.json';ap=G/f'answers/fresh_{group}_{i}.json';write(ip,dict(ct=ct,maps=mm,language=lang,seed=seed));write(ap,a)
                rr.append(dict(i=i,language=lang,status=status,admissible_count=n,assignment_bits=math.log2(n)if n else None,packet=pin(ip),answer=pin(ap),counter=cc))
        write(G/f'outputs/fresh_{group}.json',rr);counts=[r['admissible_count']for r in rr if r['admissible_count']is not None]
        rec['plants']=dict(total=len(rr),survive=len(rr),exact_counts=len(counts),count_range=[min(counts),max(counts)]if counts else None,bits_range=[math.log2(min(counts)),math.log2(max(counts))]if counts else None,receipt=pin(G/f'outputs/fresh_{group}.json'))
        rows.append(rec);dump('VALIDATION_PROGRESS1225',dict(utc=utc(),rows=rows));print('FRESH',group,rec['plants'],flush=True)
    dump('VALIDATION1225',dict(utc=utc(),rows=rows,source_prior='All validation draws are fresh; alias families share the stated structural-law panel. These are copy-transport controls, not full-host recovery or an owner gate.'))
if __name__=='__main__':main()
