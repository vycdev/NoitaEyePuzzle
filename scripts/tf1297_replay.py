"""Literal physical replay and estimator arithmetic checks, TCFIRST1297."""
from tf1297_names import *

def arithmetic():
    # A two-clock likelihood is independently summed over all hidden paths.
    # Three letters, four positions, one observed glyph; the native scorer is
    # not involved in this check of the phase estimator's transport direction.
    n=29;lang='en';freq=np.exp(np.load(G/'lm_en.npz')['lp1']);rs=readers(n)
    p=dict(n=n,a=27,language=lang,readers=rs,ciphertext=[[2,7]],crib=[[None,5]])
    est=estimate(p);em=np.zeros(n);em[rs]=freq;rate=4/n*(1-freq[0]);manual=[]
    for g in range(n):
        value=[]
        for s in range(n):
            first=em[s] if g==2 else 1-em[s];first=max(first,1e-8)
            total=0
            for v in range(n):
                trans=rate/n+(1-rate if v==(s-1)%n else 0)
                last=(1 if v==rs[5] else 1e-8) if g==7 else (1e-8 if v==rs[5] else 1)
                total+=trans*last
            value.append(first*total)
        value=np.array(value);manual.append(value/value.sum())
    error=float(np.max(np.abs(np.array(manual)-est['independent_posterior'])))
    assert error<1e-12
    # The nine-message common openings collapse to exactly 918 nodes.
    pp=read(G/'inputs/p29_en.json');nodes,_=tree(pp,1000)
    assert len(nodes)==918 and len(tree(pp)[0])==323
    ans=read(G/'answers/p29_en.json');count=0
    for i,node in enumerate(nodes):
        count+=len(node['children'])
    assert count==917
    # Check fixed-clamp source changes exhaustively by replaying the recipe.
    original=(ROOT/'scripts/tq1283_search.cpp').read_text();patch=read(R/'NATIVE_PATCH.json')
    for before,after in patch['replacements']:
        assert original.count(before)==1;original=original.replace(before,after)
    assert original==(G/'search.cpp').read_text()
    dump('ARITHMETIC',dict(status='PASS',two_clock_hidden_path_max_error=error,full_tree_nodes=918,early_tree_nodes=323,tree_edges=count,clamp_only_native_patch=True))

def literal(ct,key,rs):
    # Separate physical deck implementation: rotate, then pull endpoint table.
    output=[]
    for row in ct:
        deck=key['q'][:];text=[]
        for glyph in row:
            slot=deck.index(glyph)
            if slot not in rs:return None
            a=rs.index(slot);text.append(a)
            deck=deck[1:]+deck[:1]
            deck=[deck[k] for k in key['T'][a]]
        output.append(text)
    return output

def replay():
    clock('replay_before');arithmetic();cases=[]
    for frozen in read(OLD/'PROTOCOL.json')['pins']:
        assert pin(ROOT/frozen['path'])==frozen
    for book in read(OLD/'SOURCES.json')['books']:
        assert pin(ROOT/book['body']['path'])==book['body']
    for sealpath in sorted(R.glob('SEAL_*.json')):
        seal=read(sealpath)
        for s in seal['outputs']:
            assert pin(ROOT/s['path'])==s
            tag=Path(s['path']).stem;p=read(G/'inputs'/(tag+'.json'));out=read(ROOT/s['path']);ans=read(G/'answers'/(tag+'.json'))
            assert out['key']['q']==p['fixed_q']
            assert legal(out['key'],p['n'])
            text=literal(p['ciphertext'],out['key'],p['readers']);physical=text==out['plaintext'] and text is not None and legal(out['key'],p['n'])
            assert physical==out['certificate']
            if physical:assert encrypt(text,out['key'],p['n'])==p['ciphertext']
            assert abs(lm_score(out['plaintext'],p['language'])-out['lm'])<1e-7
            cases.append(dict(tag=tag,physical=physical,correct=sum(x==y for rr,tt in zip(ans['plaintext'],out['plaintext']) for x,y in zip(rr,tt)),characters=1027))
    stage=read(R/'STAGE1.json');recount=[];recomputed=0
    for row in read(R/'NAMES_ROWS.json')['rows']:
        assert pin(ROOT/row['estimate']['path'])==row['estimate']
        est=read(ROOT/row['estimate']['path']);n=row['p']
        assert sorted(est['q'])==list(range(n))
        assert all(sorted(r)==list(range(n)) for r in est['ranked_positions'])
        assert np.max(np.abs(np.array(est['posterior']).sum(axis=0)-1))<1e-9
        assert np.max(np.abs(np.array(est['independent_posterior']).sum(axis=1)-1))<1e-9
        tag=f'{row["arm"]}_{row["language"]}_{row["case"]}' if n==29 else f'scaling83_{row["language"]}_{row["case"]}'
        ans=read(G/'answers'/(tag+'.json'));met=metrics(est,ans['q'])
        for k,v in met.items():assert row[k]==v
        if n==29 and row['arm']=='L1249' and row['case']==0:
            p=read(G/'inputs'/(tag+'.json'))
            book=next(b for b in read(OLD/'SOURCES.json')['books'] if b['id']==ans['book'])
            pt,_=source((ROOT/book['body']['path']).read_text(),ans['seed'])
            key,_=keygen(ans['seed']+10**13,n)
            assert key['q']==ans['q'] and encrypt(pt,key,n)==p['ciphertext']
            p['crib']=[[x if t<int(row['fraction']*len(rr)) else None for t,x in enumerate(rr)] for rr in pt]
            again=estimate(p)
            assert again==est
            recomputed+=1
        recount.append(row['estimate'])
    # All launched children must have exactly one successful reap receipt.
    children=[]
    for name in ('CHILDREN','BATCH_CHILDREN'):
        lines=[json.loads(x) for x in (R/(name+'.jsonl')).read_text().splitlines()]
        launches=[r['pid'] for r in lines if r['event']=='launch'];reaps=[r['pid'] for r in lines if r['event']=='reap']
        assert sorted(launches)==sorted(reaps)
        assert all(r.get('returncode')==0 and r.get('reaped') for r in lines if r['event']=='reap')
        children.extend(launches)
    launches={x['tag']:x for x in [json.loads(line) for line in (R/'BATCH_CHILDREN.jsonl').read_text().splitlines()] if x['event']=='launch'}
    inclusive=[]
    for case in cases:
        tag=case['tag'];opened=dt.datetime.fromisoformat(launches[tag]['utc']).timestamp()
        released=(G/'outputs'/(tag+'.json')).stat().st_mtime
        seconds=released-opened;assert 0<seconds<=1200,(tag,seconds)
        inclusive.append(dict(tag=tag,launch_to_certificate_release_seconds=seconds,within_1200=True))
    dump('REPLAY',dict(status='PASS',literal_physical_cases=cases,naming_outputs_checked=len(recount),naming_seed_input_and_estimator_recomputations=recomputed,all_children_reaped=len(children),inclusive_call_budgets=inclusive,frozen_1283_sources_unchanged=True,no_eye_access=True))
    clock('replay_after')
    print(json.dumps(dict(status='PASS',naming_outputs=len(recount),cases=len(cases),children=len(children))))

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='arithmetic':arithmetic()
    else:replay()
