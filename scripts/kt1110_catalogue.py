"""Data-free sparse-action catalogue and exact coordinate quotient."""
from kt1110_independent import *
NAMES=['TOPDECK','PORT7','PORT10','BANK1','BANK2']
def recipe(name,K=3):
    end={'TOPDECK':4,'PORT7':7,'PORT10':10,'BANK1':4,'BANK2':4}[name];s={'BANK1':1,'BANK2':2}.get(name,0)
    edges=[(1,end)]
    while len(edges)<K-1:
        used=set(sum((list(e) for e in edges),[]))
        edges.append(next((p,q) for p in range(1,83) for q in range(p+1,83) if not {p,q}&used))
    return model(s=s,edges=edges,name=name)
def canonical(edges,n=83):
    vertices=set(sum((list(e) for e in edges),[]))
    # A minimum has an endpoint zero; only these <=4translations can attain it.
    return min(tuple(sorted(tuple(sorted(((p-v)%n,(q-v)%n))) for p,q in edges)) for v in vertices)
def edge_catalogue(n=83):
    all_edges=list(itertools.combinations(range(n),2));out=set()
    for q in range(1,n):
        first=(0,q)
        for second in all_edges:
            if first!=second:out.add(canonical((first,second),n))
    return sorted(out)
def geometric(idx,catalogue,arm='U'):
    e,bank=divmod(idx,82*83);m,s=divmod(bank,83)
    return model(m=m+1,s=s,edges=catalogue[e],arm=arm,name='ALL_TWO_TRANSPOSITIONS')
