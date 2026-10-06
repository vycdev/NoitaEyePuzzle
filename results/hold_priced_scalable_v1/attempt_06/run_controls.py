from __future__ import annotations
import hashlib, importlib.util, itertools, json, random, time
from fractions import Fraction as Q
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
GROUP=ROOT/'scripts/hold_length_group_bound.py'
OLD=ROOT/'scripts/hold_occupant_bound.py'
TANGENT=ROOT/'results/hold_cross_length_prices_design_v1/tangent_v1/attempt_04/tangent_control.py'
PHYS=ROOT/'results/hold_length_group_physical_v1/check.py'
GROUP_SHA='3e8fc4e0eb6ada9699f8dfbea0670f39257cde3a948acb77fc4f47f903684b29'
OLD_SHA='beb119a63e88dc66e9840f1e0de443a3a3295cb0997bb04b92c8a3c7dda817d0'
TANGENT_SHA='e8cc241d9d6e26b614c1580ca339f31b7590a9080653531b5aa5c2e346becc7b'
PHYS_SHA='600934f555d5feb3995436f63e353cc5d01efa9700487b05f14e678cd77356c0'
NORM_SHA='139767b09eb7d75feeda505eebaedb87478c2bba052834acd669d3df5a0cfadf'
SEED=2026100613
LIMIT=60

def load(path,name,expected):
    raw=path.read_bytes()
    if expected and hashlib.sha256(raw).hexdigest()!=expected: raise ValueError(f'dependency hash mismatch: {path}')
    spec=importlib.util.spec_from_file_location(name,path); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod

