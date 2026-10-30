"""Build the new proportional two-voice family and freeze before packets."""
from common546 import *
import math, random, shutil
sys.path.insert(0,str(OLD))
from design523 import group, seed
def family(B,A):
    # Same DUET reader sampling/route shuffle/right-step rules, generalized sizes.
    r=random.Random(seed('prototype','DUET83',A,None))
    counts=[(A*B+41)//83,A-(A*B+41)//83]
    voices=[];route=[];reads=[];off=0
    for j,(n,c) in enumerate(zip((B,83-B),counts)):
        g=group('C'+str(n));R=r.sample(list(range(n)),c)
        assert 0<c<n
        voices.append(dict(**g,offset=off,readers=R));off+=n
        for p in R:route.append(j);reads.append(p)
    order=list(range(A));r.shuffle(order);route=[route[i] for i in order];reads=[reads[i] for i in order]
    steps=[];actions=[]
    for a in range(A):
        hs=[]
        for j,g in enumerate(voices):
            pool=list(range(g['n']))
            if j==route[a]:pool=[h for h in pool if all(g['mul'][h][p]!=reads[a] for p in g['readers'])]
            assert pool
            hs.append(r.choice(pool))
        steps.append(hs);actions.append([g['offset']+g['mul'][hs[j]][p] for j,g in enumerate(voices) for p in range(g['n'])])
    globalreads=[voices[j]['offset']+p for j,p in zip(route,reads)]
    assert all(actions[a][p]!=globalreads[a] for a in range(A) for p in globalreads)
    return dict(id='BLOCK'+str(B),A=A,N=83,voices=voices,route=route,read=reads,steps=steps,actions=actions,read_global=globalreads,initial=[0,0],state_count=B*(83-B))
def main():
    clock('stage1_before_theory_freeze')
    for x in ('tmp','cache'): (G/x).mkdir(parents=True,exist_ok=True)
    names=['source.cjs','tc109.cjs','core.cjs','k0.cjs','encoders.cjs','detector.cjs','machines523.cjs']
    for name in names:shutil.copyfile(OLD/name,D/name)
    shutil.copyfile(ROOT/'scripts/isomorph_selection_matched_20261028.cjs',D/'pmg_detector.cjs')
    # pmg_detector has root-relative imports; read-only original is the replay reference.
    (D/'pmg_detector.cjs').unlink()
    original=read(OLD/'PROTOTYPES.json')['prototypes'];new=[family(B,A) for B in BS for A in (27,30)]
    for A in (27,30):
        a=next(p for p in original if p['id']=='DUET83' and p['A']==A).copy()
        b=next(p for p in new if p['id']=='BLOCK41' and p['A']==A).copy();a.pop('id');b.pop('id');assert a==b
    save('FAMILY.json',dict(prototypes=new,reader_counts='round(A*B/83), remaining A; round-half-up; every voice has at least one reader and one unused site',B41_equals_DUET83=True))
    closure=read(OLD/'PIPELINE_INPUT_CLOSURE.json')['files']
    paths={x['path'] for x in closure}
    paths.update(str(p.relative_to(ROOT)) for p in [OLD/'PROTOTYPES.json',OLD/'design523.py',OLD/'common523.py',ROOT/'scripts/isomorph_selection_matched_20261028.cjs',OLD/'second523.py',OLD/'physical.py'])
    pins=[pin(ROOT/p) for p in sorted(paths)]
    for x in closure:assert pin(ROOT/x['path'])==x
    save('INPUTS.json',dict(files=pins,copies=[dict(source=pin(OLD/n),copy=pin(D/n)) for n in names],owned_paths=[str(D.relative_to(ROOT)),'notes/INTRANSITIVE_BLOCK_ORBIT_TEST_20261030.md','notes/pending/step546_IDEAS_ROWS.md'],eye_stage5_only=['data/derived/messages.json','results/isomorph_selection_matched_20261028/DETECTOR_REPLAY.json'],scope='No target reads or hashes before stage5; no private input or scratch search. Read-only public source dependency closure.'))
    save('PROTOCOL.json',dict(start_utc=START.isoformat(),cap_s=CAP,delivery_reserve_s=1200,threads=1,synthetic_until_stage5=True,
      source='523 unchanged TB3, A+BE3 source, natural public nine books; EDIT_NAMESPACE remains523000000; same opening tree/1027-character lengths; new trial namespaces below',
      encoders='523 exact frozen prototypes, native group codec and K0. D shuffle uses original523 seed derivation with fresh trial numbers. Six proportional cyclic voices; no fitted keys.',
      pilot=dict(n=8,languages=dict(en=4,fi=4),namespace=546100000,arms=ARMS+['K0'],gate='For a or b, max(DICE24)<min(K0), OR one-sided exact paired signed-rank random-sign p<=.01 in direction DICE24<K0; ties use doubled midranks; zero differences omitted; stop NOT_SEPARABLE if neither endpoint passes.'),
      main=dict(n=32,languages=dict(en=16,fi=16),namespace=546200000,arms=ARMS+['K0']+FAMILY),
      detector='All canonical i<j two-sided maximal windows, length>=24, strength(length-distinct)>=3, literal_equalities<=length/4, prefix-trimmed exactly as523 and PMG. A-E plus ALL extras, no fixed count or selection of18 on synthetic groups.',
      statistics=dict(a='Largest undirected union component on all83 labels, isolated vertices included; all detected arrows including loops.',b='Same, retaining unordered edges appearing in at least2 distinct canonical detected windows. Reverse copies suppressed; overlapping windows are distinct supports, not independent evidence.',c='Unique unordered cross-block edges in(a), true label partition via D; also c_multi and per-passage arrow counts. K0 uses one83-label block, c=0 by convention.'),
      classification='Per passage, C0 is full natural covariance between its starting states. An arrow x->y is guaranteed if y=C0(x) and some aligned equal-plaintext occurrence has the current full covariance exactly C0; otherwise accidental/uncertified. Every full common-plaintext window is guaranteed. This conservative certification is stronger than merely lying in the same block; all cross-block edges are accidental. Count directed arrows once per canonical passage, classify every arrow, retain all witnesses/anatomy. Also record any local equal-input witness regardless of C0.',
      family=dict(B=BS,largest_block=[max(b,83-b) for b in BS],reader_counts='round(A*B/83) with half-up, remainder to second voice; route shuffle and legal right steps exactly DUET rules; same DUET prototype RNG seed for all sizes; BLOCK41 exactly DUET prototype'),
      controls=['exact hand graph and serialized packet route','full detector planted all-guaranteed fixture gives a=largest_block','full detector cross-block accidental fixture gives c>0','changed-file second-tree equality from empty storage, compare scientific results and exporter output, not just digest','actual-name exporter branch rehearsals and semantic corruption rejection'],
      verdict_order=['FAILED_CONTROL if any required control/replay/immutability check fails','NOT_SEPARABLE if pilot fails; no main/seal/Eye','If pilot passes: excluded arm iff both marginal reach counts at Eye a and b <=1/32. INTRANSITIVE_EXCLUDED iff all4 excluded and B* exists; PARTIAL_EXCLUSION iff1..3 excluded; otherwise NOT_SEPARABLE. If all4 excluded but no B* exists report NOT_SEPARABLE (bound unresolved).'],
      Bstar='Smallest tested largest block with inclusive add-one joint upper tail (1+count(a>=Eye.a AND b>=Eye.b))/33 >=.05. Discrete finite-prior consistency, not a universal bound or proof; no interpolation or monotonicity assumption.',
      labelling_bits='At partition B*+(83-B*), log2(83!/(B*! (83-B*)!)) is reduction in permitted relative-label permutations given a known partition. D remains arbitrary83!; this is not recovered key entropy or a universal secret-bit reduction.',
      stage4='Commit main receipts, protocol, code and thresholds then hash committed files before a single Stage5 target read. No target-key fit or decoding. Failed pilot forbids Stage5.',
      eye='One saved scientific Eye packet reading from data/derived/messages.json (strip c0); if absent use the exactly named saved detector replay only, and explicitly mark inability to re-detect as external blocker, no inferential verdict. Check canonical maps against saved replay; no raw input hash requested.'))
    save('START.json',dict(utc=START.isoformat(),clock='UTC elapsed conservatively charged as measured awake; owner states Mac never sleeps; interruption is charged',original_user_task='step546',resume_utc='2026-10-30T07:00:05Z'))
    clock('stage1_design_checkpoint')
if __name__=='__main__':main()