def sample_ids(N,seed):
    S=math.ceil(N*.01);phase=random.Random(seed).randrange(N)
    return [(phase+(j*N)//S)%N for j in range(S)]
def freeze():
    clock('stage1_freeze_before_any_plant')
    old=read(ROOT/'results/kclass_1106_20261106/KCLASS1106.json')
    a=[recipe(name) for name in NAMES]
    for M in a:
        inherited=next(v for v in old['models'] if v['name']==M['name'] and v['K']==3)
        assert actions(M)==inherited['actions'] and M['bank']==inherited['bank']
    cats=edge_catalogue();assert len(cats)==math.comb(math.comb(83,2),2)//83==69741
    write(G/'edge_catalogue.json',cats)
    sizes=collections.Counter('shared' if len(set(sum((list(e) for e in es),[])))==3 else 'disjoint' for es in cats)
    write(R/'PINS_CORRECTION1110.json',dict(original_preserved=pin(R/'PINS1110.json'),field='packet_sha256_metadata_only',effective_value='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',source=pin(ROOT/'scripts/efrt959_frame.py'),cause='Stage0 constant was transcribed incorrectly; corrected from the pinned adapter before any plant or raw input. Original receipt retained. No packet bytes read or hashed.'))
    write(R/'KTIER1110.json',dict(before_any_plant=True,family_a=a,family_a_alias='H27 is exactly TOPDECK under U; no duplicate count',family_b=dict(rule='Every unordered pair of distinct transpositions of83sites, all82*83arithmetic banks. Canonicalize translation over the<=4endpoints, sort both unordered edges; never collapse reflection for fixed C+1.',edge_orbits=len(cats),topologies=dict(sizes),bank_members=82*83,members=len(cats)*82*83,catalogue=pin(G/'edge_catalogue.json')),family_c=dict(conditional='Activate only if Stage2 full a+b forecast <1800seconds on one worker',rule='For every a/b geometry append the lexicographically first nonzero transposition disjoint from the union of the existing endpoints. Deduplicate resulting unordered triples by translation; sort nonbase actions and remap h. No result-based member selection.',status='FROZEN_CONDITIONAL_NOT_ACTIVATED'),arms=dict(U='Every fixed h:{0..26}->{0..K-1}, relaxed to independent node actions for sound deletions. No source/naming prior.',P='Inherited public source-rank parity h[a]=a%2; extra actions have no parity class and cannot be selected. This is a k2specialization, not a claim that parity uses3or4actions.'),control_seeds=dict(reduced=1110100000,full=1110110000,faults=1110120000,k2_sample=1110108000),power=dict(seeds_start=1110200000,plants_per_arm=2,nulls_per_arm=4,rule='Both applicable fresh plants OPEN and >=3/4strict1084nulls DEAD. OPEN only relaxation, not SAT or recovery.',sample_rule='Frozen random-phase systematic exactlyceil(1%ofmembers), id=(phase+floor(j*N/S))modN. Each subfamily a singleton and b topology priced separately; all sample calls use one predeclared synthetic parent. Per-arm power controls are separate fresh member-matched plants/nulls.',sample_seed=1110209000),price=dict(one_worker_limit=3600,contingency=1.5,subset_rule='If full powered sweep forecast exceeds3600s, keep the first r systematic sample positions per edge-orbit, where r is the largest common bank-stratum count whose conservative forecast is<=2400s; rank is (bank+17*edge_id)mod6806. No Eye-dependent selection.',draft_remainder=True),tierA='Exact single-card initial-origin reachability with unrestricted past actions; same-glyph disjoint pair or empty intersection.',tierB='Unary Hall first, then full origin/source/action/shared-naming fixed point and exact matching. Every deletion preserves every complete physical witness.',gate='Only independently verified Eye OPEN powered members with>=3/4Eye-parent-nulldeaths; at most2members; hidden-map census+SELECTOR1076priced at60s; fresh frozen4case >=98%+certifiedequivalence3/4gate before one Eye decode sweep.',implementation=[pin(ROOT/'scripts/kt1110_independent.py'),pin(ROOT/'scripts/kt1110_native.cpp'),pin(ROOT/'scripts/kt1110_native.py')],Eye_read=False))
    proof='''# KTIER1110 soundness and quotient

Write a deck as D:site->glyph and public actions as U0=C, Ui=tau_i composed C.
Each body emits D(bank[a]) then changes D to D composed U_h[a], resetting to D0.
The bank is injective. Equal ciphertext prefixes under one fixed h and D0 decode
to equal source prefixes, so a reset-prefix trie shares only necessary equalities.
Arm U permits an independent action at each trie node, a superset of every h.
Arm P uses exactly inherited parity (only actions0/1); no invented three-way parity.

Tier A tracks all initial origins reachable by one card under any past actions.
For every site its update is the union over all Ui; the native rotating sparse
update unions old endpoint domains simultaneously. Sequential union would add
slack and is not used. A glyph's initial origin belongs to every occurrence set.
Disjoint occurrence sets or an empty full intersection therefore forbid a key.
A Hall subset of glyphs with fewer possible initial sites also forbids any D0.

Tier B creates equality relations for each affected component under a shared
node-action choice. A choice survives only if every required old/new equality
has support. Each retained component value must have support under some retained
choice. Observation disjunctions retain source ranks whose selected origin meets
the shared glyph domain. A component is restricted by that observation only when
every supported rank selects that same component. Exact bipartite matching
retains all and only glyph-site edges supported by some perfect matching, using
alternating cycles. A complete physical witness supports every local relation and
is itself a perfect matching. Induction preserves it through every deletion;
finite decreasing domains terminate. DEAD is exact impossibility, OPEN remains
only a relaxation. No naming, source class census or readable text follows OPEN.

Translation T(x)=x-v conjugates C+1 to C+1, translates every transposition endpoint
and bank offset, and transfers D0 bijectively. Every unordered edge pair has an
endpoint; its lexicographically least translated tuple has endpoint0. Taking the
minimum over all endpoints is therefore complete and unique. For prime83 no
nonzero translation can stabilize a set of3or4endpoints: its orbits have83sites.
There are choose(choose(83,2),2)/83=69,741edge-pair orbits:3,321shared-vertex and
66,420disjoint. With82*83banks this gives474,657,246members. Edges/action slots
are unordered only because h is unrestricted; sorting actions must transport h.
Public parity distinguishes the first edge; P is evaluated on the ordered
representative only, so it is not used to exclude all physical edge orders.

Reflection R(x)=-x conjugates C+1 to C-1, not C+1. It can organize an equivalent
signed-cycle catalogue if the reflected orientation is retained, but cannot
remove a +1model here. The requested reflection reduction is thus inapplicable
to this fixed-direction family. Reflected edge pairs are retained unless they
already coincide under a translation. This preserves coverage instead of
silently excluding the wrong direction. Literal reduced coordinate changes test
both translations and the signed reflection equation.
'''
    (R/'DOMAIN_SOUNDNESS1110.md').write_text(proof)
    clock('stage1_catalogue_frozen',edge_orbits=len(cats),members=len(cats)*6806)
    checkpoint('stage1 freeze sparse action class and soundness before plants')
if __name__=='__main__':freeze()
