"""Exposed-natural-text unknown-member price pilot with strict matched nulls."""
from lt1105_science import *
from lt1105_legality import invert

def main():
 clock('stage2_before');assert read(R/'LEGALITY_CONTROLS1105.json')['status']=='PASS';members=read(G/'retained_members.json');xp=read(G/'exposed_sources.json');assert members
 chosen=random.Random(1105020000).sample(members,min(8,len(members)));truth_members=[chosen[0],chosen[-1]]
 write(R/'PRICE_FREEZE1105.json',dict(before_calls=True,report_only=True,member_sample=[m['name'] for m in chosen],plant_members=[m['name'] for m in truth_members],source=pin(G/'exposed_sources.json'),cap_seconds=30,class_cap=65536,calls=4*len(chosen),full_stage5_calls=5*len(members),price_rule='5*retained_count*mean_end_to_end_call_seconds+4*max_true_call_seconds; cap remains30s/65536classes; PRICE_OVER if forecast>2700s. Complete class unions only; true member/truth survival reported separately. Unknown member and naming are not supplied to census.',null_seeds=[1105021000+i for i in range(2)],legality_price_calls=4,workers=1));checkpoint('freeze exposed tick price pilot and strict null seeds')
 build_detectors();cases=[]
 for i,(x,m) in enumerate(zip(xp,truth_members)):
  ct=encode(m,x['text'],x['naming']);null,cert=make_null(m,ct,1105021000+i);assert all(cert['checks'].values());p=G/f'inputs/pilot_plant{i}.json';np=G/f'inputs/pilot_null{i}.json';cp=R/f'PILOT_NULLCERT{i}_1105.json';write(p,dict(ciphertext=ct));write(np,dict(ciphertext=null));write(cp,cert);cases.append(dict(i=i,plant=pin(p),null=pin(np),certificate=pin(cp),true_member=m['name'],truth=x['text'],naming=x['naming']))
 write(G/'pilot_cases.json',cases);rows=[];all_unions=[]
 for case in cases:
  for kind in ['plant','null']:
   ct=read(ROOT/case[kind]['path'])['ciphertext'];union={};unresolved=0
   for m in chosen:
    clock('stage2_call_before',case=case['i'],kind=kind,member=m['name']);start=time.monotonic();obj=census(m,ct,30,65536);elapsed=time.monotonic()-start;p=G/f'outputs/pilot_{case["i"]}_{kind}_{m["name"]}.json';write(p,obj);true=kind=='plant' and m['name']==case['true_member'];found=any(w['text']==case['truth'] for w in obj['witnesses']) if true else None
    row=dict(case=case['i'],kind=kind,member=m['name'],status=obj['status'],classes=obj['classes'],nodes=obj['nodes'],seconds=elapsed,true_member=true,truth_emitted=found,output=pin(p));rows.append(row)
    if obj['status']=='COMPLETE':
     for w in obj['witnesses']:union.setdefault(canon(w['text']),dict(w,member=m['name']))
    else:unresolved+=1
    print('PILOT',case['i'],kind,m['name'],obj['status'],obj['classes'],round(elapsed,3),flush=True);write(G/'pilot_progress.json',dict(rows=rows))
   up=G/f'outputs/pilot_{case["i"]}_{kind}_union.json';write(up,list(union.values()));all_unions.append(dict(case=case['i'],kind=kind,complete_union_classes=len(union),unresolved=unresolved,union=pin(up),truth_in_complete_union=canon(case['truth']) in union if kind=='plant' else None,selector_run=False,reason='Price only; incomplete family unions never ranked.'))
 mean=sum(r['seconds'] for r in rows)/len(rows);true=[r for r in rows if r['true_member']];forecast=5*len(members)*mean+4*max(r['seconds'] for r in true);legal=[]
 for c in cases:
  for kind in ['plant','null']:
   ct=read(ROOT/c[kind]['path'])['ciphertext'];m=next(m for m in members if m['name']==c['true_member']);o=invert(m,ct,cap=15);p=G/f'outputs/legality_pilot_{c["i"]}_{kind}.json';write(p,o);legal.append(dict(case=c['i'],kind=kind,status=o['status'],seconds=o['seconds'],output=pin(p)))
 write(R/'PRICE1105.json',dict(status='PRICE_OVER' if forecast>2700 else 'PRICE_READY',calls=len(rows),sample_members=len(chosen),family_members=len(members),mean_seconds=mean,max_seconds=max(r['seconds'] for r in rows),projected_stage5_seconds=forecast,limit_seconds=2700,status_counts=dict(collections.Counter(r['status'] for r in rows)),complete_class_unions=all_unions,true_members=true,call_details=pin(G/'pilot_progress.json'),legality_pilot=legal,exposed_only=True,gate_credit=0))
 clock('stage2_complete',price='PRICE_OVER' if forecast>2700 else 'PRICE_READY',forecast_seconds=forecast);checkpoint('stage2 seal exposed unknown-member price and strict null results')
if __name__=='__main__':main()
