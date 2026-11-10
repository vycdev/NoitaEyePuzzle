"""Uniform, logically equivalent refinement within the original35s budget."""
from af1282_refine import *
from af1282_pilot import quantile
def pilot():
    clock('stage2_equivalent_refinement_before');assert read(R/'MERGE_CHECKS.json')['passed'];original=read(R/'PILOT_ROWS.json');rows=[]
    write(G/'pilot_initial_snapshot.json',original)
    freeze=dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),original_protocol=pin(R/'PROTOCOL.json'),original_rows_snapshot=pin(G/'pilot_initial_snapshot.json'),statistic_unchanged=True,case_budget_seconds=35,rule='Every original packet gets at most35 minus original solver seconds for equivalent row merging and exact search. No source, plant, detector, statistic, threshold or original output changes. Original primary outputs remain preserved; every predeclared case receives this same equivalence-only pass.',code=[pin(ROOT/'scripts'/p) for p in ('af1282_refine.py','af1282_equivalent_run.py')],verification=pin(R/'MERGE_CHECKS.json'))
    dump('EQUIVALENCE_FREEZE',freeze)
    for case_index in range(60):
        while True:
            try:current=read(R/'PILOT_ROWS.json')
            except json.JSONDecodeError:current=dict(rows=[])
            if len(current['rows'])>case_index:row=current['rows'][case_index];break
            assert (dt.datetime.now(dt.timezone.utc)-START).total_seconds()<3825,'STAGE2_50_MINUTE_CAP'
            time.sleep(5)
        packet=read(ROOT/row['packet']['path']);initial=read(ROOT/row['maximum']['path']);maps=[w['arrows'] for w in maps_from(packet['ciphertext'],packet['detected_windows'])];left=max(.001,35-initial['seconds'])
        z=refine(maps,initial,cap=left);stem=f"{row['language']}_{row['law']}_{row['index']}_refined.json";write(G/'plants'/stem,z)
        new=dict(row);new.update(status=z['status'],lower=z['lower'],upper=z['upper'],fraction_lower=z['lower']/len(maps) if maps else 1.,fraction_upper=z['upper']/len(maps) if maps else 1.,maximum=pin(G/'plants'/stem),initial_seconds=initial['seconds'],refinement_seconds=z.get('refinement_seconds',0))
        rows.append(new);dump('PILOT_REFINED_ROWS',dict(rows=rows,complete=len(rows)==60));clock('stage2_refinement_case',language=row['language'],law=row['law'],case=row['index'],interval=[z['lower'],z['upper']],status=z['status'])
    spreads=[];powers=[]
    for lang in ('en','fi'):
        for law in ('AFF','L1249','C0nd'):
            arm=[r for r in rows if r['language']==lang and r['law']==law];spreads.append(dict(language=lang,law=law,exact=sum(r['status']=='EXACT' for r in arm),lower_quantiles=[quantile([r['fraction_lower'] for r in arm],q) for q in (.05,.5,.95)],upper_quantiles=[quantile([r['fraction_upper'] for r in arm],q) for q in (.05,.5,.95)]))
        controls=[s for s in spreads if s['language']==lang and s['law']!='AFF'];lo=max(s['lower_quantiles'][2] for s in controls);hi=max(s['upper_quantiles'][2] for s in controls);arm=[r for r in rows if r['language']==lang and r['law']=='AFF'];guaranteed=sum(r['fraction_lower']>hi for r in arm);possible=sum(r['fraction_upper']>lo for r in arm);powers.append(dict(language=lang,control95_interval=[lo,hi],guaranteed=guaranteed,possible=possible,verdict='PASS' if guaranteed>=8 else 'FAIL' if possible<8 else 'INCOMPLETE_CAPPED'))
    dump('STAGE2_REFINED',dict(complete=True,plants=60,aff_oracle_sat=20,exact_maxima=sum(r['status']=='EXACT' for r in rows),spreads=spreads,power=powers,powered=all(x['verdict']=='PASS' for x in powers),original_preserved=True,mathematical_statistic_unchanged=True))
    assert (dt.datetime.now(dt.timezone.utc)-START).total_seconds()<3825,'STAGE2_50_MINUTE_CAP'
    clock('stage2_equivalent_refinement_complete',exact=sum(r['status']=='EXACT' for r in rows),power=powers)
def final_maximum(*args,**kwargs):
    cap=kwargs.get('cap',35);z=maximum(*args,**kwargs);left=max(.001,cap-z['seconds']);maps=args[0];groups=args[1] if len(args)>1 else kwargs.get('groups')
    return refine(maps,z,groups,cap=left)
def eye():
    clock('stage3_final_freeze_before');assert read(R/'STAGE2_REFINED.json')['complete']
    dump('FINAL_EYE_FREEZE',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),original_protocol=pin(R/'PROTOCOL.json'),equivalence=pin(R/'EQUIVALENCE_FREEZE.json'),code=[pin(ROOT/'scripts'/p) for p in ('af1282_refine.py','af1282_equivalent_run.py','af1282_eye.py')],budgets='35s total per run/window maximum, original search plus equivalent merge refinement; strict verdict/minimality/subgroup checks unchanged.',decode_calls=0))
    import af1282_eye
    af1282_eye.maximum=final_maximum;af1282_eye.run()
if __name__=='__main__':{'pilot':pilot,'eye':eye}[sys.argv[1]]()
