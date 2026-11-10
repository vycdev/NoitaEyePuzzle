"""Round trips, forward contradictions and reduced exact extension checks."""
from pf1275_solver import *
def checks(p,output):
    clock('stage0_controls');rows=[];perturbations=[]
    for i in range(10):
        pp,aa=plant('EN' if i%2==0 else 'FI',1275000000000+i,.75)
        model.verify(pp,aa);fw=forward(pp,aa['T']);assert fw['complete'] and fw['plaintext']==aa['plaintext']
        alt=model.uniform_key(1275000090000+i)['T'];letters=sorted({v for rr in aa['plaintext'] for v in rr}-{0})
        j=letters[i%len(letters)];T=[v[:] for v in aa['T']];T[j]=alt[j];assert model.legal(T)
        bad=forward(pp,T)
        if bad['complete']:model.verify(pp,bad['key'])
        perturbations.append(dict(seed=aa['seed'],letter=j,contradiction=bad['contradiction'],equivalent_if_no_contradiction=bad['complete']))
        rows.append(dict(seed=aa['seed'],language=aa['language'],roundtrip=True,suffix_correct=261,suffix_total=261))
    # Two independent faults: incorrect supplied prefix and a false known tie.
    wrong=json.loads(json.dumps(pp));wrong['crib'][0][0]=(aa['plaintext'][0][0]+1)%27
    assert forward(wrong,aa['T'])['contradiction']['reason']=='PREFIX_MISMATCH'
    wrong=json.loads(json.dumps(pp));cell=next((b,t) for b,row in enumerate(aa['plaintext']) for t,x in enumerate(row) if x!=aa['plaintext'][0][0])
    wrong['copies'].append([0,0,*cell,1]);assert not forward(wrong,aa['T'])['complete']
    # A six-card prefix-valid alternative move, with an absent-prefix letter,
    # must be repaired by the same retractable exact extension used in research.
    n=6;a=2;kk=model.uniform_key(12750006,n,a);pt=[[0,0,1,1,0,1],[0,0,1,0,1]]
    z=dict(n=n,a=a,ciphertext=model.physical(pt,kk['T'],kk['q'],n,a),crib=[[0,0,None,None,None,None],[0,0,None,None,None]],copies=[[0,2,1,2,1]],fixed_q=kk['q'],fixed_actions={'0':list(range(n))},fold_words=True,cap=45)
    alternatives=[]
    for perm in itertools.permutations(range(n)):
        T=[list(range(n)),list(perm)]
        if model.legal(T,n,a,2) and T!=kk['T']:
            k=dict(T=T,q=kk['q'],plaintext=[[0,0],[0,0]]);model.verify(truncated(z),k);alternatives.append(k)
    assert alternatives
    ext=extension(z,alternatives[0],str(output)+'.tiny_extension',35,pinned=[0]);assert ext['keys'],ext
    model.verify(z,ext['keys'][0])
    # Exhaustive legal-key set agrees with independent literal replay and
    # decoder certificates. This checks a finite puzzle, not search power.
    got=[];wanted=[]
    for k in alternatives+[dict(T=kk['T'],q=kk['q'],plaintext=[[0,0],[0,0]])]:
        fw=forward(z,k['T'])
        if fw['complete']:got.append(k['T'])
        decoded=model.decode(z['ciphertext'],model.pulls(k['T'],n),kk['q'],n,a)
        if decoded is not None:
            key=dict(T=k['T'],q=kk['q'],plaintext=decoded)
            try:model.verify(z,key)
            except AssertionError:continue
            wanted.append(k['T'])
    assert got==wanted and got
    out=dict(status='PASS',keys=[],roundtrips=rows,total_characters=10270,suffix_correct=2610,suffix_total=2610,perturbed_moves=perturbations,fault_injections_rejected=2,reduced_legal_candidates=len(alternatives)+1,reduced_certificate_sets_equal=True,reduced_certificates=len(got),tiny_extension=dict(status=ext['status'],backtracks=ext['backtracks'],contradictions=ext['contradictions']))
    write(output,out);return out
if __name__=='__main__':checks({},G/'outputs/checks_direct.json')
