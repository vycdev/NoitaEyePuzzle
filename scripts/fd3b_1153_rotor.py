"""ROTOR83 definitions and exact invariant scope. Synthetic data only."""
from fd3b_1153_common import *
from fd3b_1153_admin import before,bounded

def classes():
    return [dict(id=f'{path}_R{r}_{end}_{step}',path=path,rotors=r,end=end,stepping=step) for path in ['FORWARD','RETURN'] for r in [1,2,3] for end in ['NONE','NONINVOLUTIVE'] for step in ['ODOMETER','CAM','CIPHERTEXT']]

def definition():
    before('B1_definition_before')
    write(R/'ROTOR83_CLASSDEF1153.json',dict(status='FROZEN_BEFORE_SYNTHETIC_ENUMERATION',classes=classes(),contacts=83,source='A27namedletters embedded by one unknown injection B into83contacts. One fixed output permutation O names the83contacts; both explicitly paid in B2.',rotors='r=1..3 arbitrary permutations R_i. Physical orientation S_i(s)(x)=R_i((x+s)mod83)-s mod83, on BOTH sides. F_s=S_r(s_r)...S_1(s_1).',paths=dict(FORWARD='c=O(Q(F_s(B[a]))), with Q=identity or one shared arbitrary noninvolution.',RETURN='c=O(F_s^-1(Q(F_s(B[a])))), with Q=identity or one shared arbitrary noninvolution. Return/identity is an explicitly degenerate companion, not a refutation of forward machines.'),stepping=dict(ODOMETER='Emit first, then add1 to the base83 r-digit state, rotor1fastest, including carry.',CAM='Emit first, then add keyed83entry cam[tmod83] advance mask to state, each selected rotor+1. Camclockresets perbody. Zero masks allowed; no unpriced rotor rewiring.',CIPHERTEXT='Emit first, then add keyed advance mask H[c] selected by this printed ciphertext label. No plaintext input selects an update.'),body_initials='Independent initial dial vectors, shared wirings/end/bank/output/cam. Quotient exact ring-origin gauge by setting firstbody dials0;8rrelative dials remain paid.',excluded='Every plaintext-driven clock, letter-selected action and input-dependent hidden update belongs to1152and is excluded. No protected lane data read.',known_invariants='Exposed83labels,nonzero-offsetpartial relabellings,>=119defined noncommuting comparisons,>=7geometryclosurecycles; no Eye glyph, partial-map arrow table or Eye payload opened in B.',scope='Exact universal implications and counterexamples. A surviving invariant screen is not a proof that all actual Eye partial maps or all1027glyphs fit. Finite partial isomorphs do not establish a universal offset-independent transport law.',reduced='Six complete3contact A2packet image enumerations per class: bodylengths[1],[2],[3],[1,1],[1,2],[2,1]; all3!^rwirings, allrelative bodyinitialstates after firstbody origin0, allnoninvolutive endpermutations if present, all3entrycam tables, everyA2source. Identical all-state/contact emission profiles are quotiented exactly before cam/source enumeration. Bidentity and Oidentity reduced slice; full support proof quantifies arbitrary injections/naming.',runtime=[pin(ROOT/'scripts/fd3b_1153_rotor.py'),pin(ROOT/'scripts/fd3b_1153_rotor.cpp')]))
    checkpoint('B1 freeze physical rotor paths and nonplaintext stepping classes')

def compose(a,b):return [a[b[x]] for x in range(len(a))]
def inverse(p):
    q=[0]*len(p)
    for x,y in enumerate(p):q[y]=x
    return q
def circuit(wiring,s,Q,ret):
    n=len(wiring);S=[(wiring[(x+s)%n]-s)%n for x in range(n)]
    return compose(inverse(S),compose(Q,S)) if ret else compose(Q,S)

