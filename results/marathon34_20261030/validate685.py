"""Delivery-only audit of existing outputs after the binding research stop."""
from analysis685 import *
from stage2_685 import fixture
from format685 import canonical_markdown
import audit611 as A
def bfs_graph(H):
    adj=[set() for _ in range(sum(L))]
    for h in H:
        for t in range(h['length']):
            x,y=OFF[h['i']]+h['start']+t,OFF[h['j']]+h['other_start']+t;adj[x].add(y);adj[y].add(x)
    seen=set();sizes=[]
    for x in range(len(adj)):
        if x in seen:continue
        todo=[x];seen.add(x);count=0
        while todo:
            y=todo.pop();count+=1
            for z in adj[y]:
                if z not in seen:seen.add(z);todo.append(z)
        sizes.append(count)
    hist=collections.Counter(sizes);R=sum(x for x in sizes if x>1);J=sum(x>1 for x in sizes)
    return dict(R=R,J=J,M=R-J,component_histogram={str(k):v for k,v in sorted(hist.items())})
def main():
    clock('delivery_validation_before');checkseal('PRE_PILOT_SEAL.json')
    rs=list(rows(G/'pilot/rows.jsonl'));by={(r['id'],r['trial']):r for r in rs};ps=list(rows(G/'pilot/packets.jsonl'));pb={(p['id'],p['trial']):p for p in ps};jobs=load(G/'pilot/jobs.json');trials=list(dict.fromkeys(q['trial'] for q in jobs));slow=trials[:16];seeds=slow[:8]
    assert len(set(slow))==16 and collections.Counter(by['K0',t]['language'] for t in slow)=={'en':8,'fi':8}
    characters=0;physical=collections.Counter();nulls=0;E=[]
    for i,p in enumerate(ps):
        r=by[p['id'],p['trial']]
        if p['control']:T.S.null_verify(p,pb[p['parent_id'],p['trial']]);nulls+=1
        else:
            characters+=verify(p);physical[p['id']]+=1
            if r['E']:E.append(dict(id=p['id'],trial=p['trial']))
        if (i+1)%256==0:clock('physical_existing_packets_'+str(i+1))
    assert sum(physical.values())>=512 and len(E)==sum(r['E'] for r in rs if not r['control'])
    # Include every corner automatically by auditing all originals. No new
    # source/statistical groups are generated after the FAILED_CONTROL stop.
    audits=[];ids=sorted({p['id'] for p in ps if p['trial'] in slow})
    for t in slow:
        assert sorted(p['id'] for p in ps if p['trial']==t)==ids
        for id in ids:
            p=pb[id,t];r=by[id,t];H=A.slow_detect(p['S']);assert H==p['H'],('detector',id,t)
            f=A.slow_floors(p['S'],H)
            for name,val in f.items():assert r[name]==val,('floor',id,t,name,r[name],val)
            g=bfs_graph(H);assert all(r[k]==v for k,v in g.items()),('graph',id,t)
            hit,opp=A.slow_lags(p['S']);assert r['lag_counts']==hit and r['opportunities']==opp
            S2=sum(hit[:32]);corner=f['joint'] and 45<=S2<=95 and sum(hit[:4])/sum(opp[:4])<=6/144 and sum(hit[4:8])/sum(opp[4:8])>=8/144
            assert r['group_corner']==corner and r['E']==(corner and all(g[k]>=v for k,v in TARGET.items()))
            assert not any(x==y for s in p['S'] for x,y in zip(s,s[1:]))
            audits.append(dict(id=id,trial=t,language=p['language'],R=g['R'],J=g['J'],M=g['M'],passages=len(H),corner=corner,E=r['E']))
        clock('slow_existing_block_'+str(t))
    # Truly regenerate eight entire paired source/key blocks, including nulls,
    # from saved job seeds; this is replay, never new research sampling.
    g=G/'seed_replay';g.mkdir(exist_ok=False);save('jobs.json',[q for q in jobs if q['trial'] in seeds],g)
    node('worker685.cjs',g/'jobs.json',g/'packets.jsonl',START.timestamp()+CAP-RESERVE,timeout=clock('seed_replay_before'))
    regenerated=list(rows(g/'packets.jsonl'));assert regenerated==[p for p in ps if p['trial'] in seeds]
    for p in regenerated:assert score(p)==by[p['id'],p['trial']]
    clock('seed_replay_checkpoint')
    # Rebuild every numerical/Markdown table produced from saved group rows.
    g=G/'empty_rebuild';g.mkdir(exist_ok=False);elig=load(D/'ELIGIBILITY.json')['eligible'];write_tables(list(rows(G/'pilot/rows.jsonl')),elig,base=g,prefix='PILOT_')
    canonical_markdown(g/'PILOT_EXTENDED.md');compared=[]
    for p in sorted(g.iterdir()):
        old=D/p.name
        if p.suffix=='.json':assert load(p)==load(old)
        else:assert p.read_bytes()==old.read_bytes()
        compared.append(p.name)
    pg=g/'physical';pg.mkdir();write_tables(list(rows(G/'physical/rows.jsonl')),elig,base=pg,prefix='CONTROL_')
    canonical_markdown(pg/'CONTROL_EXTENDED.md')
    for p in sorted(pg.iterdir()):
        old=G/'writer_rehearsal'/p.name
        if p.suffix=='.json':assert load(p)==load(old)
        else:assert p.read_bytes()==old.read_bytes()
        compared.append('writer_rehearsal/'+p.name)
    for c in load(D/'FINALIZER_CONTROLS.json')['cases']:
        status=c['case'] if c['case'] not in ['CANDIDATE','PARTIAL','MAP_LOSS','FLOOR_TRADEOFF','NONE','NULL_REACHES'] else None
        v=finalizer(json.loads(json.dumps(fixture(c['arm'],c['case']),sort_keys=True)),[c['arm']],status);assert markdown(v)==c['rendered']
    # The authoritative override is rebuilt without changing historical rows.
    old=load(D/'VERDICT.json');v=finalizer(rs,elig,'FAILED_CONTROL',load(D/'SELECTION.json')['kills']);assert old['scopes']==v
    save('VERDICT.json',old,g);(g/'VERDICT.md').write_text('Authoritative FAILED_CONTROL: second logic fault, in the power/finalizer boundary. No repair or new cohort. The independently audited pilot kills remain descriptive.\n\n'+markdown(v));assert (g/'VERDICT.md').read_bytes()==(D/'VERDICT.md').read_bytes()
    checkseal('PRE_PILOT_SEAL.json')
    save('VALIDATION.json',dict(status='PASS_EXISTING_OUTPUT_REPLAY',research_verdict='FAILED_CONTROL',independent_physical_characters=characters,original_groups=dict(physical),total_original_groups=sum(physical.values()),distinct_source_blocks=len(trials),all_E_groups=E,all_corner_original_groups_replayed=sum(r['group_corner'] for r in rs if not r['control']),protected_null_groups=nulls,slow_distinct_balanced_blocks=slow,slow_balance=dict(en=8,fi=8),slow_packets=len(audits),slow_all_actual_arms=ids,slow_audits=audits,seed_regenerated_distinct_blocks=seeds,seed_replayed_packets=len(regenerated),canonical_tables_rebuilt=compared,all52_finalizer_cases_rebuilt=True,authoritative_failed_control_override_rebuilt=True,frozen_scientific_code_unchanged=True,no_new_research_cohort=True,power_failure_not_repaired=True))
    clock('delivery_validation_checkpoint')
if __name__=='__main__':main()
