"""New small-register mechanics, finite public prototypes, and menu freeze."""
from common523 import *
import itertools, math, random
IDS=('DICE24','HARP83','LOCK18','DUET83')
def seed(*tags):return int.from_bytes(hashlib.sha256(json.dumps([523000000,*tags]).encode()).digest()[:8],'little')
def group(kind):
    if kind.startswith('C'):
        n=int(kind[1:]);els=list(range(n));mul=lambda a,b:(a+b)%n
    elif kind=='S4':
        els=list(itertools.permutations(range(4)));ix={v:i for i,v in enumerate(els)}
        mul=lambda a,b:ix[tuple(els[a][els[b][i]] for i in range(4))]
    elif kind=='S3C3':
        ps=list(itertools.permutations(range(3)));els=list(itertools.product(range(6),range(3)));ix={v:i for i,v in enumerate(els)};pi={v:i for i,v in enumerate(ps)}
        mul=lambda a,b:ix[pi[tuple(ps[els[a][0]][ps[els[b][0]][i]] for i in range(3))],(els[a][1]+els[b][1])%3]
    elif kind=='H27':
        els=list(itertools.product(range(3),repeat=3));ix={v:i for i,v in enumerate(els)}
        mul=lambda a,b:ix[(els[a][0]+els[b][0])%3,(els[a][1]+els[b][1])%3,(els[a][2]+els[b][2]+els[a][0]*els[b][1])%3]
    elif kind=='D16':
        els=list(itertools.product(range(2),range(16)));ix={v:i for i,v in enumerate(els)}
        mul=lambda a,b:ix[els[a][0]^els[b][0],(els[a][1]+(-1)**els[a][0]*els[b][1])%16]
    else:raise ValueError(kind)
    n=len(els);tab=[[mul(a,b) for b in range(n)] for a in range(n)]
    assert tab[0]==list(range(n)) and [x[0] for x in tab]==list(range(n))
    inv=[next(b for b in range(n) if tab[a][b]==tab[b][a]==0) for a in range(n)]
    return dict(kind=kind,n=n,elements=els,mul=tab,inv=inv)
