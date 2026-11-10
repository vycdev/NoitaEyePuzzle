"""Independent direct-card replay and supplied-key short-edit checks."""
from ed1286_common import *

def independent_primary(ct,ws,base,edits):
    holes=set(map(tuple,edits));edge=set()
    for a,b in base:edge.add(tuple(sorted((tuple(a),tuple(b)))))
    for i in range(9):
        for j in range(i+1,9):
            for t in range(lcp(ct[i],ct[j])):edge.add(((i,t),(j,t)))
    for w in ws:
        for k in range(w['n']):
            a=(w['i'],w['s']+k);b=(w['j'],w['t']+k)
            if a not in holes and b not in holes:edge.add(tuple(sorted((a,b))))
    # Flood fill independently from the production union/find.
    adj=collections.defaultdict(list)
    for a,b in edge:adj[a].append(b);adj[b].append(a)
    component={}
    for b,nn in enumerate(L):
        for t in range(nn):
            a=(b,t)
            if a in component:continue
            root=a;todo=[a];component[a]=root
            while todo:
                for v in adj[todo.pop()]:
                    if v not in component:component[v]=root;todo.append(v)
    runs=[]
    for i in range(9):
        for j in range(i+1,9):
            for d in range(1-L[i],L[j]):
                q=[s for s in range(max(0,-d),min(L[i],L[j]-d)) if ((i,s),(j,s+d)) in edge]
                chunks=[]
                for s in q:
                    if chunks and s==chunks[-1][-1]+1:chunks[-1].append(s)
                    else:chunks.append([s])
                for chunk in chunks:
                    f={ct[i][s]:ct[j][s+d] for s in chunk}
                    runs.append((i,j,d,chunk[0],chunk[-1]+1,f))
    hits=cards=pairs=0;detail=[]
    for x,y in itertools.combinations(runs,2):
        if x[:3]!=y[:3]:continue
        i,j,d,s,e,f=x;_,_,_,t,u,g=y
        if s>t:s,e,t,u,f,g=t,u,s,e,g,f
        n=2*sum(component[i,k]!=component[j,k+d] for k in range(e,t))
        if 0<n<=4:
            cc=set(f)&set(g);h=sum(f[c]==g[c] for c in cc)
            pairs+=1;cards+=len(cc);hits+=h;detail.append((i,j,d,s,e,t,u,n,len(cc),h))
    return dict(pairs=pairs,cards=cards,agreements=hits,detail=sorted(detail))

def run():
    clock('replay_before');items=[];full_checks=0;bound_checks=0
    # Every pilot packet, plus a deterministic ten references per language.
    rows=[json.loads(s) for s in (G/'ROWS.jsonl').read_text().splitlines()]
    selected=[r for r in rows if r['phase']=='pilot' or r['index']<10]
    for row in selected:
        stem=f'{row["phase"]}_{row["language"]}_{row["law"]}_{row["index"]}'
        x=read(G/'plants'/f'{stem}.json');ct=x['solver']['ciphertext'];g=geometry()['S3']
        z=independent_primary(ct,g['windows'],g['fixed_background'],g['edit_cells'])
        assert [z['pairs'],z['cards'],z['agreements']]==[x['oracle']['eligible_pairs'],x['oracle']['cards'],x['oracle']['agreements']]
        if x['detected'] is not None:
            inp=read(G/'plants'/f'{stem}_repair_in.json');edits=x['repair']['optimal_sets'][0]
            d=independent_primary(ct,inp['windows'],inp['base'],edits)
            assert [d['pairs'],d['cards'],d['agreements']]==[x['detected']['eligible_pairs'],x['detected']['cards'],x['detected']['agreements']]
        answer=x['answer'];_,states=encode(answer['plaintext'],answer['reset_deck'],answer['moves'],trace=True)
        for p in x['oracle']['pairs']:
            i,j=p['i'],p['j'];s=p['left'][0];t=s+p['offset'];u=p['right'][0];v=u+p['offset']
            F=compose(states[j][t],inverse(states[i][s]));H=compose(states[j][v],inverse(states[i][u]))
            for card,a,b in p['arrows']:assert F[card]==a and H[card]==b
            full_checks+=len(p['arrows'])
            width=sum(a!=b for a,b in zip(F,H))
            if row['law']!='C0nd':assert width<=p['n']*(4 if row['law']=='L1249' else int(row['law'][1:]));bound_checks+=1
        items.append(dict(stem=stem,oracle_pairs=z['pairs'],oracle_cards=z['cards'],detected_replayed=x['detected'] is not None))
    # Replay the one selected Eye result, never fit or decode it.
    ct=eye();eye_checks={}
    for tag,br in contract().items():
        got=independent_primary(ct,br['original_windows'],br['background'],br['best_edit_cells']);want=read(R/'EYE_SELECTED.json')[tag]
        assert [got['pairs'],got['cards'],got['agreements']]==[want['eligible_pairs'],want['cards'],want['agreements']]
        eye_checks[tag]={k:got[k] for k in ('pairs','cards','agreements')}
    dump('REPLAY',dict(passed=True,synthetic_packets=len(items),independent_direct_primary_replays=items,known_key_direct_arrows=full_checks,narrow_full_map_width_checks=bound_checks,eye=eye_checks,formula_checks=read(R/'ALGEBRA.json')['pairs']))
    clock('replay_checkpoint',synthetic_packets=len(items),known_key_arrows=full_checks,width_checks=bound_checks)
if __name__=='__main__':run()
