import json, random, time
from pathlib import Path
HERE=Path(__file__).resolve().parent
N=83
SUPPORT_SIZES=(1,7,27,82)
PREFIX_LABELS=(0,13,82)
SEED=2026100571


def step(deck,selected,base,hold):
    out=deck[selected];d=deck.copy();d[selected],d[hold]=d[hold],d[selected]
    moved=[None]*len(d)
    for old,card in enumerate(d):moved[base[old]]=card
    return out,moved

def encrypt(plain,base,hold,initial):
    d=list(initial);out=[]
    for p in plain:
        c,d=step(d,p,base,hold);out.append(c)
    return out,d

def swap_copy(deck,a,b):
    out=list(deck);out[a],out[b]=out[b],out[a];return out

def random_base(rng,hold):
    xs=[i for i in range(N) if i!=hold];rng.shuffle(xs)
    b=list(range(N))
    for i,x in zip((i for i in range(N) if i!=hold),xs):b[i]=x
    b[hold]=hold
    return b

def forward_case(rng,size,prefix):
    hold=(prefix+1)%N;base=random_base(rng,hold);initial=list(range(N));rng.shuffle(initial)
    if initial[hold]==prefix:
        other=(hold+1)%N;initial[hold],initial[other]=initial[other],initial[hold]
    a=initial.index(prefix)
    support={a};support.update(rng.sample([i for i in range(N) if i not in (hold,a)],size-1));c=initial[a]
    bodies=[[a]+[rng.choice(sorted(support)) for _ in range(23)], [a]+[rng.choice(sorted(support)) for _ in range(31)], [a]+[rng.choice(sorted(support)) for _ in range(17)]]
    full=[];post=[]
    for body in bodies:
        stream,d=encrypt(body,base,hold,initial);full.append(stream)
        _,e=step(initial,a,base,hold);post.append(e)
        if d is None:pass
    if len({tuple(x) for x in post})!=1:raise AssertionError('common first action did not yield common reset')
    E=post[0]
    Bnorm=[None]*N
    for old in range(N):Bnorm[E[old]]=E[base[old]]
    hn=E[hold];Pnorm={E[q] for q in support}
    if hn!=c or Bnorm[hn]!=hn or hn in Pnorm or len(Pnorm)!=size:raise AssertionError('gauge/hold/support error')
    norm_bodies=[[E[q] for q in body[1:]] for body in bodies]
    normalized=[encrypt(body,Bnorm,hn,list(range(N)))[0] for body in norm_bodies]
    if any(full[i][1:]!=normalized[i] for i in range(len(full))):raise AssertionError('forward suffix ciphertext mismatch')
    return {'size':size,'prefix_card':c,'original_hold':hold,'normalized_hold':hn,'support_size_preserved':len(Pnorm)==size,'normalized_hold_not_in_support':hn not in Pnorm,'common_post_event_reset':True,'suffix_ciphertexts_match':True,'body_count':len(bodies),'event_count':sum(map(len,bodies))}

def converse_case(rng,size,c):
    hold=c;base=random_base(rng,hold);support=set(rng.sample([i for i in range(N) if i!=c],size));a=rng.choice(sorted(support))
    suffixes=[[rng.choice(sorted(support)) for _ in range(L)] for L in (23,31,17)]
    # Desired post-prefix deck E[p]=B[p]. Undo the first swap to form D0.
    E=list(base);D0=swap_copy(E,c,a)
    first,post=step(D0,a,base,c)
    if first!=c or post!=list(range(N)):raise AssertionError('converse prepend did not return to identity')
    full=[ [first]+encrypt(s,base,c,post)[0] for s in suffixes]
    normalized=[encrypt(s,base,c,list(range(N)))[0] for s in suffixes]
    if any(full[i][1:]!=normalized[i] for i in range(len(full))):raise AssertionError('converse suffix mismatch')
    return {'size':size,'prefix_card':c,'chosen_first_code':a,'first_emission_is_c':True,'post_first_deck_identity':True,'support_excludes_hold':c not in support,'body_count':len(full),'suffix_ciphertexts_match':True}

def no_shared_prefix_control():
    base=list(range(N));hold=0;initial=list(range(N));a,b=1,2
    ca,Da=step(initial,a,base,hold);cb,Db=step(initial,b,base,hold)
    return {'first_outputs_differ':ca!=cb,'post_event_decks_differ':Da!=Db,'scope_excludes_no_shared_prefix':ca!=cb and Da!=Db}

def main():
    t=time.monotonic();rng=random.Random(SEED);forward=[];converse=[]
    for i,size in enumerate(SUPPORT_SIZES):forward.append(forward_case(rng,size,PREFIX_LABELS[i%len(PREFIX_LABELS)]))
    for i,size in enumerate(SUPPORT_SIZES):converse.append(converse_case(rng,size,PREFIX_LABELS[(i+1)%len(PREFIX_LABELS)]))
    no_prefix=no_shared_prefix_control()
    ok=all(x['support_size_preserved'] and x['normalized_hold_not_in_support'] and x['suffix_ciphertexts_match'] for x in forward) and all(x['first_emission_is_c'] and x['post_first_deck_identity'] and x['support_excludes_hold'] and x['suffix_ciphertexts_match'] for x in converse) and no_prefix['scope_excludes_no_shared_prefix']
    result={'status':'PASS_SYNTHETIC_ONLY' if ok else 'FAIL','scope':'synthetic only; no actual inputs or prior numeric results used','forward_roundtrips':forward,'converse_roundtrips':converse,'no_shared_prefix_control':no_prefix,'elapsed_seconds':round(time.monotonic()-t,4)}
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,indent=2))
    if not ok:raise SystemExit(1)
if __name__=='__main__':main()
