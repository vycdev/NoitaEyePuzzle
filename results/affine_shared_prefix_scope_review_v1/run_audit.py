import hashlib, json, math, pathlib
ROOT=pathlib.Path.cwd(); AUD=ROOT/'results/affine_shared_prefix_scope_review_v1'
STARTED=json.loads((AUD/'STARTED.json').read_text(encoding='utf-8-sig'))
with (AUD/'EXECUTION.json').open('x',encoding='utf-8',newline='\n') as f:
    json.dump({'status':'EXECUTION_STARTED_AFTER_EXCLUSIVE_START_RECORD','menu_sha256':STARTED['menu_sha256']},f,indent=2);f.write('\n')
for row in STARTED['pins']:
    assert hashlib.sha256((ROOT/row['path']).read_bytes()).hexdigest()==row['sha256'],row['path']
menu=json.loads((AUD/'MENU.json').read_text(encoding='utf-8-sig'))
def comp(g,h,n):
    # Literal function composition: g after h.
    return (g[0]*h[0]%n,(g[0]*h[1]+g[1])%n)
def inv(g,n):
    ai=pow(g[0],-1,n)
    return (ai,(-ai*g[1])%n)
def apply(g,x,n):return (g[0]*x+g[1])%n
def units(n):return [a for a in range(n) if math.gcd(a,n)==1]
report={'status':'PASS','groups':{},'common_key_controls':{},'scope_findings':[]}
for case in menu['fixed_cases']:
    n=case['N'];U=units(n);G={(a,b) for a in U for b in range(n)};E=(1,0)
    # Full literal group closure, identities, inverses, right updates, and reference-0/coset fibers.
    pair_checks=0
    for g in G:
        assert comp(E,g,n)==g and comp(g,E,n)==g
        assert comp(g,inv(g,n),n)==E and comp(inv(g,n),g,n)==E
        assert apply(g,0,n)==g[1]
        for h in G:
            gh=comp(g,h,n);pair_checks+=1
            assert gh in G
            assert gh==((g[0]*h[0])%n,(g[0]*h[1]+g[1])%n)
            assert apply(gh,0,n)==(g[0]*h[1]+g[1])%n
    fibers={b:sum(1 for g in G if apply(g,0,n)==b) for b in range(n)}
    assert set(fibers.values())=={len(U)}
    # Full finite-point control over every nonidentity map and every point.
    fixed_hist={}
    for g in G-{E}:
        count=sum(apply(g,x,n)==x for x in range(n))
        fixed_hist[count]=fixed_hist.get(count,0)+1
        assert count<=1
    assert sum(fixed_hist.values())==len(G)-1
    # Common global GAK key and right-updating encryption, fixed by the menu.
    key={k:tuple(v) for k,v in case['key'].items()}
    translations=[e[1] for e in key.values()]
    assert len(key)==6 and len(set(translations))==6 and all(b!=0 for b in translations)
    assert all(a!=1 for a,b in key.values()) and all(e in G and e!=E for e in key.values())
    def encrypt(pt):
        s=E;out=[]
        for letter in pt:
            s=comp(s,key[letter],n) # right multiplication by common key action
            out.append(apply(s,0,n))
        return out
    l=encrypt(case['plaintext_left']);r=encrypt(case['plaintext_right'])
    assert l==case['expected_cipher_left'] and r==case['expected_cipher_right']
    assert l[0]!=r[0] and l[1:]==r[1:] and l[1]!=l[2]
    assert case['plaintext_left'][1:]!=case['plaintext_right'][1:]
    # Discrepancy is nonidentity, but does not stay constant when PT actions differ.
    sL=comp(comp(E,key[case['plaintext_left'][0]],n),key[case['plaintext_left'][1]],n)
    sR=comp(comp(E,key[case['plaintext_right'][0]],n),key[case['plaintext_right'][1]],n)
    d=comp(sR,inv(sL,n),n)
    assert d!=E and comp(d,sL,n)==sR
    # Controlled same-PT suffix: one equal output can be arranged, then a second
    # nonzero-translation common action diverges, in accord with the fixed-point lemma.
    if n==7: shared1=(2,6);shared2=(3,1)
    else: shared1=(2,n-1);shared2=(3,1)
    assert shared1 in G and shared2 in G and shared1[1]!=0 and shared2[1]!=0
    left_state=(2,1);right_state=(3,2)
    l1=comp(left_state,shared1,n);r1=comp(right_state,shared1,n)
    assert apply(l1,0,n)==apply(r1,0,n)
    l2=comp(l1,shared2,n);r2=comp(r1,shared2,n)
    assert apply(l2,0,n)!=apply(r2,0,n)
    # General conditional lemma is explicit: with identical right updates, d is fixed;
    # any two distinct shared outputs would be two fixed points of nonidentity d.
    # Exhaustively verify the fixed-point bound above over the full group.
    report['groups'][str(n)]={'group_order':len(G),'multiplier_count':len(U),'literal_composition_pair_checks':pair_checks,'identity_inverse_readout_coset_fiber_checks':'PASS','readout_fiber_size':len(U),'nonidentity_fixed_point_histogram':{str(k):v for k,v in sorted(fixed_hist.items())},'same_suffix_control_outputs':[[apply(l1,0,n),apply(r1,0,n)],[apply(l2,0,n),apply(r2,0,n)]],'differing_predecessor_discrepancy':list(d)}
    report['common_key_controls'][str(n)]={'key_actions':{k:list(v) for k,v in key.items()},'left_plaintext':case['plaintext_left'],'right_plaintext':case['plaintext_right'],'left_ciphertext':l,'right_ciphertext':r,'different_predecessor':True,'shared_suffix_ct':l[1:],'shared_suffix_varies':True,'shared_suffix_plaintext_actions_differ':True,'nonidentity_multipliers_used':True,'distinct_nonzero_action_cosets':len(set(translations))}
report['scope_findings']=[
 'The fixed-point implication is valid only conditionally: after two states differ at a predecessor, if both then right-multiply by the same plaintext-key elements, their discrepancy stays constant; two distinct matched readouts force that nonidentity affine map to fix two points, impossible for prime N.',
 'The two fixed common-key controls show that shared ciphertext alone does not establish shared plaintext: different suffix actions can produce two equal, varying readouts after distinct predecessor readouts, at both N=7 and N=83.',
 'The public note’s fixed-point lemma itself applies to every nonidentity affine map. Its §5 enumeration restricts to maps with b!=0 (moves reference point 0), but a differing predecessor readout p!=0 only implies d(p)!=p; it does not imply d(0)!=0. Maps (a,0) with a!=1 can move p while fixing 0 and are omitted from that enumeration. This omission does not invalidate the universal fixed-point lemma, but the enumeration is not literally exhaustive over every discrepancy allowed by a differing predecessor.',
 'Therefore shared-prefix CT structure alone cannot support the exclusion step without independent evidence that plaintext actions are identical throughout the matched segment and the common-key/right-update/point-readout model applies. This review makes no claim about any particular corpus or new community discovery.'
]
result_path=AUD/'COMPLETION.json'
with result_path.open('x',encoding='utf-8',newline='\n') as f:json.dump(report,f,indent=2,ensure_ascii=False);f.write('\n')
(AUD/'EXECUTION.json').write_text(json.dumps({'status':'EXECUTION_COMPLETE','result_sha256':hashlib.sha256(result_path.read_bytes()).hexdigest()},indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,indent=2,ensure_ascii=False))
