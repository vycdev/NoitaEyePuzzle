#!/usr/bin/env python3
import json,sys,time
from pathlib import Path
import encoder as e
import independent_audit as ia
import run
R=Path(__file__).resolve().parent;G=R/'generated';seal=json.loads((R/'OUTPUT_SEAL.json').read_text());out={}
for row in seal['rows']:
 seed=row['seed'];p=json.loads((G/f'{seed}_packet.json').read_text());k=json.loads((G/f'{seed}_truth.json').read_text());ia.physical(p,k);pp,kk=e.plant(row['n'],row['a'],seed);assert pp==p and kk==k
out['independent_plant_physical_and_seed_replay']=32
r=json.loads((R/'PILOT.json').read_text())['rows'][0];run.check_row(r)
for field,value in [('status','UNSAT_UNCERTIFIED'),('process_s',9999),('variables',1)]:
 b=dict(r);b[field]=value
 try:run.check_row(b)
 except AssertionError:pass
 else:raise RuntimeError('fabrication accepted '+field)
path=G/'posthoc_invalid_output.json';p=json.loads((G/'pilot_8_packet.json').read_text());o=json.loads((G/'pilot_8_output.json').read_text());o['key']['deck']=[0]*8;e.dump(path,o);assert e.finalize(p,path)=='BAD_WITNESS';out['recomputed_hash_invalid_witness']=e.digest(path)
for bad in ([],[r,r]):
 try:e.aggregate([1],bad)
 except (ValueError,KeyError):pass
 else:raise RuntimeError('missing/duplicate accepted')
out['fabricated_status_timing_count_and_missing_duplicate']='rejected';out['timing']='post-seal, not preflight';e.dump(R/'POSTHOC_CHECKS.json',out)