def parity(p):return sum(p[i]>p[j] for i in range(len(p)) for j in range(i+1,len(p)))%2
def prototype(name,A,toyN=None):
    r=random.Random(seed('prototype',name,A,toyN));route=[];read=[];voices=[];actions=[]
    if toyN is not None:
        sizes=[toyN//2,toyN-toyN//2];kinds=['C'+str(n) for n in sizes];counts=[1,1]
    elif name=='DICE24':kinds=['S4']*3+['C11'];counts=[8,8,8,3] if A==27 else [9,9,9,3]
    elif name=='HARP83':kinds=['H27','S4','D16'];counts=[9,9,9] if A==27 else [9,10,11]
    elif name=='LOCK18':kinds=['S3C3']*4+['C11'];counts=[6,6,6,6,3] if A==27 else [7,7,7,6,3]
    elif name=='DUET83':kinds=['C41','C42'];counts=[13,14] if A==27 else [15,15]
    else:raise ValueError(name)
    off=0
    for j,(kind,c) in enumerate(zip(kinds,counts)):
        g=group(kind)
        if toyN is not None:pool=list(range(g['n']))
        elif name=='DICE24' and kind=='S4':pool=[i for i,p in enumerate(g['elements']) if not parity(p)]
        elif name=='HARP83' and kind=='S4':pool=[i for i,p in enumerate(g['elements']) if not parity(p)]
        elif name=='HARP83' and kind=='H27':pool=[i for i,p in enumerate(g['elements']) if p[0]==0]
        elif name=='HARP83' and kind=='D16':pool=list(range(16))
        else:pool=list(range(g['n']))
        if kind=='C11':R=list(range(c))
        else:R=r.sample(pool,c)
        voices.append(dict(**g,offset=off,readers=R));off+=g['n']
        for p in R:route.append(j);read.append(p)
    order=list(range(A));r.shuffle(order);route=[route[i] for i in order];read=[read[i] for i in order]
    steps=[]
    for a in range(A):
        hs=[]
        for j,g in enumerate(voices):
            if toyN is None and name=='LOCK18' and j not in (route[a],(route[a]+1)%len(voices)):
                hs.append(0);continue
            pool=list(range(g['n']))
            if toyN is None and name=='DICE24' and g['kind']=='S4':pool=[i for i,p in enumerate(g['elements']) if parity(p)]
            if toyN is None and name=='DICE24' and g['kind']=='C11':pool=list(range(3,9))
            if toyN is None and name=='HARP83' and g['kind']=='H27':pool=[i for i,p in enumerate(g['elements']) if p[0]!=0]
            if toyN is None and name=='HARP83' and g['kind']=='S4':pool=[i for i,p in enumerate(g['elements']) if parity(p)]
            if toyN is None and name=='HARP83' and g['kind']=='D16':pool=list(range(16,32))
            if j==route[a]:pool=[h for h in pool if all(g['mul'][h][p]!=read[a] for p in g['readers'])]
            assert pool,(name,A,j,a)
            hs.append(r.choice(pool))
        steps.append(hs)
        actions.append([g['offset']+g['mul'][hs[j]][p] for j,g in enumerate(voices) for p in range(g['n'])])
    reads=[voices[j]['offset']+p for j,p in zip(route,read)]
    assert all(actions[a][p]!=reads[a] for a in range(A) for p in reads)
    return dict(id=name,A=A,N=off,voices=voices,route=route,read=read,steps=steps,actions=actions,read_global=reads,initial=[0]*len(voices),state_count=math.prod(g['n'] for g in voices))
def main():
    clock('stage1_menu_before')
    ledger=(ROOT/'notes/IDEAS.md').read_text().splitlines()
    def cite(term):
        return [dict(path='notes/IDEAS.md',line=i+1,excerpt=s) for i,s in enumerate(ledger) if term in s][:3]
    P=['Tabletop polyhedral dice-table designer','Mechanical theatre cue-drum builder','Canal lock-flight tally clerk','Heraldic blazon compositor']
    specs=[
      ('DICE24',P[0],True,'IM12-O5','Three independent regular S4 voices (24 labels each) plus C11. Readers in even S4 elements; every input right-multiplies every S4 voice by a public seeded odd permutation. C11 steps are 3..8. Letter routes are fixed.','Fixed blockwise left maps; proved in THEORY.md.','Multi-voice'),
      ('DICE_NEIGHBOR',P[0],True,'IM12-O2','Four square orientations q_j in D4. For input a, j=a mod4, update q_j <- q_j*q_(j+1)*h_a. Emit the first A labels of a cyclic 83-list shifted by sum(8^j*q_j)+2a; move a repeated previous label to first unused site.','State-dependent right multiplier: no universal covariance proof; exhaustive N7..9 continuation-tree counterexample scheduled.','Unknown non-deck'),
      ('DICE_ECHO',P[0],False,'IM28-TAB83','State is last two output coordinates (u,v). Public row T[u,v] is a seeded ordered sample of A distinct labels excluding v; emit T[u,v][a], shift (u,v)<-(v,output).','Arbitrary output-feedback rows: exhaustive N7..9 check scheduled.','Unknown non-deck'),
      ('HARP83',P[1],True,'IM12-O5','Regular H27, S4 and D16 voices on 27+24+32 labels. H27 readers have x=0 and updates x!=0; S4 even readers/odd updates; D16 rotation readers/reflection updates. All three advance on every letter.','Fixed blockwise left maps; proved.','Multi-voice'),
      ('CUE_ODOM',P[1],True,'U2','Three cue counters mod7,11,13; input a increments counter a mod3 by 1+floor(a/3), with overflow adding one to the next counter. Bank is cyclic coordinates 2a+q0+7q1+77q2 mod83; replace previous-coordinate collision with first unused coordinate.','Carry-dependent banks: exhaustive N7..9 check scheduled.','Unknown non-deck'),
      ('CUE_ROLL',P[1],False,'IM10-TI','Three fixed seeded 83-permutations P_j; emit P_q[a], q <- (q+a+1) mod3; if the bank contains the previous label replace it by first unused label.','Input-dependent voice changes: exhaustive N7..9 check scheduled.','Multi-voice'),
      ('LOCK18',P[2],True,'IM12-O5','Four regular S3 x C3 locks (18 each), plus C11. Each letter drives its fixed owner and the next lock cyclically; the other three remain still. The owner step is uniform among n-|R| legal no-double steps.','Fixed blockwise left maps; proved.','Multi-voice'),
      ('LOCK_RESERVOIR',P[2],True,'IM28-PAPERPAIR','Four levels z_j mod5. Input a sets j=a mod4, z_j <- z_j+z_(j+1)+1+floor(a/4) mod5. Before updating emit cyclic bank shift sum(5^j*z_j) with previous-face hole.','Noninvertible projected bank: exhaustive N7..9 check scheduled.','Unknown non-deck'),
      ('LOCK_ROUTE',P[2],True,'IM20-DD4','Two cyclic wheels mod41,42. Input a reads wheel (a+q0 mod2) mod2 at floor(a/2), then increments both wheels by a+1; resolve bank collisions/previous-face collision by first unused coordinates.','State-dependent semantic routing: exhaustive N7..9 check scheduled.','Multi-voice'),
      ('DUET83',P[3],False,'IM28-PAPERPAIR','Two regular cyclic voices C41 and C42; fixed letter-routed readers, all letters advance both, owner step chosen among all legal n-|R| steps.','Fixed blockwise translations; proved; extension only.','Multi-voice'),
      ('CREST_SUM',P[3],False,'IM16-PR','Two 83-registers u,v; emit D[(u+v+2a) mod83], u<-u+a+1, v<-2v+a+1 mod83, bank previous-face hole.','Mixing two projections is not a quotient action; exhaustive N7..9 check scheduled.','Unknown non-deck'),
      ('CREST_LATCH',P[3],True,'IM22-EF4','A four-output heraldic border h; bank starts at sum((j+1)*h_j) mod83 and contains successive A coordinates excluding last. Emit its a-th coordinate, shift the output into h.','Numerically ordered output latch; exhaustive N7..9 check scheduled.','Unknown non-deck'),
    ]
    menu=[]
    for id,p,new,prior,rule,cov,host in specs:
        menu.append(dict(id=id,persona=p,new_scoped=new,nearest_prior=prior,citations=cite(prior),exact_rule=rule,covariance=cov,kind='non-deck mechanical registers',host=host,parameters='N83, A27/30; all public rule coefficients fixed here. Four eligible prototypes use seed SHA256([523000000,prototype,id,A,null]); exact tables in PROTOTYPES.json. Unselected formula rows are catalogue proposals, no whole-group coverage.',key_bits=dict(mechanical_output_lookup=math.lgamma(84)/math.log(2),secret_action_bits=0,secret_initial_bits=0,deduced_bits=0,experiment_D_seed_support_max_bits=32),eligibility='proved covariant; exact forecast then rank' if id in IDS else 'no proof; scheduled finite product-tree check, not admitted to packets'))
    save('MENU.json',dict(menu=menu,count=len(menu),new_count=sum(x['new_scoped'] for x in menu),nondeck_count=len(menu),personas=P,novelty_scope='Concrete topology or transition law absent from reviewed ledger, not new abstract group action or worldwide novelty. DUET83 and the feedback/interleave/mixed-register extensions receive no novelty credit.',persona_audit='M13 inventory covers M1..12; exact named M14..29 notes and IDEAS checked. Loom, railway, player-piano and reversible-CA roles explicitly rejected as reused. No agents were spawned.'))
    ks=[prototype(n,A) for n in IDS for A in (27,30)]
    save('PROTOTYPES.json',dict(namespace=523000000,public=True,prototypes=ks))
    clock('stage1_menu_checkpoint')
if __name__=='__main__':main()
