"""Seal closed delivery outputs; exclude only this supervisor's live tiny log."""
import json,hashlib
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text())
def write(p,obj):p.write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
def main():
    old=ROOT/'GENERATED_MANIFEST.json'
    preserved=ROOT/'generated/DELIVERY_MANIFEST_V1_SELF_LOG_SAMPLE.json'
    if preserved.exists():raise RuntimeError('delivery correction already retained')
    preserved.write_bytes(old.read_bytes())
    runtime=[read(p) for p in sorted(ROOT.glob('RUNTIME_*.json'))]
    assert all(r['status']=='PASS' and r['owned_children_started']==r['owned_children_collected'] for r in runtime)
    measured=sum(r['inclusive_cpu_seconds'] for r in runtime)
    entries=[];excluded='generated/delivery_seal.log'
    for p in sorted((ROOT/'generated').rglob('*')):
        rel=str(p.relative_to(ROOT))
        if not p.is_file() or rel==excluded:continue
        data=p.read_bytes();entries.append({'path':rel,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
    manifest={'ignored':True,'entries':entries,'total_bytes':sum(e['bytes'] for e in entries),
              'excluded_live_nonbulk_log':excluded,'first_manifest_retained':str(preserved.relative_to(ROOT)),
              'reason':'first manifest sampled its own live delivery log; science/data unchanged',
              'regeneration':'REPRODUCE.md; frozen A/B/spec; every scientific row retained'}
    write(old,manifest)
    # Verify each sealed entry immediately; no selected subset of the bulk.
    for e in entries:
        data=(ROOT/e['path']).read_bytes()
        assert len(data)==e['bytes'] and hashlib.sha256(data).hexdigest()==e['sha256']
    result={'status':'PASS','utc':datetime.now(timezone.utc).isoformat(),
            'scientific_decision':'ENCODER_COMPLETE','delivery_manifest_corrections':1,
            'scientific_repairs':0,'scientific_failed_attempts':0,
            'completed_supervised_children_before_this_seal':len(runtime),
            'completed_measured_inclusive_CPU_before_this_seal':measured,
            'CPU_charge_preparation':30,'CPU_allowance_delivery_git':60,
            'CPU_tail_allowance_per_launcher':1,'CPU_seal_allowance':2,
            'conservative_inclusive_CPU_charge':measured+30+60+len(runtime)+1+2,
            'CPU_limit':600,'bulk_manifest_entries':len(entries),'bulk_bytes':manifest['total_bytes'],
            'all_bulk_hashes_verified':True,'only_live_nonbulk_log_excluded':excluded,
            'freeze_commit':'70fe5fdae01c8f4471ea6a2df997fffdc5c02e4c',
            'freeze_utc':'2026-11-01T09:57:50Z','science_end_utc':'2026-11-01T10:00:35.439378Z'}
    assert result['conservative_inclusive_CPU_charge']<600
    write(ROOT/'DELIVERY_FINAL.json',result)
    print(json.dumps(result),flush=True)
if __name__=='__main__':main()
