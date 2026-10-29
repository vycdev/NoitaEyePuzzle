"""Two new observation-based tiny pilots; chosen reset cribs, NOT Eye recovery."""
import os
for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[name]='1'
import datetime as dt, hashlib, json, math, random, statistics, sys, time
from pathlib import Path
import marathon9_run as M
sys.path.insert(0,str(M.ROOT/'scripts'))
from sparse_action_run_20261029 import make_key
from sparse_action_verify_20261029 import encrypt, decrypt, equivalent, legal

IDEAS=[
 dict(id='S1',name='Matched reset-prefix transport',rank=1,cheap_minutes=2,conditional_plausibility=.8,
      method='For matched known suffix v,b, baseline output x=Enc(vb)[-1] and prepended-letter output y=Enc(avb)[-1] directly bind U_a(x)=y in D0=id gauge. Fill rows by exact observed pairs, never enumerate card paths.',
      overlap='IDEAS IM6-S01 observed-path quotient still branches over action choices; IM6-S03 joins reset supports. This method instead needs the exact same suffix after two reset prefixes and reads local rows directly. It is a strong matched-context oracle, not an improvement under the old observational input.',
      limitation='Natural passages do not supply arbitrary reset/prepend queries. Need a synthetic count of actually available matched contexts before considering eyes.'),
 dict(id='S2',name='One-face Hankel basis realization',rank=2,cheap_minutes=5,conditional_plausibility=.7,
      method='Build H[p,s]=1{Enc(ps0)[-1]=fixed face0}; distinct nonzero rows and separating columns give an exact N-dimensional permutation basis. Shifted tables H_a[p,s] identify action matrices and terminal reader columns; no path variables.',
      overlap='IDEAS IM6-S02 and step84 expand inverse-card paths. Earlier modular matrix-basis rows in IDEAS5290..5690 solve literal linear recurrences, not an observation Hankel of a permutation transducer. No exact closed Hankel realization test found.',
      limitation='Requires many chosen/reset known cribs and full rank; the real packet supplies only nine resets and sparse suffix matches.'),
 dict(id='S3',name='Permutation belief propagation',rank=3,cheap_minutes=60,conditional_plausibility=.2,
      method='Factor only repeated named-crib word relations; maintain doubly stochastic messages for S and letter defects, apply Sinkhorn normalization and reinforce exact row/column exclusions, then round and physically certify.',
      overlap='Earlier ring-assignment Hungarian/alternating cycleDP uses a different ring model and hard point estimates; compact CP and direct propagators use domains, not distributional messages over reusable word factors.',
      limitation='Loopy messages can reinforce false alignments; must beat a fixed tiny likelihood baseline without supplying maps.'),
 dict(id='S4',name='Passage graph with local gauge potentials',rank=4,cheap_minutes=120,conditional_plausibility=.3,
      method='Represent one face-transport potential per detected repeated passage and tie shared named crib letters across its endpoints; solve their common reader embedding and compressed prefix-word action equations before introducing any time-indexed paths.',
      overlap='IDEAS strong passage maps consistent suffix network (row near1747) verifies supplied maps; near-class composed solver guesses full word actions. This proposal infers reader/action embeddings from a sparse passage graph, with accidental windows latent.',
      limitation='A detected isomorph is not proof of equal plaintext, and clock-compatible local potentials need not extend to a single key.'),
 dict(id='S5',name='Swapped-crib commutator defect tomography',rank=5,cheap_minutes=30,conditional_plausibility=.01,
      method='Use reset cribs differing only by adjacent letters ab/ba and shared probe suffixes to measure a sparse commutator syndrome; intersect conjugated endpoint supports before recovering full actions.',
      overlap='IDEAS IM6-M04 screens a commutator key prior and the sigma audit tests commutation; neither is a chosen-crib endpoint-support recovery algorithm.',
      limitation='The crude support bound is <=8m, already vacuous at m16/N83; only cancellation-aware stronger bounds could make this useful.')]

class Oracle:
    def __init__(self,key,deadline):self._key=key;self.deadline=deadline;self.cache={};self.calls=0;self.characters=0
    def __call__(self,word):
        word=tuple(word);self.calls+=1
        if self.calls%256==0 and time.monotonic()>self.deadline:raise TimeoutError('600s per method cap')
        if word not in self.cache:
            self.cache[word]=encrypt(self._key,word)[-1];self.characters+=len(word)
        return self.cache[word]
    def receipt(self):return dict(calls=self.calls,unique_reset_bodies=len(self.cache),known_characters=self.characters)