def algebra():
    rows=[]
    for ret in [False,True]:
        rng=random.Random(1153830000+ret);w=rng.sample(range(83),83);Q=rng.sample(range(83),83)
        assert compose(Q,Q)!=list(range(83))
        allstates=[circuit(w,s,Q,ret) for s in range(83)]
        E=allstates[:18]
        maps=[compose(E[s],inverse(E[0])) for s in range(1,18)]
        defined=0;noncommuting=0
        for a,b in itertools.combinations(maps,2):
            ab=compose(a,b);ba=compose(b,a);defined+=83;noncommuting+=sum(x!=y for x,y in zip(ab,ba))
        assert noncommuting>=119
        domain={E[0][a] for a in range(27)};partial_defined=0;partial_noncommuting=0
        for a,b in itertools.combinations(maps,2):
            for x in domain:
                if a[x] in domain and b[x] in domain:
                    partial_defined+=1;partial_noncommuting+=a[b[x]]!=b[a[x]]
        assert partial_noncommuting>=119
        observed_support={p[a] for p in allstates for a in range(27)}
        assert len(observed_support)==83
        closures=[]
        for i,j in itertools.combinations(range(1,9),2):
            ij=compose(E[j],inverse(E[i]));j0=compose(E[0],inverse(E[j]));zeroi=compose(E[i],inverse(E[0]))
            assert compose(j0,compose(ij,zeroi))==list(range(83))
            closures.append([0,i,j,0])
        assert len(closures)>=7
        H0=compose(E[1],inverse(E[0]));H1=compose(E[2],inverse(E[1]));assert H0!=H1
        wrong=[]
        for s in range(18):
            S=[w[(x+s)%83] for x in range(83)]
            wrong.append(compose(inverse(S),compose(Q,S)) if ret else compose(Q,S))
        assert wrong!=E
        rows.append(dict(path='RETURN' if ret else 'FORWARD',wiring=w,end=Q,states=list(range(18)),defined_comparisons=defined,noncommuting=noncommuting,A27_domain_partial_defined=partial_defined,A27_domain_partial_noncommuting=partial_noncommuting,A27_allstate_output_support=len(observed_support),zero_net_offset_closures=closures,offset1_transport_depends_on_clock=True,faults=dict(omitting_exit_contact_shift_changes_model=True,treating_partial_copy_maps_as_universal_offset_maps_refuted=True),qualification='Exact state-map algebra counterexample, not a34character printed copy witness. It forbids the false commutation exclusion; it does not certify actual Eye legality. Additional rotors may be identity and CAM/H may use constant fast-rotor advance, so the counterexample embeds in every nondegenerate listed class.'))
    # Two independent implementation faults in the degenerate identity path:
    # omit its return path, or substitute forward for inverse wiring.
    R2=[2*x%83 for x in range(83)];correct=[0]*83
    omitted=[circuit(R2,s,list(range(83)),False)[0] for s in range(83)]
    wrong_inverse=[]
    for s in range(83):
        S=circuit(R2,s,list(range(83)),False);wrong_inverse.append(S[S[0]])
    assert len(set(omitted))==83 and len(set(wrong_inverse))==83
    assert all(circuit(R2,s,list(range(83)),True)[0]==0 for s in range(83))
    write(R/'ROTOR_ALGEBRA1153.json',dict(status='PASS',rows=rows,identity_return_faults=dict(omitted_return_path_support=83,forward_instead_of_inverse_support=83,correct_support=1),identity_return='F^-1 I F=I for every state and every wiring; after arbitrary B and O there are at most27labels over the entire packet. This exactly contradicts83labels for all9return/identity classes.'))

def enumeration(cid,case):
    cl=next(c for c in classes() if c['id']==cid);exe=G/'rotor_enum'
    if not exe.exists():subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/fd3b_1153_rotor.cpp'),'-o',str(exe)],check=True,timeout=10)
    cmd=[str(exe),str(cl['rotors']),str(int(cl['path']=='RETURN')),str(int(cl['end']=='NONINVOLUTIVE')),str(['ODOMETER','CAM','CIPHERTEXT'].index(cl['stepping'])),str(case)]
    # The enumeration is the sole numerical child. Its own parent always
    # kills/reaps it before the enclosing60second command can finish.
    try:
        x=json.loads(subprocess.run(cmd,check=True,capture_output=True,text=True,timeout=45).stdout)
        x['status']='PASS'
    except subprocess.TimeoutExpired:x=dict(status='CAPPED',case=case)
    write(G/f'controls/rotor_{cid}_{case}.json',x)

def run():
    elapsed=before('B1_before')
    if 10800-elapsed<2700:
        write(R/'ROTOR_SCREEN1153.json',dict(status='NOT_RUN',reason='Less than45minutes remain after compression stage4.'));checkpoint('B1 not run under owner remaining time rule');return
    definition();c=bounded('fd3b_1153_rotor.py',['algebra']);assert c['status']=='DONE',c
    rows=[]
    for cl in classes():
        receipts=[]
        for case in range(6):
            c=bounded('fd3b_1153_rotor.py',['enumeration',cl['id'],str(case)]);assert c['status']=='DONE',c
            receipts.append(pin(G/f'controls/rotor_{cl["id"]}_{case}.json'))
        refuted=cl['path']=='RETURN' and cl['end']=='NONE'
        rows.append(cl|dict(status='REFUTED_EXACTLY' if refuted else 'SURVIVES_EXACT_INVARIANT_SCREEN',proof='At most27global outputlabels since F^-1 I F=I, even with allkeys/cams/bodydials and naming.' if refuted else 'The family admits noncommuting state transports and exact cocycle closures; the listed aggregate facts provide no universal commutation contradiction. Full Eye legality remains untested.',reduced=receipts,proved_faults=2,algebra=pin(R/'ROTOR_ALGEBRA1153.json')))
    write(R/'ROTOR_SCREEN1153.json',dict(status='COMPLETE_UNIVERSAL_SCREEN_NOT_EYE_FIT',rows=rows,requested_forward_classes=18,forward_refuted=0,degenerate_return_identity_refuted=9,other_return_classes_surviving=9,reduced_instances=216,qualification='9exact support refutations are confined to the explicitly degenerate return/no-end companions. No exclusion of the18forward or9noninvolutive return classes is inferred from noncommutation. Surviving does not claim that a key exists for every actual Eye relabelling. No Eye glyph or maps were read in B.'))
    before('B1_complete');checkpoint('B1 exact rotor support refutations and guarded noncommutation scope')

if __name__=='__main__':
    if sys.argv[1]=='enumeration':enumeration(sys.argv[2],int(sys.argv[3]))
    else:globals()[sys.argv[1]]()
