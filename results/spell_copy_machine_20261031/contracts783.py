print('783_CONTRACTS_ENTRY',flush=True)
import faulthandler; faulthandler.enable()
from dataclasses import dataclass, replace

@dataclass(frozen=True)
class State:
    deck: tuple
    hand: tuple=()
    discard: tuple=()
    tape: tuple=(0,1,2,3,4,5,6)
    at: int=0
    iter: int=1
    recursive: bool=False
    order: tuple=()

def reload(s):
    # Assumed ordered, infinite-use inert cards. Hand is excluded from refill.
    d=s.deck+s.discard
    order=s.order or tuple(sorted(d+s.hand))
    return replace(s,deck=tuple(c for c in order if c in d),discard=())

def finish(s):
    z=replace(s,discard=s.discard+s.hand,hand=())
    return reload(z) if not z.deck else z

def draw(s):
    z=reload(s) if not s.deck else s
    if not z.deck:return z,()
    c=z.deck[0]
    return replace(z,deck=z.deck[1:],hand=z.hand+(c,)),(c,)

def choose(s,items):
    if not items:return s,()
    j=s.tape[s.at%len(s.tape)]%len(items)
    return replace(s,at=s.at+1),(items[j],)

def action(s,name):
    """SOURCE_ABSENT identity-level contract, NOT a port of missing gun_actions.

    Copy targets are inert uniquely labelled leaves. No projectile/effect identity
    projection, skipped-emission sampler, mana, uses, timing or unlisted action.
    Random contracts use a known tape; typed catalogues are generous deck subsets.
    Trigger contract is an explicitly assumed carrier plus one payload draw.
    None of these unverified completions is called native-validated.
    """
    if name=='DRAW':return draw(s)
    if name=='ALPHA':return s,(s.discard or s.deck)[:1] if not s.recursive else ()
    if name=='GAMMA':return s,s.deck[-1:] if not s.recursive else ()
    if name=='OMEGA':return s,s.discard+s.deck if not s.recursive else ()
    if name=='DUPLICATE':return s,s.hand
    if name.startswith('DIVIDE_'):
        n=int(name.split('_')[1]); n=1 if s.iter>=5 else n
        target=s.deck[s.iter-1:s.iter]
        return s,target*n
    if name in ('ADD_TRIGGER','ADD_TIMER','ADD_DEATH_TRIGGER'):
        z,a=draw(s);z,b=draw(z);return z,a+b
    if name.startswith('RANDOM_') or name=='DRAW_RANDOM':return choose(s,s.deck)
    if name=='DRAW_RANDOM_X3':
        z,a=choose(s,s.deck);return z,a*3
    if name=='DRAW_3_RANDOM':
        z=s;out=()
        for _ in range(3):z,a=choose(z,z.deck);out+=a
        return z,out
    raise ValueError(name)

def word(s,names):
    out=()
    for a in names:s,x=action(s,a);out+=x
    return s,out

def relabel(s,pi):
    return replace(s,deck=tuple(pi[c]for c in s.deck),hand=tuple(pi[c]for c in s.hand),discard=tuple(pi[c]for c in s.discard),order=tuple(pi[c]for c in s.order))

BASE_ACTIONS=['DUPLICATE','DIVIDE_2','DIVIDE_3','DIVIDE_4','DIVIDE_10','ALPHA','GAMMA','OMEGA','ADD_TRIGGER','ADD_TIMER','ADD_DEATH_TRIGGER','DRAW_RANDOM','DRAW_RANDOM_X3','DRAW_3_RANDOM','RANDOM_SPELL']
TYPES=['PROJECTILE','STATIC_PROJECTILE','OTHER','MATERIAL','UTILITY','DRAW_MANY','MODIFIER','PASSIVE']
# This deliberately over-admits one typed random form for every recorded type.
MENU=BASE_ACTIONS+['RANDOM_'+t for t in TYPES]

def declaration(name,A):
    if name=='GREEK3':
        words=[(['ALPHA'],['GAMMA'],['DRAW'])[a%3]for a in range(A)]
        fail='Letters 0 and 3 invoke the identical command at the same state; one-character ciphertexts and final states coincide.'
    elif name=='DIVIDE4':
        words=[[['DIVIDE_2','DIVIDE_3','DIVIDE_4','DIVIDE_10'][a%4]]for a in range(A)]
        fail='At normal iter=1 the very first letter emits 2/3/4/10 labels, with adjacent doubles. At iter=5 all four commands emit the same deck[5].'
    elif name=='COPYWORD':
        words=[['ALPHA']*a+['GAMMA']for a in range(A)]
        fail='Letter a emits a+1 labels. Letter 1 already has width two. Retaining only the last would be the prohibited W5-style sampler and would erase the prefix information.'
    else:raise ValueError(name)
    return dict(id=name,A=A,key_law='Uniform permutation of 83 distinct physical labels; no acceptance filter; all other parameters public and fixed',deck_key_bits='log2(83!)',added_key_bits=0,words=words,iter=1,recursive=False,finish='After each word, move hand to discard; ordered refill only at deck exhaustion',family='Letter-dependent',family_reason='Letter selects a fixed action word; no read register',settling='0 for nonmutating copies; no uniform finite settling for mixed copy/draw GREEK3; DIVIDE4 is not a unit-emission cipher',map_text='NOT_RUN: no decoder; no map/prose cipher draw',nearest_idea='961 (spell copy/draw); 198 (conditional relabelling); 548/582 (repeat/reader analogy)',failure=fail,status='NOT_BUILT')
