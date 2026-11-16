#!/usr/bin/env python3
"""Audit task-owned receipts and emit compact regeneration manifests."""
import collections
import datetime as dt
import hashlib
import json
from pathlib import Path
import sys
sys.dont_write_bytecode=True
from oc1342_sources import ROOT, OUT, checkpoint

def pin(p):
    b=p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())

def main():
    pilot=json.loads((OUT/'pilot.json').read_text())
    rows=pilot['rows']+json.loads((OUT/'actual_pair.json').read_text())['rows']
    assert collections.Counter(r['mode'] for r in rows)==dict(single=42,pair=22,actual_pair=22)
    assert len({r['tag'] for r in rows})==86
    clocks=[json.loads(x) for x in (OUT/'checkpoints.jsonl').read_text().splitlines()]
    stage2_end=next(r for r in reversed(clocks) if r['stage']=='actual_pair_complete')
    charged_start=dt.datetime.fromisoformat('2026-11-16T22:48:41+00:00')
    stage2_seconds=(dt.datetime.fromisoformat(stage2_end['utc'])-charged_start).total_seconds()
    assert stage2_seconds<=3600
    per=[]
    for mode in ['single','pair','actual_pair']:
        for norm in ['letters','space']:
            r=[x for x in rows if x['mode']==mode and x['normalization']==norm]
            tr=[x for x in r if x['kind']=='true'];wr=[x for x in r if x['kind']=='wrong']
            tf=sum(x['status']=='FEASIBLE' for x in tr);rejected=sum(x['status']=='REJECTED' for x in wr)
            per.append(dict(mode=mode,normalization=norm,true_total=len(tr),true_feasible=tf,wrong_total=len(wr),wrong_rejected=rejected,wrong_rejection_rate=rejected/len(wr) if wr else None,GO=bool(tr and wr) and tf==len(tr) and rejected>=.9*len(wr),statuses=dict(collections.Counter(x['status'] for x in r))))
    GO_single=all(r['GO'] for r in per if r['mode']=='single')
    GO_pair=all(r['GO'] for r in per if r['mode']=='pair')
    GO_actual_pair=all(r['GO'] for r in per if r['mode']=='actual_pair')
    calls=[json.loads(x) for x in (OUT/'calls.jsonl').read_text().splitlines()]
    assert all(c['reaped'] for c in calls)
    assert all(c['status']!='FEASIBLE' or c['witness_checked'] for c in calls)
    assert not GO_single and not GO_pair and not GO_actual_pair,'GO would need a separately frozen actual-input protocol, not an automatic Eye loader'
    fixed=[c for c in calls if c['tag'].endswith('_full_witness')]
    assert len(fixed)==18 and all(c['status']=='FEASIBLE' for c in fixed)
    prefix_proofs=[]
    for row in rows:
        if row['status']!='REJECTED':continue
        packet=json.loads((ROOT/'generated/oc1342/inputs'/(row['tag']+'.json')).read_text())
        proof=None
        for i in range(len(packet['crib'])):
            for j in range(i+1,len(packet['crib'])):
                for t,(x,y) in enumerate(zip(packet['crib'][i],packet['crib'][j])):
                    if x is None or y is None or x!=y:break
                    if packet['ciphertext'][i][t]!=packet['ciphertext'][j][t]:
                        proof=dict(messages=[i,j],position_zero_based=t,necessary_equality='Identical known plaintext prefix with shared reset and key must emit identical ciphertext prefix')
                        break
        prefix_proofs.append(dict(tag=row['tag'],certificate=proof,independent_of_SMT=proof is not None))
    (OUT/'prefix_rejection_certificates.json').write_text(json.dumps(prefix_proofs,indent=2)+'\n')
    protocols=[json.loads((OUT/f).read_text()) for f in ['protocol.json','prepilot_correction.json']]
    correction=json.loads((OUT/'control_correction.json').read_text())
    expected={r['path']:r['sha256'] for r in protocols[1]['files'] if r['path'].endswith('oc1342_model.py')}
    expected[correction['current_driver']['path']]=correction['current_driver']['sha256']
    assert pin(ROOT/correction['preserved_driver']['path'])['sha256']==correction['preserved_driver']['sha256']
    assert all(pin(ROOT/p)['sha256']==h for p,h in expected.items())
    actual_freeze=json.loads((OUT/'actual_pair_protocol.json').read_text())
    assert pin(ROOT/'scripts/oc1342_actual_pair.py')['sha256']==actual_freeze['driver_sha256']
    net=[]
    for p in sorted((ROOT/'generated/oc1342/cache').glob('*.json')):
        try:m=json.loads(p.read_text())
        except (ValueError,UnicodeError):continue
        if isinstance(m,dict) and 'requested_utc' in m and 'url' in m:
            if 'path' in m:assert pin(ROOT/m['path'])['sha256']==m['sha256']
            net.append({k:m.get(k) for k in ['url','final_url','requested_utc','status','bytes','sha256','path','error']})
    net.sort(key=lambda r:r['requested_utc'])
    diffs=[(dt.datetime.fromisoformat(b['requested_utc'])-dt.datetime.fromisoformat(a['requested_utc'])).total_seconds() for a,b in zip(net,net[1:])]
    audit=dict(status='PASS',pilot_cells=len(rows),per_normalization=per,single_GO=GO_single,pair_GO=GO_pair,actual_pair_GO=GO_actual_pair,Eye_cells=0,all_recorded_children_reaped=True,recorded_calls=len(calls),fixed_key_controls=len(fixed),fixed_key_feasible=sum(c['status']=='FEASIBLE' for c in fixed),preserved_partial_prefix_controls=[c for c in calls if c['tag'].endswith('_fixed')],first_precheck_crashed_child='tiny00 reaped but not included in calls; preserved input and exception log; no benchmark credit',network_GET_units=len(net),network_min_spacing_seconds=min(diffs),web_search_spacing='Not certified; batched search backend timing unavailable',exact_frozen_model_hashes_preserved=True,new_Eye_facts=0,source_scope='One exact long interview; one matching primary rune-promo candidate; one raw-event parent locator. No new verified Eye statement, key, language, length or move.',limitations=['Frozen30s main /25s actual-geometry companion caps, not a120s exclusion.','Original136/117 pair is synthetic sensitivity only; the136/123, opening5 companion supplies matching published geometry. Both preserved.','One baseline wrong-control ciphertext per normalization/mode; rates conditional, not population estimates.','Eight unused works from eight distinct source volumes, including two tales from different James collections; no corpus-wide alias disjointness proof.','Partial translated source coverage and poster-only media inspection.','Early filename-only rg --files over results exceeded exact-path discovery scope; no unrelated result content opened or hashed.'])
    audit.update(stage2_charged_awake_seconds=stage2_seconds,stage2_end_utc=stage2_end['utc'])
    (OUT/'audit.json').write_text(json.dumps(audit,indent=2,ensure_ascii=False)+'\n')
    (OUT/'network_manifest.json').write_text(json.dumps(net,indent=2,ensure_ascii=False)+'\n')
    bulk=[pin(p) for p in sorted((ROOT/'generated/oc1342').rglob('*')) if p.is_file() and p.name!='audit.log' and not any(k in p.parts for k in ['swift','clang'])]
    (OUT/'bulk_manifest.json').write_text(json.dumps(dict(files=bulk,exclude='Rebuildable Swift/Clang module caches and the audit stdout log, which changes after manifest creation',regenerate=['PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/oc1342_reproduce.py --run','REPRODUCE.md explains cache reuse, pinned public-source reconstruction and the fresh output directory.','oc1342_sources.py URL LABEL uses serial pinned caches; network_manifest.json lists exact GET URLs.'],dependencies='Python3.12 stdlib, existing z3-solver; optional existing Apple Swift/AVFoundation media helper. No installs.'),indent=2)+'\n')
    checkpoint('audit_complete',pilot_cells=len(rows),Eye_cells=0)
    print(json.dumps(audit,indent=2))

if __name__=='__main__':main()
