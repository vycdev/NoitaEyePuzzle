"""Exact hidden-map deck class. Physical actions are public and ordered."""
from kc1106_common import *
NAMES=['TOPDECK','PORT7','PORT10','BANK1','BANK2']
def recipe(name,K=2,n=83,A=27):
    endpoint={'TOPDECK':4,'PORT7':7,'PORT10':10,'BANK1':4,'BANK2':4}[name]
    b={'BANK1':1,'BANK2':2}.get(name,0)
    if n!=83:endpoint=3;b=0
    C=[(x+1)%n for x in range(n)];tau=list(range(n));tau[1],tau[endpoint]=tau[endpoint],tau[1]
    actions=[C,[tau[x] for x in C]]
    if K==3:
        # Frozen lexicographic first disjoint nonzero edge, independent of data.
        u,v=next((u,v) for u in range(1,n) for v in range(u+1,n) if not {u,v}&{1,endpoint})
        extra=list(range(n));extra[u],extra[v]=extra[v],extra[u];actions.append([extra[x] for x in C])
    return dict(name=name,n=n,A=A,K=K,endpoint=endpoint,bank=[(3*a+b)%n for a in range(A)],actions=actions)
def encode(m,text,naming,h):
    out=[]
    for row in text:
        deck=list(naming);cy=[]
        for a in row:
            cy.append(deck[m['bank'][a]]);deck=[deck[x] for x in m['actions'][h[a]]]
        out.append(cy)
    return out
def inverse(m,cipher,naming,h):
    out=[]
    for row in cipher:
        deck=list(naming);text=[]
        for g in row:
            lookup={deck[x]:a for a,x in enumerate(m['bank'])}
            if g not in lookup:return None
            a=lookup[g];text.append(a);deck=[deck[x] for x in m['actions'][h[a]]]
        out.append(text)
    return out
def literal_encode(m,text,naming,h):
    out=[]
    for row in text:
        D=list(naming);cy=[]
        for a in row:
            cy.append(D[m['bank'][a]]);old=D[:]
            for x in range(m['n']):D[x]=old[m['actions'][h[a]][x]]
        out.append(cy)
    return out
def exhaustive(m,ct):
    found=set();keys=0;maps=set()
    for sig in itertools.permutations(range(m['n'])):
        for h in itertools.product(range(m['K']),repeat=m['A']):
            text=inverse(m,ct,sig,h)
            if text is not None:found.add(tuple(map(tuple,text)));maps.add(h);keys+=1
    return found,maps,keys
def freeze():
    clock('stage1_freeze_before_any_plant')
    write(R/'KCLASS1106.json',dict(before_any_plant=True,models=[recipe(n,k) for k in [2,3] for n in NAMES],aliases={'H27':'TOPDECK'},K3_rule='tau_extra swaps the lexicographically first pair of nonzero coordinates disjoint from {1,base_endpoint}; U2=tau_extra composed C. K3 is frozen now but activated only if conservative remaining Stage2 budget covers six120s calls per remaining model.',proposition='Legal iff there exist shared h:A27->{0,...,K-1}, one injective shared initial glyph naming (completed to a permutation of83), and independent body letter sequences such that emit D(bank[a]), then D<-D composed U_h[a], with reset to the same D0 each body, exactly emits every cell. No plaintext equality is imposed from detected isomorphs.',framing='933/959: remove one original marker, retain conventional15header events, body clocks reset independently; lengths98,102,117,101,136,123,118,119,113. Shared ciphertext prefixes may be merged because injective bank/naming make the decoder deterministic.',gauge='Action slots are ordered by physical arrays. Simultaneously permuting arrays and h is representational only; we do not force h[0]=0. Glyph relabelling absorbed by D0. Source ranks and bank order remain fixed, no letter permutation gauge. C normalized to+1; base endpoints fix translation. Unused naming completions irrelevant. H27 exactly duplicates TOPDECK after h becomes free. No independent credit.',control_plan='>=12 reduced all-h/all-naming exact set comparisons; four ciphertext-only full-size hidden-h controls plus balanced-map supplied-naming diagnostics; true-h compatibility; fixed-parity1086 development replay; >=4one-cell contradictory reset faults; h-fixed exact specializations.',power=dict(plant_seeds=[1106200000+i for i in range(2)],null_seeds=[1106210000+i for i in range(4)],per_recipe_seed_offset=10000,cap=120,plants=2,nulls=4,rule='BothplantsSAT and >=3/4nulls provenUNSAT; UNKNOWN never UNSAT. >halfUNKNOWN isPRICE_WALL; otherwise failure isPOWERLESS orPLANT_FAIL. No Eye access for failing recipes.',source='Two fresh public-prose books, same joined1086source law, fresh seeded h and random naming. Public sources chosen solely by prose/content eligibility. No key or complete-packet redraw from solver results.'),stage3='Only powered models: fresh frozen Eye and4strict Eye-parent nulls. Exact legality only; no text ranking. Open h count/enumeration up to65536 with incomplete totals labeled. UNSAT cores deletion minimal and independently checked.',stage4='Only EyeSAT and>=3/4nullUNSAT: at most2recipes, freeze4freshmember-hidden plants, census+unchangedSELECTOR1076; seal outputs before answers. Owner>=98% with certified equivalence, full exact reencryption and readable-free strictnulls.',stage5='Only>=3/4freshgate: one frozen Eye and4parentnull census+selector sweep.',solver=pin(ROOT/'scripts/kc1106_solver.py'),model=pin(Path(__file__))))
    checkpoint('stage1 freeze hidden letter map class and exact solver before plants')
if __name__=='__main__':freeze()
