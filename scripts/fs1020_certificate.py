"""Constructive1008/1011 leading-card proof with body-specific c0 resets.

This does not change the historical1011 checker or any sealed pilot grade.
It certifies only the leading class, plus trivial exact texts, under the new role.
"""
from fs1020_common import *
from fs1020_roles import encrypt,decode
from tol1001_physical import physical_key

def certificate(role,selected,planted,A,c0=C0):
    def legal(k):return sorted(k.get('q',[]))==list(range(83))and len(k.get('w',[]))==4 and k['w'][2:]==[0,0]and all(type(a)is int and 0<=a<A for a in k['w'][:2])
    out=dict(certified=False,role=role,residual=[],reason='OUTSIDE_ROLE_LEADING_CLASS')
    if not legal(selected)or not legal(planted):out['reason']='ILLEGAL_KEY';return out
    if role not in ['KEY','CT']or any(len(k.get('text',[]))!=len(c0)or any(not row or any(type(a)is not int or not 0<=a<A for a in row)for row in k['text'])for k in [selected,planted]):out['reason']='TEXT_OR_RESET_SHAPE';return out
    if role=='CT'and any(len(k.get('leading',[]))!=len(c0)or any(type(a)is not int or not 0<=a<A for a in k['leading'])for k in [selected,planted]):out['reason']='LEADING_SHAPE';return out
    try:
        target=encrypt(role,planted['w'],planted['q'],planted['text'],c0,A,planted.get('leading'))
        sr=encrypt(role,selected['w'],selected['q'],selected['text'],c0,A,selected.get('leading'))
    except (AssertionError,IndexError,ValueError):out['reason']='PHYSICAL_REENCRYPTION_MISMATCH';return out
    if sr!=target:out['reason']='PHYSICAL_REENCRYPTION_MISMATCH';return out
    if list(map(len,planted['text']))!=list(map(len,selected['text'])):out['reason']='TEXT_SHAPE';return out
    bodyres=[[b,t,a,z]for b,(x,y)in enumerate(zip(planted['text'],selected['text']))for t,(a,z)in enumerate(zip(x,y))if a!=z]
    leadres=[[b,-1,a,z]for b,(a,z)in enumerate(zip(planted.get('leading',[]),selected.get('leading',[])))if a!=z]if role=='CT'else[]
    total=sum(map(len,planted['text']))+(len(c0)if role=='CT'else 0);res=bodyres+leadres
    out.update(residual=res,total=total,correct=total-len(res),selected_reencrypts=True,planted_reencrypts=True)
    if not res:out.update(certified=True,status='EXACT',reason='TRIVIAL_SELECTED_TEXT_CLASS');return out
    if selected['w']!=planted['w']:return out
    if role=='CT':
        if bodyres:return out
        aa=planted['leading'];bb=selected['leading']
    elif role=='KEY':
        if any(r[1]!=0 for r in bodyres):return out
        aa=[r[0]for r in planted['text']];bb=[r[0]for r in selected['text']]
    else:return out
    rs,h,moves=physical_key('M61_A4',planted['w'],planted['q'],A)
    transforms=[]
    for b,(a,beta)in enumerate(zip(aa,bb)):
        if moves[a][rs[a]]!=moves[beta][rs[beta]]:return out
        inverse=[moves[beta].index(p)for p in range(83)];T=[inverse[moves[a][p]]for p in range(83)]
        if role=='KEY':
            U=moves[c0[b]%A];invU=[U.index(p)for p in range(83)];T=[invU[T[U[p]]]for p in range(83)]
        transforms.append(T)
    if any(T!=transforms[0]for T in transforms):out['reason']='NO_COMMON_INITIAL_DECK_TRANSFORM';return out
    physical=[transforms[0][p]for p in h];_,chart,_=physical_key('M61_A4',planted['w'],list(range(83)),A)
    q=[chart.index(p)for p in physical];built=dict(selected,w=planted['w'][:],q=q)
    if encrypt(role,built['w'],built['q'],built['text'],c0,A,built.get('leading'))!=target:return out
    decoded=decode(role,built['w'],built['q'],target,c0,A)
    if not decoded or not decoded['full']or decoded['text']!=selected['text']or(role=='CT'and decoded['leading']!=selected['leading']):return out
    # Compare entire83-card decks, not only the next observed reader card.
    for b,(a,beta)in enumerate(zip(aa,bb)):
        old=h[:];new=physical[:]
        if role=='KEY':old=[moves[c0[b]%A][p]for p in old];new=[moves[c0[b]%A][p]for p in new]
        if [moves[a][p]for p in old]!=[moves[beta][p]for p in new]:return out
    out.update(certified=True,status='CERTIFIED_ROLE_LEADING',reason='One common T_b=M_beta^-1 M_a, conjugated by known pre-action for KEY, maps the shared initial deck and makes every entire post-leading deck equal.',constructed_q=q,constructed_key_sha256=digest([built['w'],q]),common_transform_sha256=digest(transforms[0]),constructed_reencrypts=True,entire_postleading_decks_equal=True)
    return out
