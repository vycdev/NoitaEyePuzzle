"""Audit root causes against full planted copy components, not just parents."""
from tt1311_run import *

def run():
    clock('attribution_audit_before');raw=read(R/'CAUSES.json');dump('CAUSES_INITIAL',raw)
    br=geometry()['S3'];full=build(br['windows'],br['fixed_background'],());v=labels(full)
    trueholes=set(map(tuple,br['edit_cells']));totals=collections.defaultdict(collections.Counter)
    distances=collections.defaultdict(collections.Counter);ends=collections.defaultdict(collections.Counter)
    agreements=collections.defaultdict(collections.Counter);unique=collections.defaultdict(set)
    weak_parent=collections.defaultdict(collections.Counter);corrections=collections.Counter();other=[]
    byarm=collections.defaultdict(collections.Counter)
    dev={r['case']:r for r in loadlines(G/'dev.jsonl')}
    dest=G/'attributed_wrong_pairs.jsonl';assert not dest.exists(),'PRESERVE_ATTRIBUTION'
    for x in loadlines(G/'wrong_pairs.jsonl'):
        c=x['root'];a=tuple(c['left']);b=tuple(c['right']);old=c['cause']
        # A detected window may find an induced copy absent from the18
        # nominal parents. An edited endpoint of that full-copy component
        # is an edit error even when its window lacks a nominal parent.
        if (a in trueholes or b in trueholes) and v[OFF[a[0]]+a[1]]==v[OFF[b[0]]+b[1]]:
            c['cause']='iii_unpunctured_edit'
            if old!=c['cause']:corrections[f"{old}->iii_unpunctured_edit"]+=1
        rule=x['rule'];cause=c['cause'];totals[rule][cause]+=1
        rr=dev[x['case']];byarm[rule,rr['law'],rr['language'],rr['source']][cause]+=1
        unique[rule].add((x['case'],a,b,cause))
        if cause=='ii_overextension':
            distances[rule][c['edge_distance']]+=1;agreements[rule][c['post_divergence_agreement']]+=1
        ends[rule][x['nearest_window_end']]+=1
        weak=cause
        if cause=='i_spurious_or_alignment':
            # Report sensitivity to counting even a single overlap cell
            # as a parent; primary uses the frozen1279 >=24 convention.
            row=dev[x['case']]
            w=row['windows'][c['window']]
            parents=[p for p in br['windows'] if (p['i'],p['j'],p['t']-p['s'])==(w['i'],w['j'],w['t']-w['s'])
                and min(p['s']+p['n'],w['s']+w['n'])>max(p['s'],w['s'])]
            if parents and not any(p['s']<=a[1]<p['s']+p['n'] for p in parents):weak='ii_overextension'
        weak_parent[rule][weak]+=1
        if cause.startswith('iv_') and len(other)<20:other.append(x)
        append(dest,x)
    counts={k:dict(vv) for k,vv in totals.items()}
    shares={k:{c:n/sum(vv.values()) for c,n in vv.items()} for k,vv in totals.items()}
    out=dict(raw,pair_weighted=counts,cause_shares=shares,attributed_share={k:1-sum(n for c,n in vv.items() if c.startswith('iv_'))/sum(vv.values()) for k,vv in totals.items()},
        success=all(not any(c.startswith('iv_') for c in vv) for vv in totals.values()),other_examples=other,
        full_component_edit_corrections=dict(corrections),distinct_wrong_links={k:dict(collections.Counter(c for case,a,b,c in vv)) for k,vv in unique.items()},
        exterior_distance_pair_counts={k:dict(vv) for k,vv in distances.items()},
        blind_nearest_end_pair_counts={k:dict(vv) for k,vv in ends.items()},post_divergence_pair_counts={k:dict(vv) for k,vv in agreements.items()},
        any_positive_overlap_sensitivity={k:dict(vv) for k,vv in weak_parent.items()},
        by_arm=[dict(rule=r,law=l,language=g,source=m,causes=dict(cc)) for (r,l,g,m),cc in sorted(byarm.items())],
        refined_per_pair_receipt=pin(dest),initial_attribution=pin(R/'CAUSES_INITIAL.json'),
        edit_priority='An edited endpoint tied to its pre-edit full-copy component is causeiii even if the window detects only an induced copy; original >=24-parent classification is preserved in CAUSES_INITIAL. Categoryi/ii split is also reported under an any-positive-overlap sensitivity check.')
    dump('CAUSES',out)
    clock('attribution_audit_checkpoint',counts=counts,corrections=dict(corrections))

if __name__=='__main__':run()
