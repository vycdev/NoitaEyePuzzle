"""Pinned narrow-law model with only task-local runtime bookkeeping."""
from pf1275_common import *
import types,functools,unicodedata
fc=types.ModuleType('tc1245_common');fc.__dict__.update({k:v for k,v in globals().copy().items() if not k.startswith('__')});sys.modules['tc1245_common']=fc
import tc1245_model as model
# Pure definitions only: do not import historical runtimes or write their storage.
defs('scripts/pt1270_puzzle.py',{'contract','fold','plant','condition'},globals())
@functools.lru_cache(None)
def corpus(lang):
    out=[]
    source=R/'SOURCES.json'
    if not source.exists():source=ROOT/'results/tcpartial_1270_20261110/SOURCES.json'
    for b in read(source)['books']:
        if b['language']!=lang:continue
        assert pin(ROOT/b['body']['path'])==b['body'];ps=[fold(v) for v in read(ROOT/b['body']['path'])]
        out.append((b['id'],[v for v in ps if len(v)>=140]))
    assert out;return out
def truncated(p):
    z=json.loads(json.dumps(p));counts=[]
    for row in p['crib']:
        n=next((i for i,v in enumerate(row) if v is None),len(row));assert all(v is None for v in row[n:]);counts.append(n)
    z['crib']=[row[:n] for row,n in zip(p['crib'],counts)];z['ciphertext']=[row[:n] for row,n in zip(p['ciphertext'],counts)]
    z['copies']=[[b,t,c,u,l] for b,t,c,u,l in p.get('copies',[]) if t+l<=counts[b] and u+l<=counts[c]]
    z['fold_words']=True;return z
def forward(p,T,resolved=None):
    """Literal deck continuation; a failed path retains its causal letter set.

    Readers are the model's fixed bank, never estimated from hidden letters.
    Unknown read *events* and action rows are delegated to the exact extension.
    """
    n=p.get('n',83);a=p.get('a',27);rs=model.banks(n,a);reader={r:j for j,r in enumerate(rs)}
    decks=[[p['fixed_q'].index(i) for i in range(n)] for _ in p['ciphertext']]
    pt=[[] for _ in decks];actions=[set() for _ in decks];initial=model.union_source([],lengths=list(map(len,p['ciphertext'])),extra=[((b,t+i),(c,u+i)) for b,t,c,u,l in p.get('copies',[]) for i in range(l)])
    group={cell:i for i,g in enumerate(initial) for cell in g};values={};seen=0;reads=[]
    for t in range(max(map(len,decks)) if False else max(map(len,p['ciphertext']))):
        for b,row in enumerate(p['ciphertext']):
            if t>=len(row):continue
            site=decks[b].index(row[t]);x=reader.get(site);reason=None
            if x is None:reason='NO_LETTER_CAN_EMIT'
            elif p['crib'][b][t] is not None and x!=p['crib'][b][t]:reason='PREFIX_MISMATCH'
            elif group[b,t] in values and values[group[b,t]]!=x:reason='BROKEN_TIE'
            elif resolved is not None and x not in resolved:reason='LETTER_ABSENT_FROM_PREFIX'
            if reason:
                involved=set(actions[b]);involved.update(v for v in (x,values.get(group[b,t]),p['crib'][b][t]) if v is not None)
                return dict(complete=False,plaintext=pt,contradiction=dict(reason=reason,cell=[b,t],depth=seen,body_depth=t,suffix_depth=t-next((i for i,v in enumerate(p['crib'][b]) if v is None),len(row)),read_site=site,letter=x,involved_letters=sorted(involved)),reads=reads)
            pt[b].append(x);values[group[b,t]]=x;reads.append([b,t,x,site]);seen+=1;actions[b].add(x)
            decks[b]=[decks[b][(v+1)%n] for v in T[x]]
    k=dict(T=T,q=p['fixed_q'],plaintext=pt);model.verify(p,k)
    return dict(complete=True,plaintext=pt,key=k,contradiction=None,reads=reads)
