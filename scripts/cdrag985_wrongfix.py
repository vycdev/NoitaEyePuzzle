"""Preserve legacy calls; correct944 projection without changing the engine."""
from cdrag985_run import *
from cdrag985_recount import parse_input, position_physical

def project(entry,A):
    assert len(entry['prefixes'])==9
    assert all(s is not None and len(s)>=n for s,n in zip(entry['prefixes'],OPEN))
    return [[ALPH[A].index(c) for c in s[:n]] for s,n in zip(entry['prefixes'],OPEN)]

def consistent(crib,ct):
    for b in range(9):
        for d in range(9):
            for t in range(min(len(crib[b]),len(ct[d]))):
                if ct[b][:t+1]==ct[d][:t+1]:
                    if t>=len(crib[d]) or crib[b][t]!=crib[d][t]:return False
    return True

def freeze():
    clock('stage1_adapter_correction_freeze_before')
    menu=read(OG/'MENU.json')['alphabets']; selections=[]
    for rule,A in read(R/'PILOT_FREEZE985.json')['cells']:
        p,a=plant(f'{rule}_A{A}_0');true=[x[:n] for x,n in zip(a['source']['plaintext'],OPEN)]
        for index,e in enumerate(menu[str(A)]):
            if not all(s is not None and len(s)>=n for s,n in zip(e['prefixes'],OPEN)):continue
            crib=project(e,A)
            if crib!=true and consistent(crib,p['ciphertext']):break
        else:raise RuntimeError('No complete944 opening exists')
        assert list(map(len,crib))==OPEN
        selections.append(dict(rule=rule,A=A,index=index,entry=e['id'],crib=crib,crib_sha256=digest(crib)))
    write(R/'CONTROL_ADAPTER_CORRECTION985.json',dict(
        status='FROZEN_BEFORE_CORRECTED_CONTROL_CALLS',selections=selections,
        reason='Inherited972 wrong-entry selectors can contain extra continuation characters or missing bodies. The985 adapter passed these unprojected, violating the uniform1x/tie-closed caller precondition. Legacy wrong results earn0control credit; truth and structural-null inputs already have exact requested shapes and are unaffected.',
        preservation='Every original call, original freeze and production engine binary is preserved. No raw output or result is overwritten. The12 corrected controls supplement, rather than regrade, those diagnostics.',
        selector='First entry in frozen944 menu order with all9prefixes long enough forOPEN, projected to exactOPEN, consistent under equal whole ciphertext prefixes, and differing from the true development opening. Selection uses source content and public prefix geometry, never a solver outcome.',
        validation='Before corrected controls: a reduced shared-prefix fixture compares the closed985 crib with a mixed/omitted crib in unchanged972 and independent976, same exact key/text sets.',
        binary_sha256=sha(G/'drag985'),script_sha256=sha(__file__),reference972_additional_calls=1,reference976_additional_calls=1))
    clock('stage1_adapter_correction_freeze_checkpoint')

def run():
    f=read(R/'CONTROL_ADAPTER_CORRECTION985.json');assert f['binary_sha256']==sha(G/'drag985')
    assert f['script_sha256']==sha(__file__)
    clock('stage1_adapter_correction_before')
    rng=random.Random(985015000);N=11;A=3;rule='H3';q=list(range(N));rng.shuffle(q);w=[1,0,1,0,1,0]
    pt=[[0,1,0,2,1,0],[0,1,1,0,2]];ct=position_physical(pt,w,q,rule,A,N)
    free=rng.sample(range(N),3);allowed=[[int(p==q[c] or (c in free and p in [q[x] for x in free])) for p in range(N)] for c in range(N)]
    fixed=q[:]
    for c in free:fixed[c]=-1
    mixed=[pt[0][:2],[]];closed=[x[:2] for x in pt]
    assert ct[0][:2]==ct[1][:2]
    r,h=call('control_adapter985_projection',ct,closed,A,rule,N=N,domain=2,canonical=False,maxhits=0,cap=20,vocab=[[0],[1],[0,1]],allowed=allowed)
    r972,h972=Ref972().run(ct,mixed,A,rule,N=N,domain=2,canonical=False,allowed=allowed)
    r976,h976=ref976('control_adapter985_projection',ct,mixed,A,rule,N=N,domains=[list(range(2)) for _ in range(6)],fixed=fixed)
    assert r['native']['exhaustive'] and r972['exhaustive'] and r976['exhaustive']
    assert set(map(signature,h))==set(map(signature,h972))==set(map(signature,h976))
    write(R/'ADAPTER_CONTROL985.json',dict(status='PASS',keys=len(h),sets_equal=True,reference972=r972,reference976=r976,closed_crib=closed,mixed_crib=mixed,scope='Equal complete ciphertext prefixes transfer the omitted crib without adding an unsupported constraint.'))
    rows=read(R/'PILOT985.json')['rows'];skips=read(R/'PILOT985.json')['skips']
    for r in rows:
        if r['kind']=='wrong1x':r['kind']='legacy_wrong_unprojected';r['primary']=False;r['control_credit']=False
    for sel in f['selections']:
        rule,A=sel['rule'],sel['A'];p,a=plant(f'{rule}_A{A}_0');pt=a['source']['plaintext']
        assert consistent(sel['crib'],p['ciphertext']) and list(map(len,sel['crib']))==OPEN
        shape=next(x['shape'] for x in rows if x['rule']==rule and x['A']==A)
        w=[x%(12 if rule=='H2' else (3 if j<3 else 4) if rule=='H3' else 13 if rule=='B3' else 16 if rule=='L1' else A) for j,x in enumerate(a['word'])]
        name=f'pilot_{rule}_A{A}_0_wrong1x_corrected';clock('stage1_corrected_wrong_before',name=name)
        r,h=call(name,p['ciphertext'],sel['crib'],A,rule,shape=shape,truth=dict(plaintext=pt,word=w,q=a['q']))
        correct=[]
        for hit in h:
            assert position_physical(hit['plaintext'],hit['word'],hit['q'],rule,A,83)==p['ciphertext']
            correct.append(sum(x==y for b,c in zip(hit['plaintext'],pt) for x,y in zip(b,c)))
        r.update(kind='wrong1x',plant=0,cell=f'{rule}/A{A}',S_star=next(x['S_star'] for x in rows if x['rule']==rule and x['A']==A),selected_correct=correct[0] if correct else None,all_correct=correct,all_reencrypt=True,exact_selected=bool(correct and correct[0]==1027),primary=True,menu_entry=sel['entry'])
        rows.append(r);write(R/'PILOT985.json',dict(rows=rows,skips=skips))
        clock('stage1_corrected_wrong_checkpoint',name=name,status=r['native']['status'],hits=len(h))
    clock('stage1_adapter_correction_checkpoint',corrected_controls=len(f['selections']))
if __name__=='__main__':globals()[sys.argv[1]]()
