"""Ordered, bounded TC/K0 tail; never waits for input or submits a job."""
import tk1231_tail as t
from tk1231_common import *

def run(start='copyfree'):
    if start=='copyfree':
        clock('stage4_start',True);dump('STAGE4_START1231',dict(utc=utc(),seconds=clock('stage4'),stop=(DEADLINE-dt.timedelta(minutes=20)).isoformat()))
        if not t.available(1800):
            dump('STAGE4_LIMIT1231',dict(stage='copyfree',blocker='Hard time limit: full two-wave900s pilot plus preparation does not fit before20minutecloseout.'));checkpoint('stage4 time limit');return
        t.copyfree_freeze();powered=t.copyfree()
        if powered:
            import tk1231_rungs as r
            if r.gate('copyfree',[],[],4231504000,'joint',pin(R/'COPYFREE1231.json')) and r.eye('copyfree'):return
    else:
        assert start=='drop' and (R/'COPYFREE1231.json').exists();clock('stage4_resume',True);dump('STAGE4_RESUME1231',dict(utc=utc(),start=start,scientific_calls_repeated=0))
    if not t.available(120):return
    t.drop_freeze();t.drop_nulls();t.drop_actual_freeze();t.drop_actual()
    import tk1231_containment as containment
    containment.main();checkpoint('stage4b full18 bounds deduced from subset witnesses')
    if t.available(420):
        import tk1231_dihedral as d
        d.freeze();d.run();d.freeze_actual();d.actual()
    else:dump('D83_LIMIT1231',dict(status='NOT_RUN_TIME_LIMIT',remaining_seconds=(t.TAIL_STOP-dt.datetime.now(dt.timezone.utc)).total_seconds(),needed_seconds=420,blocker='Hard time limit: no room for a full300second two-pool decision and its fresh freeze/control bookkeeping.'))
    import tk1231_rungs as r
    data=read(R/'DROP_ACTUAL1231.json');candidates=[]
    for row in data['rows']:
        if not row.get('V') or not row['model'].startswith('drop'):continue
        q=row.get('null_quantiles',[]);null_lo=min((1000000 if v['q01'][0]=='infinity' else v['q01'][0] for v in q),default=0);gap=null_lo-row['upper'];candidates.append((gap,-row['upper'],row))
    candidates.sort(key=lambda x:(-x[0],-x[1],x[2]['model'],x[2]['pool']));seen=set();attempts=[];roundid=0
    for gap,_,row in candidates:
        if not t.available(420):break
        removed=int(row['model'].replace('drop',''));ws=[w for i,w in enumerate(t.W) if i!=removed];V=list(map(tuple,row['V']));sig=(removed,tuple(sorted(V)))
        if sig in seen:continue
        seen.add(sig)
        # Verify that the proposed synthetic changed cells are free after
        # the retained opening/mask/copy ties, without generating a plant.
        es=t.edges(ws);ret=[dict(i=a[0],start=a[1],j=b[0],other_start=b[1],length=1) for a,b in es if b not in set(V)];groups=t.union_source(ret,extra=t.EXTRA);roots={p:g[0] for g in groups for p in g}
        if any(roots[a]==roots[b] for a,b in es if b in set(V)):
            attempts.append(dict(model=row['model'],V=V,status='DROPPED_NOT_FREE_UNDER_FIXED_NONCOPY_TIES'));continue
        name=f'proposal{roundid:02d}';left=(t.TAIL_STOP-dt.datetime.now(dt.timezone.utc)).total_seconds();cap=min(560,int((left-120)//5));assert cap>=60
        r.pilot_freeze(name,ws,V,4231800000+roundid*2000,cap,dict(method='Largest certified empirical null1%lower minus Eye upper from the exploratory single-window-drop scan; one unseen release pattern perpilot; not heldoutEye validation.',window_removed=removed,Eye_upper=row['upper'],null_gap=gap,pool=row['pool']))
        out=r.pilot(name);attempts.append(dict(name=name,model=row['model'],V=V,cap_seconds=cap,POWERED=out['POWERED']));dump('PROPOSALS1231',dict(rows=attempts))
        if out['POWERED']:
            eng=next(p['engine'] for p in out['powers'] if p['POWERED'])
            if r.gate(name,ws,V,4231800500+roundid*2000,eng,pin(R/('RUNG_'+name+'.json'))) and r.eye(name):return
        roundid+=1
        if roundid==45:break
    dump('PROPOSALS1231',dict(rows=attempts,remaining_seconds=(t.TAIL_STOP-dt.datetime.now(dt.timezone.utc)).total_seconds()));checkpoint('stage4 ordered tail and copy-pattern proposal pilots')
if __name__=='__main__':run()
