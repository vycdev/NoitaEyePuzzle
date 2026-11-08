"""COLRED independent physical M1 puzzle encrypter.

Literal affine source site, Prouhet rank ordering, body chart, and previous-letter
clock. No decoder, earlier simulator, or table implementation is imported.
"""
import functools,math,random
from cr1197_common import *

ALIGN=[54,57,60,50,52,54,56,58,60]
@functools.lru_cache(None)
def rank_permutation(h):
    shifted=lambda x:(x+7*h+5)%83
    order=sorted(range(83),key=lambda x:(shifted(x).bit_count()%(1+h%6),shifted(x)))
    inverse=[None]*83
    for rank,x in enumerate(order):inverse[x]=rank
    return inverse

def legal(cfg,key,sigma,q=27):
    assert sorted(sigma)==list(range(83))
    for name,menu in [('period','periods'),('rank','ranks'),('multiplier','multipliers'),('power','powers'),('shift','shifts')]:
        assert key[name] in cfg[menu]
    assert len(key['offsets'])==9 and all(v in cfg['body_offsets'][i] for i,v in enumerate(key['offsets']))
    assert len(key['tau'])==q and all(0<=v<cfg['r'] for v in key['tau'])

def encode(cfg,key,sigma,plaintext,q=27):
    legal(cfg,key,sigma,q);out=[]
    for b,row in enumerate(plaintext):
        encoded=[];previous=None
        for t,letter in enumerate(row):
            assert 0<=letter<q
            base=t if t<49 else t-ALIGN[b]+key['offsets'][b]
            phase=(base+(key['tau'][previous] if previous is not None else 0))%key['period']
            h=phase+key['period']*key['rank']
            site=(key['multiplier']*pow(letter+1,key['power'],83)+key['shift'])%83
            glyph=rank_permutation(h)[site]
            if t>=49 and b:
                exponent=2*b+1
                while math.gcd(exponent,82)!=1:exponent+=1
                glyph=(pow((glyph+3*b)%83,exponent,83)+b*b)%83
            encoded.append(sigma[glyph]);previous=letter
        out.append(encoded)
    return out

def draw(rng,q=27,r=6):
    cfg=dict(periods=[13,17,19,23],ranks=list(range(6)),multipliers=list(range(1,83)),
             powers=[e for e in range(1,83) if math.gcd(e,82)==1],shifts=list(range(83)),
             body_offsets=[list(range(4))]*5+[[0]]*4,r=r)
    key={k:rng.choice(cfg[m]) for k,m in [('period','periods'),('rank','ranks'),('multiplier','multipliers'),('power','powers'),('shift','shifts')]}
    key['offsets']=[rng.choice(x) for x in cfg['body_offsets']]
    key['tau']=[rng.randrange(r) for _ in range(q)]
    sigma=rng.sample(range(83),83)
    return cfg,key,sigma

def grade(output,answer,cfg):
    if output['status']!='SAT':return dict(status=output['status'],correct=None,gate_success=False,reencryption=False)
    key=output['key']|dict(tau=output['tau']);pt=output['plaintext'];ct=answer['ciphertext']
    exact=encode(cfg,key,output['sigma'],pt)==ct
    correct=sum(x==y for a,b in zip(pt,answer['plaintext']) for x,y in zip(a,b))
    total=sum(map(len,answer['plaintext']))
    # The planted and recovered legal witnesses jointly certify every residual.
    planted=encode(answer['config'],answer['key'],answer['sigma'],answer['plaintext'])==ct
    shape=list(map(len,pt))==list(map(len,ct))
    return dict(status='SAT',correct=correct,total=total,accuracy=correct/total,
                residuals=total-correct,reencryption=exact,planted_reencryption=planted,
                residual_equivalence=exact and planted and shape,
                gate_success=correct/total>=.98 and exact and planted and shape,
                unique_plaintext_claim=False,gate_credit=False)
