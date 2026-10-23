"""Construct known-key synthetic full-mask examples; never fit Eye labels/keys.

The inherited, previously published equality mask is a construction target,
not held-out evidence or plaintext. No literal trials are repeated.
"""
import json
import random
import purho_card_magic as p


def options(e,state,k):
    if e.f=='cyclic_gak':return [(t,e.D[(state+e.R[t])%83]) for t in range(e.m)]
    if e.f=='solitaire_gap':return [(t,e.D[(state+1+(t+k)%82)%83]) for t in range(e.m)]
    if e.f=='solitaire_direct':return [(t,e.D[(t+k)%82]) for t in range(e.m)]
    return [(t,state[e.R[t]]) for t in range(e.m)]


def advance(e,state,token,emitted):
    if e.f in ('cyclic_gak','solitaire_gap'):return e.inv[emitted]
    if e.f=='solitaire_direct':return state
    q=e.shuffles[e.classes[token]] if e.classes is not None else e.actions[e.R[token]]
    return [state[i] for i in q]


def construct(e,target,rng):
    length=len(target)+2000
    if e.f.startswith('solitaire_'):
        g=e.Sol(83,e.soldeck);stream=[g.output() for _ in range(length)]
    else:stream=[None]*length
    for attempt in range(100):
        a=e.inv[0] if e.f in ('cyclic_gak','solitaire_gap') else e.D[:]
        b=a if isinstance(a,int) else a[:]
        ta=[];tb=[];wa=[];wb=[];failed=False
        for i,k in enumerate(stream):
            left=[x for x in options(e,a,k) if not wa or x[1]!=wa[-1]]
            right=[x for x in options(e,b,k) if not wb or x[1]!=wb[-1]]
            if i<len(target) and target[i]=='1':
                rb={v:t for t,v in right}
                pairs=[(t,rb[v],v,v) for t,v in left if v in rb and (i>=24 or t==rb[v])]
                if not pairs:failed=True;break
                x,y,c,d=rng.choice(pairs)
            else:
                x,c=rng.choice(left)
                choices=[(y,d) for y,d in right if i>=len(target) or c!=d]
                if not choices:failed=True;break
                y,d=rng.choice(choices)
            ta.append(x);tb.append(y);wa.append(c);wb.append(d)
            a=advance(e,a,x,c);b=advance(e,b,y,d)
        if failed:continue
        assert e.crypt(ta,False)==wa and e.crypt(tb,False)==wb
        assert e.crypt(wa)==ta and e.crypt(wb)==tb
        mask=''.join('1' if x==y else '0' for x,y in zip(wa,wb))
        assert mask[:len(target)]==target
        assert ta[:24]==tb[:24]
        repeats=[sum(x==y for x,y in zip(w,w[1:])) for w in (wa,wb)]
        assert repeats==[0,0]
        return dict(status='CONSTRUCTED',attempts=attempt+1,mask_matches=len(target),
            no_adjacent_repeats=True,support=[len(set(wa)),len(set(wb))],
            plaintext_a=ta,plaintext_b=tb,cipher_a=wa,cipher_b=wb)
    return dict(status='NO_WITNESS_WITHIN100_SYNTHETIC_RESTARTS',attempts=100)


def main():
    source=p.ROOT/'results/divergence_text_hunt_20261023/PROFILES.json';raw=source.read_bytes()
    profile=json.loads(raw)
    pair=next(r for r in profile['pairs'] if r['a']=='east1' and r['b']=='west1')
    mask=pair['equality_mask_full'].replace(' ','');assert len(mask)==98 and mask[:24]=='1'*24
    Sol,xcore=p.cores();decks=p.deck_menu();rng=random.Random(2026102312);rows=[];bulk=[]
    for family in p.FAMILIES:
        p.check_time();c=dict(family=family,alphabet_name='FI30',palette='spread',key='',deck='mnemonica/CDHS/append31')
        e=p.Engine(c,decks,Sol,xcore);w=construct(e,mask,rng);bulk.append(dict(family=family,**w))
        rows.append(dict(family=family,maximum_label_support=e.support(),forbidden_ordered_pairs=e.forbidden(),
            **{k:v for k,v in w.items() if k not in ('plaintext_a','plaintext_b','cipher_a','cipher_b')}))
    p.save('generated/FULL_PROFILE_WITNESSES.json',bulk)
    p.save('FULL_PROFILE_SYNTHETIC.json',dict(source=source.relative_to(p.ROOT).as_posix(),source_sha256=p.sha(raw),
        created_utc=p.utc(),seed=2026102312,target_mask=mask,rows=rows,
        timing='Supplement after the completed literal trials. Original pretrial controls already covered the first49 positions. No post hoc changes to keys/settings/scores/trials.',
        limits='Synthetic plaintext is deliberately constructed against an already known binary equality target with a supplied fixed key. Different later plaintexts may compensate for different states. This proves existence only, not natural-language plausibility, equal suffix plaintext, unknown-key recovery, author intent, or a gate pass. Readout positions/alphabet/decks unchanged. Intrinsic support82 variants still cannot jointly account for all83 Eye values.'))
    print(json.dumps(rows))


if __name__=='__main__':main()