def main():
    begun=time.monotonic()
    gm=load(GROUP,'group_bound',GROUP_SHA); old=load(OLD,'occupant',OLD_SHA)
    tm=load(TANGENT,'frozen_tangent',TANGENT_SHA); core=load(ROOT/'scripts/hold_priced_bound_v3.py','priced_core','73b321e26061e254dc4aaf98d202527c696b8f29efa602c75a696bfba7b53dc9')
    # Exact full-output parity against the prior Fraction implementation.
    tiny=[
      {'0':{5,7,8},'1':{3,4},'2':{5,10},'3':{0,2,6},'4':{9}},
      {'0':{1,6},'1':{9},'2':{3,5,7},'3':{0}},
      {'0':{4,5},'1':{0,2,10},'2':{0},'3':{0}},
      {'0':{3,8},'1':{5},'2':{10},'3':{3,8},'4':{8},'5':{5,8,10}},
    ]
    compare=[]; price_count=0; strict_witness=None
    for ix,raw_times in enumerate(tiny):
        times={int(k):set(v) for k,v in raw_times.items()}; prep=core.prepare(times,2,gm)
        grid=(-Q(1,2),Q(0),Q(1,2))
        best=(-1,None)
        exact=old.exact_oracle(times)
        for ps in itertools.product(grid,repeat=len(prep['light'])):
            expected,expected_raw,_=tm.priced_bound(times,2,ps,gm)
            actual,actual_raw=core.evaluate_prepared(prep,ps)
            if (actual,actual_raw)!=(expected,expected_raw):
                raise AssertionError({'case':ix,'prices':list(map(str,ps)),'expected':(expected,str(expected_raw)),'actual':(actual,str(actual_raw))})
            if actual>exact: raise AssertionError({'case':ix,'bound':actual,'exact':exact})
            if actual>best[0]: best=(actual,ps)
            price_count+=1
        base=gm.evaluate(times,2)['grouped_bound']
        if base==3 and exact==4 and best[0]==4: strict_witness={'times':{str(k):sorted(v) for k,v in times.items()},'base':base,'exact':exact,'tangent':best[0],'prices':[str(x) for x in best[1]]}
        compare.append({'case':ix,'n':len(times),'vectors':3**len(prep['light']),'base':base,'exact':exact})
    if strict_witness is None: raise AssertionError('nonempty 3->4 strict witness failed')
    (Path(__file__).with_name('tiny_checkpoint.json')).write_text(json.dumps({'status':'PASS','count':price_count,'cases':compare,'strict':strict_witness,'elapsed_seconds':time.monotonic()-begun},indent=2)+'\n',encoding='utf-8')
    if time.monotonic()-begun>LIMIT: raise TimeoutError('tiny comparisons passed 60s cap')

    # Constructed physical calibration: known 83-card key, support 27, 906 events.
    ph=load(PHYS,'physical_recipe',PHYS_SHA)
    norm=ph.load(ROOT/'scripts/hold_normalized_screen.py',NORM_SHA,'normalizer')
    data=ph.plant(2026100534,[7,7,17,17,17,17],norm.normalize)
    (Path(__file__).with_name('physical_plant_checkpoint.json')).write_text(json.dumps({'status':'PLANTED','events':data['recurrence_checks'],'support':len(data['normalized_support'])},indent=2)+'\n',encoding='utf-8')
    times={int(x):set(ts) for x,ts in data['normalized']['time_sets'].items()}
    prep=core.prepare(times,8,gm)
    (Path(__file__).with_name('physical_prepare_checkpoint.json')).write_text(json.dumps({'status':'PREPARED','labels':len(times),'designated':prep['heavy'],'filler_count':prep['u'],'elapsed_seconds':time.monotonic()-begun},indent=2)+'\n',encoding='utf-8')
    baseline,_=old.partition_bound(prep['individual'],len(prep['heavy']))
    grouped,group_path=gm.length_partition(prep['groups'],len(prep['heavy']))
    physical_vectors={
      'zero':[Q(0)]*prep['u'],
      'uniform_minus_half':[Q(-1,2)]*prep['u'],
      'alternating_label_parity':[Q(-1,2) if label%2==0 else Q(0) for label in prep['light']],
    }
    priced=[]
    for name,prices in physical_vectors.items():
        value,raw=core.evaluate_prepared(prep,prices,scale=1000000)
        if value>27: raise AssertionError({'price_policy':name,'value':value,'support':27})
        priced.append({'name':name,'value':value,'raw_fixedpoint':str(raw),'scale':1000000})
        (Path(__file__).with_name('physical_price_checkpoint.json')).write_text(json.dumps({'status':'PRICE_COMPLETE','policies':priced,'elapsed_seconds':time.monotonic()-begun},indent=2)+'\n',encoding='utf-8')
        if time.monotonic()-begun>LIMIT: raise TimeoutError('physical tangent profile exceeded 60s')
    true_groups=[]
    cycles_by_length={}
    for cycle in data['normalized_cycles']: cycles_by_length.setdefault(len(cycle),[]).append(cycle)
    support=set(data['normalized_support'])
    for length,cycles in sorted(cycles_by_length.items()):
        members={x for cyc in cycles for x in cyc}
        mask=sum(1<<i for i,label in enumerate(prep['heavy']) if label in members)
        observed=len(members&support)
        floor=prep['groups'][length][len(cycles)][mask]
        if floor is None or floor>observed: raise AssertionError(('true group floor',length,floor,observed))
        true_groups.append({'length':length,'copies':len(cycles),'floor':floor,'observed':observed})
    elapsed=time.monotonic()-begun
    if elapsed>LIMIT: raise TimeoutError(f'full control exceeded 60s: {elapsed}')
    result={'status':'PASS_SYNTHETIC','seed':SEED,'tiny_comparisons':compare,'tiny_price_vectors':price_count,
      'strict_nonempty_witness':strict_witness,'physical':{'seed':2026100534,'partition':[7,7,17,17,17,17],
      'events':data['recurrence_checks'],'labels':len(times),'support':len(support),'baseline':baseline,'grouped':grouped,
      'group_path':group_path,'price_policies':priced,'true_groups':true_groups},'elapsed_seconds':elapsed}
    out=Path(__file__).with_name('result.json'); out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__': main()
