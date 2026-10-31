"""Final descriptive receipts, pending-table rebuild and owned-artifact checks."""
from runtime749 import *
from consumers749 import labels,table
import shutil,datetime

def pending(rows,ledger):
    lab=labels(rows,ledger);ts=table(rows)
    def summary(cell):
        t=next(x for x in ts if x['cell']==cell);med='unmeasured' if t['first_cpu'] is None else f"{t['first_cpu']:.3f}s"
        return f"{t['packets']} ran; {t['legal']} legal; {t['useful']} useful; median first CPU {med}; {t['capped']} capped"
    return f'''All seven constructor cells built legally, and no readable text appeared. The frozen synthetic audit returned {lab['shape']} and {lab['ladder']}, with no Eye input or recovery-gate credit; see [the report](../FIRST_CLASS_LADDER_20261030.md).

|Tier|Hypothesis|Expected observation / test|Result|Numerical receipt|
|---|---|---|---|---|
|1, weight0|Discovery survives N11/A4/m2/L137|Six fresh packets; first G_r≥98% and physical replay|UNCLEAR: {lab['shape']}|{summary('EYE')}|
|1, weight0|First-class ladder reaches N13/A3/m3/L640|Six fresh packets;720s inclusive caps|UNCLEAR: {lab['ladder']}|{summary('N13')}|
|1, weight0|Density/alphabet/m explain744 N fit|Frozen one-axis cells plus saved744 reference|UNCLEAR, descriptive|M3S4/D3 NOT_RUN; censored catalogues UNKNOWN|
'''

def main():
    rows=read('ROWS.json');checks=read('CONTROL_CHECKLIST.json');actual=labels(rows,checks);assert actual==read('FINAL_LABELS.json')
    byname={r['name']:r for r in checks['entries']}
    for name in ['BOOT_CALIBRATION.json','STATIC_TABLE_COPY.json','REALIZED_LENGTHS.json','CONSTRUCTOR_REJECTIONS.json']:
        byname[name]=dict(name=name,role='DESCRIPTIVE',status='LATE_DESCRIPTIVE',receipt=name,sha256=digest(ROOT/name))
    checks['entries']=list(byname.values());save('CONTROL_CHECKLIST.json',checks);assert labels(rows,checks)==actual
    text=pending(rows,checks);p=ROOT.parents[1]/'notes/pending/step749_IDEAS_ROWS.md';p.write_text(text)
    dest=ROOT/'generated/pending_table_rebuild';assert not dest.exists();dest.mkdir()
    for n in ['ROWS.json','CONTROL_CHECKLIST.json']:shutil.copyfile(ROOT/n,dest/n)
    again=pending(json.loads((dest/'ROWS.json').read_text()),json.loads((dest/'CONTROL_CHECKLIST.json').read_text()));(dest/'PENDING.md').write_text(again);assert again==p.read_text()
    save('PENDING_TABLE_REBUILD.json',dict(role='DESCRIPTIVE',status='LATE_DESCRIPTIVE',initially_empty=True,serialized_rows=True,markdown_bytes=True))
    bounds=[]
    for r in rows:
        if not r.get('output'):
            bounds.append(dict(tag=r['tag'],status='NOT_RUN',cnf_cpu=None,solve_cpu=None));continue
        out=read(r['output']);forced=bool(out.get('censored'));unresolved=r.get('unresolved_cpu',0);b={}
        for name in ['cnf_translation','solving']:
            known=r.get('layers',{}).get(name,{}).get('cpu',0)
            b[name]=[known,known+unresolved] if forced else [known,known]
        if out.get('calls')==0:b['solving']=[0,0]
        bounds.append(dict(tag=r['tag'],status=r['status'],whole_cpu=r['cpu'],active=r.get('active'),cnf_cpu=b['cnf_translation'],solve_cpu=b['solving'],kind='CONSERVATIVE_INTERVAL' if forced else 'CLOSED_LAYER_EXACT',calls=out.get('calls')))
    save('CPU_BOUNDS.json',dict(role='DESCRIPTIVE',status='LATE_DESCRIPTIVE',rule='Known closed layer CPU is the lower endpoint; all unresolved CPU is a conservative upper increment after forced termination. Explicit zero native solve calls implies zero solve-call CPU. No exact attribution is fabricated.',rows=bounds))
    # Verify the refreshed main document really is the rebuilt document.
    assert (ROOT/'generated/table_rebuild/REPORT.md').read_bytes()==(ROOT.parents[1]/'notes/FIRST_CLASS_LADDER_20261030.md').read_bytes()
    for n in ['VALIDATION.json','TABLE_REBUILD.json','FROZEN_CODE_AUDIT.json']:assert read(n)['status']=='PASS'
    # Every accepted production/pilot/control witness was independently replayed.
    assert read('VALIDATION.json')['physical_witnesses']+read('DELIVERY_CHECKS.json')['physical_extra_witnesses']==12
    assert len(read('VALIDATION.json')['seed_replays'])==8
    save('DELIVERY_READY.json',dict(status='PASS',labels=actual,production_witnesses=8,extra_witnesses=4,seed_replays=8,pending_rebuild=True,cpu_intervals=True,checkpoint=clock('delivery_ready')))
    print('Delivery checks PASS; 12 physical witnesses,8 seed replays,all rebuilds',flush=True)
if __name__=='__main__':main()
