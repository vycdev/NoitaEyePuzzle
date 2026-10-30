from common726 import *
def main():
    clock('stage1_audit_checkpoint')
    old=load(D/'CONSTRUCTOR_ORIGINAL_AUDIT.json')
    for r in old['rows']:
        a=r['audit'];assert a['attempts']==a['accepted']+sum(a['first_reject'].values())
        assert not a['reader_images_changed'] and not a['overlap']['cover1']
    full=load(D/'KEY_CENSUS.json');keys=load(G/'census_keys.json');checked=0
    for row,kp in zip(full['rows'],keys):
        assert (row['trial'],row['id'])==(kp['trial'],kp['id'])
        k=kp['k'];U=k['actions'];read=k['read'];Q=set(read)
        for L in range(1,5):
            vals=[sum(U[a][x]!=U[b][x] for x in Q) for a in range(len(read)) for b in range(a)]
            c=row['coverage'][L-1];assert (len(Q),min(vals),sum(vals))==(c['Q'],c['min'],c['sum'])
            Q=Q|{u[x] for u in U for x in Q}
        adj=[set() for _ in U[0]]
        for u in U:
            for a,b in enumerate(u):adj[a].add(b);adj[b].add(a)
        seen={0};todo=[0]
        while todo:
            for b in adj[todo.pop()]-seen:seen.add(b);todo.append(b)
        assert row['transitive']==(len(seen)==83)
        if row['id'] not in ('K0','P5_BASE'):assert row['transitive'] and row['cover1']
        checked+=1
    (D/'KEY_CENSUS.json').rename(G/'key_census_rows.json')
    def qs(v):
        v=sorted(v);return dict(min=v[0],median=statistics.median(v),max=v[-1])
    summary={}
    for arm in dict.fromkeys(x['id'] for x in full['rows']):
        rr=[x for x in full['rows'] if x['id']==arm];aa=[x['construction'] for x in rr if x['construction']]
        summary[arm]=dict(n=len(rr),moved_sites=qs([z for x in rr for z in x['moved_sites']]),relative_to_S=qs([z for x in rr for z in x['relative_to_S']]),transitive=sum(x['transitive'] for x in rr),cover1=sum(x['cover1'] for x in rr),coverage={str(L):{f:qs([x['coverage'][L-1][f] for x in rr]) for f in ('Q','min_fraction','mean_fraction')} for L in range(2,5)},rejection_share=sum(x['rejected'] for x in aa)/sum(x['attempts'] for x in aa) if aa else None)
    save('KEY_CENSUS.json',dict(targets=full['targets'],factories=full['factories'],arms=summary,full_rows=pin(G/'key_census_rows.json'),independent_recounted_keys=checked))
    save('CONSTRUCTOR_CORRECTION.json',dict(correction='For each free transposition, calculate the current group orbits of all partially completed digit actions. If disconnected, choose reader-exterior endpoints in different orbits, favouring the old COVERL frontier for x when possible and retaining the old class preference for y when possible. Otherwise use the old free-pair sampler. All forced reader assignments are built before free pairs, needed to see the joint action graph. No other constructor correction is made.',proof='Swapping two outgoing images in one permutation at vertices from different joint orbits splices two cycles. Removing their old edges leaves paths connecting each old cycle, so no old component splits, and the cross edges merge exactly two joint components. Reader-exterior swaps leave every T(reader) unchanged. Final no-double, cover1, transitivity and tower gap2 tests remain mandatory.',key_law='Connectivity-conditioned sequential transpositions, exactly m per action. Bridge swaps override the class/frontier law as needed. Not K0, not a uniform conditional key law, and not recovered key information. COVERL still chooses the lexicographic best of exactly32 valid candidates.',original_failure='All20,000 failing-seed COVERL m8 attempts lack transitivity;10,040 first fail noDouble and9,960 first fail orbit. No cover1 loss or reader-image changes. The proposed reader-image overwrite is false: free pairs swap domain entries outside R, regardless of the image values.',original=pin(D/'original_machines717.cjs'),new=pin(D/'machines726.cjs')))
    save('STAGE_STATUS.json',dict(stage1='PASS',kept=load(D/'MENU.json')['arms'],dropped=load(D/'MENU.json')['dropped'],pilot_blocks=0,main_blocks=0))
    clock('stage1_checkpoint')
if __name__=='__main__':main()