def transport(n,a,oracle,rng):
    readers=[oracle([b]) for b in range(a)];u=[[None]*n for _ in range(a)];observed=set();contexts=[()]
    contexts += [tuple(rng.randrange(a) for _ in range(rng.randrange(1,9))) for _ in range(8*n)]
    used=0
    for v in contexts:
        used+=1
        for b in range(a):
            x=oracle(v+(b,));observed.add(x)
            for letter in range(a):
                y=oracle((letter,)+v+(b,))
                if u[letter][x] is not None and u[letter][x]!=y:return None,dict(reason='inconsistent local row')
                u[letter][x]=y
        if len(observed)==n:break
    info=dict(contexts=used,covered_sites=len(observed),complete=len(observed)==n)
    if len(observed)<n:return None,info
    if not all(sorted(row)==list(range(n)) for row in u):return None,dict(**info,reason='nonpermutation')
    return dict(D=list(range(n)),r=readers,U=u),info

def hankel(n,a,oracle,rng):
    # All accesses pass through a plaintext->terminal ciphertext interface;
    # hidden positions, actions and readers are never consulted by this learner.
    words=lambda:[()]+[tuple(rng.randrange(a) for _ in range(rng.randrange(1,9))) for _ in range(8*n-1)]
    prefixes=words();suffixes=words();table=[[int(oracle(p+s+(0,))==0) for s in suffixes] for p in prefixes]
    basis=[];signatures=set()
    for i,row in enumerate(table):
        sig=tuple(row)
        if any(row) and sig not in signatures:signatures.add(sig);basis.append(i)
    info=dict(row_rank=len(basis),prefixes=len(prefixes),suffixes=len(suffixes))
    if len(basis)!=n:return None,dict(**info,reason='rank deficient')
    columns=[table[i].index(1) for i in basis]
    hb=[[table[i][j] for j in columns] for i in basis]
    if hb!=[[int(i==j) for j in range(n)] for i in range(n)]:return None,dict(**info,reason='basis is not permutation')
    pp=[prefixes[i] for i in basis];ss=[suffixes[j] for j in columns];u=[]
    for letter in range(a):
        shift=[[int(oracle(p+(letter,)+s+(0,))==0) for s in ss] for p in pp]
        if any(sum(row)!=1 for row in shift) or any(sum(row[j] for row in shift)!=1 for j in range(n)):
            return None,dict(**info,reason='shift is not permutation')
        u.append([next(i for i,row in enumerate(shift) if row[j]) for j in range(n)])
    readers=[]
    for b in range(a):
        column=[int(oracle(p+(b,))==0) for p in pp]
        if sum(column)!=1:return None,dict(**info,reason='reader not one-hot')
        readers.append(column.index(1))
    deck=[oracle(s+(0,)) for s in ss]
    if sorted(deck)!=list(range(n)):return None,dict(**info,reason='deck not permutation')
    return dict(D=deck,r=readers,U=u),info

def freeze():
    M.clock('Stage C before freeze')
    assert not (M.OUT/'SOLVER_PROTOCOL.json').exists()
    for x in IDEAS:x['cheapness_times_plausibility']=x['conditional_plausibility']/x['cheap_minutes']
    p=dict(frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),ideas=IDEAS,code=M.pin(Path(__file__)),
           namespaces=dict(base=95200000,key='95200000+1000*N+case',query='key seed+100, algorithm-specific RNG streams'),
           cells=[dict(N=n,A=a,m=math.floor(16*n/83+.5),cases=8) for n,a in [(11,5),(13,6),(17,7)]],
           generator='Unchanged step84 make_key, canonical D0=id, independent common-cycle reader bank and legal per-letter actions. m=round-half-up(16N/83), representing m16, not step84 m8. Uniform synthetic named letters; no public-language/plaintext search.',
           source='Strong CHOSEN RESET CRIB oracle, terminal ciphertext only. Both methods see the same key but distinct fixed query schedules. This is not an observational recovery benchmark or an owner gate. Record actual queried body/character cost, rank and coverage.',
           caps=dict(per_method_total_seconds=600,stage_seconds=2100),
           validation='Seal learned key functions before evaluator reads planted comparisons. Independent physical inverse-position decoder, exact all-word equivalence and known query replay. Planted S is used ONLY after sealing to certify model membership in learned coordinates, not supplied to a learner. Holdout256 uniform letters, not exposed to learner.',
           historical_comparison='Step84 N11/440 generic6/8 median23.223105s; N13/624 0/8 andN17/952 0/8 at30s. Its sparse primary1.57439x/1x/1x. Different m, input access and query cost mean NO speedup or recovery comparison claim.',
           reused_validation=[M.pin(M.ROOT/'scripts/sparse_action_run_20261029.py'),M.pin(M.ROOT/'scripts/sparse_action_verify_20261029.py')])
    M.save('SOLVER_PROTOCOL.json',p);(M.OUT/'SOLVER_PROTOCOL.sha256').write_text(M.pin(M.OUT/'SOLVER_PROTOCOL.json')['sha256']+'\n')
    M.clock('Stage C frozen checkpoint')

