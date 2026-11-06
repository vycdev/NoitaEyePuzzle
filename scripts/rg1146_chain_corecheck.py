"""Finite sparse carry proof when all end wheels are distinct and free.

Every body-end wheel is different from the disputed wheel and from every other
body-end wheel in this49-dial host. Consequently every carry value can be set
independently: choose source rank0 at the end, then exhaust the83 wheel values
to realize the desired end glyph. Given the disputed wheel, late observations
factor by body/carry. Exhausting83 disputed values and83 cuts per body is exact,
and every SAT answer is reconstructed as a full legal key/text and replayed.
"""
from rg1146_model import LENGTHS,slot,emissions,encode,literal_encode


def physical(d,atoms,phase=0):
    assert d['chained']
    end_phases=[slot(d,b,length-1) for b,length in enumerate(LENGTHS)]
    assert len(set(end_phases))==9 and phase not in end_phases
    ends={};groups={};early=[]
    for atom in atoms:
        b,t,g=atom['body'],atom['clock'],atom['glyph']
        if t==LENGTHS[b]-1:
            if b in ends and ends[b]!=g:return dict(status='UNSAT',reason='Conflicting physical end observations')
            ends[b]=g
        else:
            assert slot(d,b,t)==phase
            if t<d['switch'] or b==0:early.append(atom)
            else:groups.setdefault(b,[]).append(atom)
    def ranks(k,atom,cut):
        table=emissions(d['recipe'],atom['body'],atom['clock']>=d['switch'],d['n'],d['A'])[k]
        return [a for a,value in enumerate(table) if (value+cut)%d['n']==atom['glyph']]
    for k in range(d['n']):
        if not all(ranks(k,atom,0) for atom in early):continue
        carries={0:0};carries.update({b+1:g for b,g in ends.items() if b<8})
        valid=True
        for b,cells in groups.items():
            candidates=[carries[b]] if b in carries else range(d['n'])
            chosen=next((cut for cut in candidates if all(ranks(k,atom,cut) for atom in cells)),None)
            if chosen is None:valid=False;break
            carries[b]=chosen
        if not valid:continue
        for b in range(9):carries.setdefault(b,0)
        key=[0]*d['P'];key[phase]=k;pt=[[0]*n for n in LENGTHS]
        # Assign all nine distinct end wheels to realize the selected carry
        # values, including observed ends and unobserved intervening bodies.
        for b,length in enumerate(LENGTHS):
            target=ends.get(b,carries.get(b+1,0))
            offset=carries[b] if b else 0
            table=emissions(d['recipe'],b,True,d['n'],d['A'])
            chosen=next(v for v in range(d['n']) if (table[v][0]+offset)%d['n']==target)
            key[end_phases[b]]=chosen
        for atom in early+sum(groups.values(),[]):
            cut=carries[atom['body']] if atom['clock']>=d['switch'] and atom['body'] else 0
            pt[atom['body']][atom['clock']]=ranks(k,atom,cut)[0]
        ct=literal_encode(d,key,pt)
        assert all(ct[a['body']][a['clock']]==a['glyph'] for a in atoms)
        assert encode(d,key,pt)==ct
        return dict(status='SAT',key=key,plaintext=pt,independently_reencrypted=True,
                    end_wheels_distinct=end_phases,carries=carries)
    return dict(status='UNSAT',exhausted_disputed_values=d['n'],cuts_per_unfixed_body=d['n'],
                end_wheels_distinct=end_phases,proof='Factorization by independent end wheels plus exhaustive finite forward emissions.')


def conditional(d,atoms):
    survivors=[]
    for k in range(d['n']):
        valid=True
        for atom in atoms:
            table=emissions(d['recipe'],atom['body'],atom['clock']>=d['switch'],d['n'],d['A'])[k]
            if not any((value+atom['cut'])%d['n']==atom['glyph'] for value in table):valid=False;break
        if valid:survivors.append(k)
    return survivors
