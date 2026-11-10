"""Finite and full-size correctness controls for the row-only puzzle solver."""
from tf1281_baseline import *
def full_rows(T, free=()):
    free=set(free)
    return {str(j):{str(r):v for r,v in enumerate(row) if (j,r) not in free} for j,row in enumerate(T)}
def checks(p,output):
    clock('stage0_controls',True); rows=[];roundtrip=0
    for i in range(10):
        pp,aa=plant('EN' if i%2==0 else 'FI',1278000000000+i,.75)
        model.verify(pp,aa);fw=forward(pp,aa['T'])
        assert fw['complete'] and fw['plaintext']==aa['plaintext'];roundtrip+=sum(map(len,aa['plaintext']))
        # Three genuinely selectable rows: replace one frequent action with
        # identity, and free three of its diagonal sites. The solver chooses
        # identity or an allowed 3-cycle, while every other row stays hard.
        j=next(x for x in aa['plaintext'][0] if x not in (0,))
        aa['T'][j]=list(range(83));pp['ciphertext']=model.physical(aa['plaintext'],aa['T'],aa['q'])
        model.verify(pp,aa)
        free=[(j,r) for r in (1,2,4)]
        z=dict(pp,fixed_rows=full_rows(aa['T'],free),cap=p['cap'],max_texts=1)
        result=Completion(z,str(output)+f'.control_{i}').run_completion()
        assert result['keys'],result
        k=result['keys'][0];model.verify(z,k)
        assert k['plaintext']==aa['plaintext'],'THREE_ROW_CONTROL_TEXT_WRONG'
        rows.append(dict(seed=aa['seed'],language=aa['language'],freed=free,status=result['status'],seconds=result['seconds'],rounds=result['progress']['rounds'],exact_text=True))
    # A wrong hard unit contradicts a supplied, independently verified key.
    wrong=dict(pp,fixed_rows=full_rows(aa['T']),cap=p['cap'])
    wrong['fixed_rows']['0']['0']=1
    rr=Completion(wrong,str(output)+'.wrong_fixed').run_completion()
    assert rr['status']=='UNSAT' and not rr['keys'],'WRONG_FIXED_ROW_SILENT_REPAIR'
    # A complete legal alternative action is rejected by observations, rather
    # than just by a duplicate-column error. Search a deterministic mutation.
    alt=model.uniform_key(1278000009999)['T'];badT=[r[:] for r in aa['T']]
    def rejected(j):
        test=[r[:] for r in aa['T']];test[j]=alt[j]
        return not forward(pp,test)['complete']
    j=next(j for j in range(1,27) if alt[j]!=badT[j] and rejected(j))
    badT[j]=alt[j];assert model.legal(badT)
    bad=dict(pp,fixed_rows=full_rows(badT),cap=p['cap'])
    br=Completion(bad,str(output)+'.wrong_legal_move').run_completion()
    assert br['status']=='UNSAT' and not br['keys'],'WRONG_LEGAL_FIXED_MOVE_ACCEPTED'
    # Enumerate every legal six-card move independently; compare complete
    # text sets, including the text-blocking uniqueness route.
    n=6;a=2;key=model.uniform_key(1278006,n,a);pt=[[0,0,1,1,0,1],[0,0,1,0,1]]
    tiny=dict(n=n,a=a,ciphertext=model.physical(pt,key['T'],key['q'],n,a),crib=[[0,0,None,None,None,None],[0,0,None,None,None]],copies=[[0,2,1,2,1]],fixed_q=key['q'],fixed_actions={'0':list(range(n))},cap=p['cap'],fixed_rows={'0':dict(enumerate(range(n)))},max_texts=1000)
    expected=set();keycount=0;legalcount=0
    for perm in itertools.permutations(range(n)):
        T=[list(range(n)),list(perm)]
        if not model.legal(T,n,a,2):continue
        legalcount+=1;decoded=model.decode(tiny['ciphertext'],model.pulls(T,n),key['q'],n,a)
        if decoded is None:continue
        kk=dict(T=T,q=key['q'],plaintext=decoded)
        try:model.verify(tiny,kk)
        except AssertionError:continue
        # Physical swaps independently verify the pull-decoder candidate.
        assert model.physical(decoded,T,key['q'],n,a)==tiny['ciphertext']
        keycount+=1;expected.add(json.dumps(decoded))
    got=Completion(tiny,str(output)+'.tiny').run_completion()
    actual={json.dumps(k['plaintext']) for k in got['keys']}
    assert got['enumeration_exhausted'] and actual==expected and expected,(got,len(expected))
    prefix=truncated(tiny);pk=dict(T=key['T'],q=key['q'],plaintext=prefix['crib'])
    proof=row_proofs(dict(prefix=prefix,prefix_key=pk,cap=p['cap']),str(output)+'.tiny_proofs')
    assert proof['status']=='PASS',proof
    prefix_keys=[]
    for perm in itertools.permutations(range(n)):
        T=[list(range(n)),list(perm)]
        if not model.legal(T,n,a,2):continue
        kk=dict(T=T,q=key['q'],plaintext=prefix['crib'])
        try:model.verify(prefix,kk)
        except AssertionError:continue
        prefix_keys.append(T)
    for row in proof['queries']:
        fixed=all(T[row['letter']][row['row']]==row['value'] for T in prefix_keys)
        assert fixed==(row['status']=='FIXED_UNSAT'),'TINY_ROW_PROOF_DISAGREES'
    out=dict(status='PASS',keys=[],roundtrips=10,roundtrip_characters=roundtrip,three_row_controls=rows,three_row_exact=sum(r['exact_text'] for r in rows),wrong_fixed_row_status=rr['status'],wrong_legal_move_status=br['status'],tiny=dict(n=n,a=a,legal_keys=legalcount,compatible_keys=keycount,distinct_texts=len(expected),solver_texts=len(actual),exhaustive_sets_equal=True,enumeration_exhausted=True,prefix_compatible_keys=len(prefix_keys),row_proofs_checked=len(proof['queries']),all_row_classes_equal=True))
    write(output,out);return out
