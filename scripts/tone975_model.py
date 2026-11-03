"""Hand-operable I_ARC rank stencils; no Eye input access."""
from tone975_common import *
import math
import random

NAMES=['TIED_ONE','TIED_THREE','CYCLE_STENCIL','BIT_SWITCH','ROUND_ROBIN']

def family_record():
    descriptions=[
      'One common six-swap action: adjacent rank pairs starting at offsets uX,uY.',
      'Three actions indexed by letter modulo 3; independent offsets for each class and side.',
      'Adjacent rank pairs starting at u+a modulo side size.',
      'Six fixed roster sites u..u+5. Parity of a AND a two-bit mask selects matching 01/23/45 or 02/14/35; this changes pair partners, not support by rotation.',
      'Six fixed roster sites u..u+5. Use round (a+v*floor(a/3)) mod5 of the six-player round-robin pairing table; v in0..3 per side. Site0 stays fixed while the other five rotate in the schedule.'
    ]
    bits=[8,24,8,12,12]
    counts=[182,182**3,182,182*16,182*16]
    return dict(alphabet=ABC,N=83,A=27,K=3,
      conventions='Reset deck per body; read rolling index a+sum(previous up to three letters+1) mod27; rotate deck left1; after t>=3 apply action of letter t-3.',
      nuisance='All 83 labels, independent circular 27-reader bank and 27 cyclic origins remain free; X=first14 sorted readers; Y=first13 sorted nonreaders.',
      stencil='TIED/CYCLE use adjacent pairs; BIT_SWITCH and ROUND_ROBIN rematch the six fixed roster ranks. All offsets modulo side size; exactly three disjoint swaps per side.',
      families=[dict(id=i,name=n,description=descriptions[i],fixed_length_action_bits=bits[i],parameter_count=counts[i],parameter_entropy_bits=math.log2(counts[i]),novel_in_task_examples=i>=3) for i,n in enumerate(NAMES)],
      pilot_cap_seconds=180,null_cap_seconds=30,stage2_max_seconds=2400,
      cap_note='180-second plant calls and 30-second null calls fit all five families inside the 40-minute stage and the five-minute per-call ceiling.',
      success='2/2 whole-plaintext plants return legal family keys with exact physical replay; neither null returns a key. UNKNOWN is not a refutation.',
      seed_recipe='pilot=970101000+100*family+replicate; key=source_seed+970000000000; wrong=970151000+family; kernel=970171000+family',
      separation='Inputs and answers in separate directories; solver sees only input, never the generating key. Procedural, not OS-isolated, sealing.')

def parameters(family,rng):
    groups=3 if family==1 else 1
    return [[dict(u=rng.randrange(m),v=rng.randrange(4) if family>=3 else 0)
             for _ in range(groups)] for m in (14,13)]

