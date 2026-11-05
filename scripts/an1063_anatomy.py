"""Answer-derived diagnostics only after each whole campaign output seal."""
from an1063_common import *
def main():
    clock('new_anatomy_before');rows=[]
    for role in ['development','gate']:
        sp=R/f'{role.upper()}_OUTPUT_SEAL1063.json'
        if not sp.exists():continue
        seal=read(sp);assert seal['complete'];cases={c['name']:c for c in read(R/f'{role.upper()}_INPUT_SEAL1063.json')['cases']}
        for s in seal['streams']:
            c=cases[s['case']]
            if c['kind']!='plant':continue
            ans=read(c['answer']['path']);out=[json.loads(v) for v in Path(s['stage']['output']['path']).read_text().splitlines()];rr=[v for v in out if v['type']=='root'];fin=[v for v in out if v['type']=='root_finish'];best=[v for v in out if v['type']=='anneal_best'];selected=[v for v in out if v['type']=='witness'];rid=27*ans['w'][0]+ans['w'][1]
            states=[dict(keyword=v['keyword'],at_true_root=v['keyword']==ans['w'],names_right=sum(x==y for x,y in zip(v['q'],ans['q']))) for v in best]
            visited={tuple(v['keyword']) for v in rr}
            rows.append(dict(role=role,case=c['case'],arm=s['arm'],true_root=ans['w'],true_root_rank=read(c['order']['path'])['order'].index(rid)+1,true_root_visits=sum(v['keyword']==ans['w'] for v in rr),true_root_legal_visits=sum(v['keyword']==ans['w'] and v['legal'] for v in rr),distinct_visited_legal_roots=len({tuple(v['keyword']) for v in rr if v['legal']}),distinct_visited_roots=len(visited),all729_root_propagations_observed=visited=={(x,k,0,0) for x in range(27) for k in range(27)},started_root_visits=len(rr),per_root_native_seconds=[dict(keyword=list(word),seconds=sum(v['seconds'] for v in fin if tuple(v['keyword'])==word),turns=sum(tuple(v['keyword'])==word for v in fin)) for word in sorted({tuple(v['keyword']) for v in fin})],true_root_native_seconds=sum(v['seconds'] for v in fin if v['keyword']==ans['w']),best_states=states,selected_key_names_right=sum(x==y for x,y in zip(selected[0]['q'],ans['q'])) if selected else None,selected_key_root_is_true=selected[0]['keyword']==ans['w'] if selected else None,first_emission_seconds=selected[0]['seconds_at_emit'] if selected else None))
    # The full trace is ignored bulk; publish only root/time/name summaries.
    write(G/'NEW_ANATOMY_FULL1063.json',dict(rows=rows))
    compact=[]
    for r in rows:
        legal_alloc=[z for z in r['per_root_native_seconds'] if z['seconds']>=.01]
        compact.append({**{k:v for k,v in r.items() if k!='per_root_native_seconds'},'nontrivial_root_allocations':legal_alloc})
    write(R/'NEW_ANATOMY1063.json',dict(rows=compact,full_trace=pin(G/'NEW_ANATOMY_FULL1063.json'),timing='Native per-root turn duration from frozen root_finish records; rounded output timestamps, wall/awake clock, not CPU accounting. Best-state comparisons are post-answer diagnostics, never a selection rule.'))
    clock('new_anatomy_checkpoint',cases=len(rows))
if __name__=='__main__':main()