def run():
    p=M.read('SOLVER_PROTOCOL.json');assert M.pin(Path(__file__))==p['code']
    assert M.pin(M.OUT/'SOLVER_PROTOCOL.json')['sha256']==(M.OUT/'SOLVER_PROTOCOL.sha256').read_text().strip()
    result={};allrows=[]
    for name,method in [('S1',transport),('S2',hankel)]:
        M.clock('Stage C '+name+' before pilot');begin=time.monotonic();deadline=begin+600;rs=[]
        for cell in p['cells']:
            n,a,m=cell['N'],cell['A'],cell['m']
            for i in range(8):
                seed=95200000+1000*n+i;key=make_key(n,a,m,random.Random(seed),'sparse')
                oracle=Oracle(key,deadline);t=time.monotonic()
                learned,info=method(n,a,oracle,random.Random(seed+(100 if name=='S1' else 200)))
                seconds=time.monotonic()-t
                # Output is sealed before answer-based evaluation.
                ident=f'{name}_n{n}_{i}';target=M.GEN/(ident+'_learned.json');target.write_text(json.dumps(learned)+'\n')
                seal=M.pin(target);success=False;checks={}
                if learned:
                    eq=equivalent(key,learned);hold=[random.Random(seed+999+t).randrange(a) for t in range(256)]
                    recovered,valid=decrypt(learned,encrypt(key,hold));replay=all(encrypt(learned,w)[-1]==y for w,y in oracle.cache.items())
                    # Map the planted S into the learned deck coordinates solely
                    # as an evaluator membership certificate, never as solver data.
                    inv=[learned['D'].index(c) for c in range(n)]
                    shared=[inv[key['S'][learned['D'][j]]] for j in range(n)]
                    membership=legal({**learned,'S':shared},m,'sparse')
                    success=bool(eq['equivalent'] and valid and recovered==hold and replay and membership['legal'])
                    checks=dict(all_word_equivalence=eq,held_exact=valid and recovered==hold,held_characters=256,all_queries_replay=replay,evaluator_only_membership=membership)
                r=dict(id=ident,N=n,A=a,m=m,seconds=seconds,success=success,query=oracle.receipt(),learner=info,sealed_output=seal,validation=checks);rs.append(r);allrows.append(r)
                (M.GEN/(ident+'_queries.json')).write_text(json.dumps(dict(queries=[[list(w),y] for w,y in oracle.cache.items()],truth=key))+'\n')
                M.clock('Stage C '+ident+' checkpoint')
                assert time.monotonic()<deadline,'method cap'
        cells={str(n):dict(n=8,successes=sum(r['success'] for r in rs if r['N']==n),median_seconds=statistics.median(r['seconds'] for r in rs if r['N']==n),median_known_characters=statistics.median(r['query']['known_characters'] for r in rs if r['N']==n),median_resets=statistics.median(r['query']['unique_reset_bodies'] for r in rs if r['N']==n)) for n in [11,13,17]}
        result[name]=dict(cells=cells,total_seconds=time.monotonic()-begin,rows=rs,descriptive_only=True,gate_credit=0)
        M.save('SOLVER_PILOTS.json',result);M.clock('Stage C '+name+' complete checkpoint')
    M.save('SOLVER_RANKING.json',dict(ideas=p['ideas'],top_two=['S1','S2'],comparison=p['historical_comparison'],successes=sum(r['success'] for r in allrows),n=len(allrows),limitation=p['source']))
    M.clock('Stage C complete checkpoint')

if __name__=='__main__':{'freeze':freeze,'run':run}[sys.argv[1]]()