def rank_pairs(family,a,m,param):
    u,v=param['u'],param['v']
    if family in (0,1):s=u
    elif family==2:s=u+a
    elif family==3:
        pattern=[(0,1),(2,3),(4,5)] if (a&v).bit_count()%2==0 else [(0,2),(1,4),(3,5)]
        return [[(u+x)%m,(u+y)%m] for x,y in pattern]
    elif family==4:
        r=(a+v*(a//3))%5;roster=[0]+[1+(j+r)%5 for j in range(5)]
        return [[(u+roster[j])%m,(u+roster[5-j])%m] for j in range(3)]
    else:raise ValueError(family)
    return [[(s+2*j)%m,(s+2*j+1)%m] for j in range(3)]

def actions(family,params,bank):
    X=sorted(bank)[:14];Y=[p for p in range(83) if p not in bank][:13]
    return [[[side[x],side[y]] for side,pp in zip((X,Y),params)
              for x,y in rank_pairs(family,a,len(side),pp[a%3 if family==1 else 0])]
            for a in range(27)]

def make_key(family,seed,kernel=False):
    rng=random.Random(seed)
    # Uniform weak compositions of the 29 spare gaps, then an independent
    # physical cyclic shift, produce a legal bank without assuming its value.
    bars=sorted(rng.sample(range(55),26)); cuts=[-1]+bars+[55]
    gaps=[cuts[i+1]-cuts[i]-1 for i in range(27)]
    pos=0;bank=[]
    for gap in gaps:bank.append(pos);pos+=2+gap
    assert pos==83
    shift=rng.randrange(83);bank=sorted((p+shift)%83 for p in bank)
    origin=rng.randrange(27);readers=bank[origin:]+bank[:origin]
    deck=list(range(83));rng.shuffle(deck)
    pp=parameters(family,rng);sw=actions(family,pp,bank)
    if kernel:
        X=bank[:14];Y=[p for p in range(83) if p not in bank][:13]
        sw=[]
        for a in range(27):
            row=[]
            for side in (X,Y):
                s=rng.sample(side,6);row.extend([s[i:i+2] for i in range(0,6,2)])
            sw.append(row)
    return dict(N=83,A=27,read=readers,D=deck,swaps=sw),pp

def encrypt(k,pt):
    result=[]
    for row in pt:
        deck=k['D'][:];out=[]
        for t,a in enumerate(row):
            ix=(a+sum(v+1 for v in row[max(0,t-3):t]))%27
            out.append(deck[k['read'][ix]])
            deck=deck[1:]+deck[:1]
            if t>=3:
                for x,y in k['swaps'][row[t-3]]:deck[x],deck[y]=deck[y],deck[x]
        result.append(out)
    return result

def decode(k,ct):
    result=[]
    for tape in ct:
        deck=k['D'][:];out=[]
        for t,c in enumerate(tape):
            indices=[j for j,r in enumerate(k['read']) if deck[r]==c]
            if len(indices)!=1:return None
            a=(indices[0]-sum(v+1 for v in out[-3:]))%27;out.append(a)
            deck=deck[1:]+deck[:1]
            if t>=3:
                for x,y in k['swaps'][out[t-3]]:deck[x],deck[y]=deck[y],deck[x]
        result.append(out)
    return result

def legal(k):
    rr=k['read']; assert len(rr)==27 and len(set(rr))==27
    assert sorted(k['D'])==list(range(83))
    assert all((p+1)%83 not in rr for p in rr)
    assert sum((rr[(j+1)%27]-rr[j])%83 for j in range(27))==83
    X=sorted(rr)[:14];Y=[p for p in range(83) if p not in rr][:13]
    assert len(k['swaps'])==27
    for row in k['swaps']:
        assert len(row)==6 and len(set(sum(row,[])))==12
        assert all(x in X and y in X for x,y in row[:3])
        assert all(x in Y and y in Y for x,y in row[3:])
    return True

def family_legal(family,k):
    # Independent enumeration of each short side key against every letter.
    X=sorted(k['read'])[:14];Y=[p for p in range(83) if p not in k['read']][:13]
    groups=3 if family==1 else 1
    witnesses=[]
    for side in (X,Y):
        ws=[]
        for cls in range(groups):
            ok=[]
            for u in range(len(side)):
                for v in range(4 if family>=3 else 1):
                    good=True
                    for a in range(cls,27,groups):
                        wanted={frozenset((side[x],side[y])) for x,y in rank_pairs(family,a,len(side),dict(u=u,v=v))}
                        actual={frozenset(p) for p in k['swaps'][a] if p[0] in side}
                        if wanted!=actual:good=False;break
                    if good:ok.append(dict(u=u,v=v))
            assert ok, 'key outside frozen action family'
            ws.append(ok[0])
        witnesses.append(ws)
    return witnesses

def native_input(path,p,pt,family,cap,seed,fixed=None):
    fixed=fixed or {};labels=[-1]*83;bank=[-1]*27;maps=[-1]*(27*83)
    if 'D' in fixed:
        for q,c in enumerate(fixed['D']):labels[c]=q
    if 'read' in fixed:bank=fixed['read']
    if 'swaps' in fixed:
        maps=[]
        for row in fixed['swaps']:
            mm=list(range(83))
            for x,y in row:mm[x],mm[y]=mm[y],mm[x]
            maps+=mm
    lines=[f'{cap} {seed} {len(pt)} {family}',
           ' '.join(map(str,labels)),' '.join(map(str,bank)),' '.join(map(str,maps))]
    for row,tape in zip(pt,p['cipher']):
        lines.extend([str(len(row)),' '.join(map(str,row)),' '.join(map(str,tape))])
    Path(path).write_text('\n'.join(lines)+'\n')
