"""Delivery audit of this task's explicit packets; never visits another result tree."""
from __future__ import annotations
import collections
import hashlib
import json
import statistics
from pathlib import Path
from sparse_action_run_20261029 import OUT, GEN, ROOT, checkpoint, protocol, save, sha, truth_for
from sparse_action_verify_20261029 import decrypt, equivalent, legal


def main():
    checkpoint('stage4_packet_audit_before')
    code = {p:sha(ROOT/p)==h for p,h in protocol()['code_sha256'].items()}
    assert all(code.values())
    freeze=json.loads((OUT/'FREEZE.json').read_text())
    assert sha(OUT/'PROTOCOL.json')==freeze['sha256']
    packets=characters=held_characters=0;ids=set();laws=collections.Counter();keyhashes={}
    for path in sorted((GEN/'packets').glob('*.json')):
        p=json.loads(path.read_text());t=truth_for(p)
        keyhashes[p['id']]=hashlib.sha256(json.dumps(t['key'],sort_keys=True).encode()).hexdigest()
        assert legal(t['key'],p['m'],p['law'])['legal']
        for b in p['known']:
            pt,valid=decrypt(t['key'],b['ct'])
            assert valid and pt==b['pt'],path
            assert all(x!=y for x,y in zip(b['ct'],b['ct'][1:])),path
            characters+=len(pt)
        pt,valid=decrypt(t['key'],t['held_ct'])
        assert valid and pt==t['held_pt'],path
        held_characters+=len(pt);packets+=1;ids.add(p['id']);laws[p['law']]+=1
    seals=[json.loads(s) for s in (OUT/'OUTPUT_SEALS.jsonl').read_text().splitlines()]
    for seal in seals:
        assert sha(GEN/'outputs'/f"{seal['name']}.json")==seal['sha256']
    rows=[]
    for name in ['BASELINE.json','SPARSE.json','CONTROLS.json','SCALING.json']:
        path=OUT/name
        if path.exists():rows+=json.loads(path.read_text())
    statuses=collections.Counter(x['status'] for x in rows)
    assert statuses['ERROR']==0,statuses
    assert len(set(keyhashes.values()))==len(ids)
    controls=[r for r in rows if r['law'] in ['m0','full']]
    control_summary=[]
    for law in ['m0','full']:
        for dose in [220,440]:
            b=[r for r in controls if r['law']==law and r['dose']==dose and r['mode']=='generic']
            s=[r for r in controls if r['law']==law and r['dose']==dose and r['mode']=='sparse']
            assert len(b)==len(s)==8
            sb={r['id']:r for r in s}
            control_summary.append({'law':law,'dose':dose,
                'generic_solved':sum(r['success'] for r in b),'sparse_solved':sum(r['success'] for r in s),'total_per_mode':8,
                'generic_capped_median':statistics.median(r['comparison_seconds'] for r in b),
                'sparse_capped_median':statistics.median(r['comparison_seconds'] for r in s),
                'paired_median_speedup':statistics.median(r['comparison_seconds']/sb[r['id']]['comparison_seconds'] for r in b)})
    save('CONTROLS_SUMMARY.json',control_summary)
    # Equal full-mixing models should have identical deterministic model sizes.
    full={}
    for r in rows:
        if r['law']=='full':full.setdefault((r['id'],r['dose']),{})[r['mode']]=r
    same=[]
    for key,modes in full.items():
        if set(modes)!=set(['generic','sparse']):continue
        for field in ['path_variables','model_variables','model_constraints']:
            x,y=modes['generic'].get(field),modes['sparse'].get(field)
            if x is not None and y is not None:assert x==y,(key,field,x,y)
        same.append({'id':key[0],'dose':key[1],'equal_model_counts':True})
    save('AUDIT.json',{'frozen_code_unchanged':code,'protocol_unchanged':True,
        'planted_packets_independent_inverse_replay':packets,'distinct_keys':len(ids),
        'unique_key_hashes':len(set(keyhashes.values())),
        'known_characters':characters,'held_characters_including_dose_repeats':held_characters,
        'law_packet_counts':dict(laws),'all_planted_keys_legal':True,
        'all_known_no_double':True,'output_seals_verified':len(seals),
        'solver_status_counts':dict(statuses),'full_mixing_model_checks':same,
        'scope':'only own generated/packets, answers and outputs; no Eye or historical answer input'})
    checkpoint('stage4_packet_audit_after')


if __name__=='__main__':main()
