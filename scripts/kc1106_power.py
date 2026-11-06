"""Fresh exposed synthetic price pilot; caps do not establish puzzle illegality."""
from kc1106_solver import *
from kc1106_sources import *
def prepare(K):
    clock('stage2_prepare_before',K=K);assert read(R/'CONTROLS1106.json')['status']=='PASS'
    books=fresh_sources();models=[recipe(n,K) for n in NAMES]
    write(R/f'POWER_FREEZE_K{K}_1106.json',dict(before_plants=True,K=K,models=models,solver=pin(ROOT/'scripts/kc1106_solver.py'),class_freeze=pin(R/'KCLASS1106.json'),sources=pin(R/'SOURCES1106_slot0.json'),plant_seeds={m['name']:[1106200000+1000000*(K-2)+10000*i+j for j in range(2)] for i,m in enumerate(models)},null_seeds={m['name']:[1106210000+1000000*(K-2)+10000*i+j for j in range(4)] for i,m in enumerate(models)},cap_seconds=120,success='Both fresh exposed plantsSAT and>=3/4strictnullsUNSAT. >halfUNKNOWN ->PRICE_WALL. Otherwise failurePOWERLESS/PLANT_FAIL. No UNKNOWN isUNSAT.',source='Two fresh prose books, joined1086source, iid uniform h values and random D0. One key/source draw; 100000bridgeattempts, no wholepacket redraw. Strict1084nulls two per parent, no parent-text exclusion conditioning; only exact unknown-map solver can exclude all keys.',stage_deadline_seconds=6600))
    checkpoint(f'stage2 freeze K{K} exposed plant source seeds and strict null pilot')
    inputs=[];failures=[]
    for i,m in enumerate(models):
        parents=[]
        for j,b in enumerate(books):
            seed=1106200000+1000000*(K-2)+10000*i+j;rng=random.Random(seed)
            h=[rng.randrange(K) for _ in range(27)];sig=list(range(83));random.Random(seed+3000).shuffle(sig)
            try:pt,prov,copies=source_join(m,seed,(ROOT/b['normalized']['path']).read_text(),h)
            except RuntimeError as e:
                failures.append(dict(recipe=m['name'],K=K,kind='plant',case=j,seed=seed,error=str(e),verdict='FROZEN_SOURCE_DRAW_FAILED'));continue
            ct=literal_encode(m,pt,sig,h);assert encode(m,pt,sig,h)==ct and inverse(m,ct,sig,h)==pt
            ip=G/f'inputs/power_K{K}_{m["name"]}_plant{j}.json';ap=G/f'answers/power_K{K}_{m["name"]}_{j}.json'
            write(ip,dict(ciphertext=ct));write(ap,dict(model=m,plaintext=pt,naming=sig,h=h,seed=seed,book=b['book'],provenance=prov,copies=copies))
            parents.append((j,ct));inputs.append(dict(recipe=m['name'],K=K,kind='plant',case=j,seed=seed,input=pin(ip),answer=pin(ap),structural=structural(ct)))
        for j,ct in parents:
            for z in range(2):
                k=2*j+z;seed=1106210000+1000000*(K-2)+10000*i+k
                try:child,cert=make_null(m,ct,seed,truth=None)
                except RuntimeError as e:
                    failures.append(dict(recipe=m['name'],K=K,kind='null',case=k,seed=seed,error=str(e),verdict='FROZEN_NULL_DRAW_FAILED'));continue
                ip=G/f'inputs/power_K{K}_{m["name"]}_null{k}.json';cp=G/f'inputs/power_K{K}_{m["name"]}_nullcert{k}.json';write(ip,dict(ciphertext=child));write(cp,cert)
                inputs.append(dict(recipe=m['name'],K=K,kind='null',case=k,parent_case=j,seed=seed,input=pin(ip),certificate=pin(cp),changes=cert['changes'],null_checks=cert['checks']))
    write(R/f'POWER_INPUT_SEAL_K{K}_1106.json',dict(before_calls=True,rows=inputs,source_failures=failures))
    checkpoint(f'stage2 seal K{K} exposed plants and strict synthetic-parent null inputs')
    return inputs,failures
def run(K):
    if (R/f'POWER_K{K}_1106.json').exists():return read(R/f'POWER_K{K}_1106.json')
    inputs,failures=prepare(K);rows=[]
    for name in NAMES:
        clock('stage2_recipe_before',recipe=name,K=K);calls=[]
        for row in [r for r in inputs if r['recipe']==name]:
            elapsed=clock('stage2_call_before',recipe=name,K=K,kind=row['kind'],case=row['case'])
            if elapsed+120>6600:
                calls.append(dict(kind=row['kind'],case=row['case'],status='UNKNOWN',reason='Stage2 deadline cannot fit the frozen120second call'));continue
            ct=read(ROOT/row['input']['path'])['ciphertext']
            obj,call=solve(recipe(name,K),ct,f'power_K{K}_{name}_{row["kind"]}{row["case"]}',cap=120)
            calls.append(dict(kind=row['kind'],case=row['case'],status=obj['status'],call=call))
            write(G/f'power_K{K}_progress.json',dict(completed_rows=rows,current_recipe=name,current_calls=calls))
        plants=sum(c['kind']=='plant' and c['status']=='SAT' for c in calls);nulls=sum(c['kind']=='null' and c['status']=='UNSAT' for c in calls);unknown=sum(c['status']=='UNKNOWN' for c in calls)
        powered=plants==2 and nulls>=3
        verdict='POWER_PASS' if powered else 'PRICE_WALL' if unknown>len(calls)/2 else 'POWERLESS' if nulls<3 else 'PLANT_FAIL'
        related=[f for f in failures if f['recipe']==name]
        if related:verdict='FROZEN_SOURCE_OR_NULL_DRAW_FAILED';powered=False
        rows.append(dict(recipe=name,K=K,verdict=verdict,plants_SAT=plants,nulls_UNSAT=nulls,UNKNOWN=unknown,calls=calls,source_failures=related,powered=powered))
        write(R/f'POWER_K{K}_1106.json',dict(rows=rows,complete=len(rows)==len(NAMES),powered=[r['recipe'] for r in rows if r['powered']],caps_are_not_UNSAT=True))
        checkpoint(f'stage2 K{K} {name} {verdict} plants{plants} nulls{nulls}')
    return read(R/f'POWER_K{K}_1106.json')
def main():
    clock('stage2_before');run(2)
    elapsed=clock('stage2_K3_price_decision');required=6*120*len(NAMES)
    if elapsed+required+180<6600:
        write(R/'K3_PRICE1106.json',dict(status='PRICED',elapsed=elapsed,conservative_call_seconds=required,deadline_seconds=6600));checkpoint('stage2 price frozen K3 extension within remaining pilot budget');run(3)
    else:
        write(R/'K3_PRICE1106.json',dict(status='NOT_PRICED',elapsed=elapsed,conservative_call_seconds=required,deadline_seconds=6600,blocker='Stage2 measured-time cap cannot contain all frozenK3calls'))
    clock('stage2_complete');checkpoint('stage2 complete exact hidden-map power and price pilot')
if __name__=='__main__':main()
