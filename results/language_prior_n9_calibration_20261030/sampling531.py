from base531 import *

def alignment(truth,text):
    return min(sum(x!=perm[y] for x,y in zip(truth,text)) for perm in PERMS)

def tie_grade(stem):
    got=grade(stem);out=read(f'generated/solver/{stem}.output.json');ans=read(f'generated/evaluator/{stem}.answer.json')
    truth=canon(x for b in ans['plaintext'] for x in b);rows=out['rows']
    tr=next(r for r in rows if tuple(r['plaintext'])==truth);maximum=max(Q(r['A_weight']) for r in rows)
    top=[r for r in rows if Q(r['A_weight'])==maximum];is_top=Q(tr['A_weight'])==maximum
    ds=[alignment(truth,r['plaintext']) for r in top];material=is_top and any(50*d>len(truth) for d in ds)
    got['tie']=dict(truth_top=is_top,width=len(top),truth_weight=tr['A_weight'],top_weight=str(maximum),strict_miss=not is_top,tie_miss=is_top and not got['arms']['A']['correct'],truth_top_tie=is_top and len(top)>1,material=material,distances=ds,gate_equivalent_top_count=sum(50*d<=len(truth) for d in ds),material_win=material and got['arms'].get('B2',{}).get('correct',False))
    return got


def make_synthetic(tag,L,arm):
    # POS and NEG differ only in the distribution of latent strings.
    r=random.Random(tag);p=params(L);key=old.make_key(p,r);op=openings(p)
    tables=Source(read('generated/language_model.json')).tables
    def window(n):
        seq=[];context=0
        for t in range(n):
            k=min(t+1,len(tables)) if arm=='POS' else 1
            probs=tables[k-1].reshape(-1,3)[context if arm=='POS' else 0]
            u=r.random();x=0 if u<probs[0] else 1 if u<probs[0]+probs[1] else 2
            seq.append(x);context=(context*3+x)%3**min(len(tables)-1,t+1)
        return seq
    for attempt in range(10000):
        base=window(max(p['lengths']));text=[base[:n] for n in p['lengths']]
        for t,g,children in p['forks']:
            vals=r.sample(range(3),len(children))
            for child,v in zip(children,vals):
                for b in child:text[b][t]=v
        for b in range(9):
            for t in range(op[b]+1,len(text[b])):
                if r.random()<.12:
                    v=r.randrange(2);text[b][t]=v+(v>=text[b][t])
        m=r.randint(p['motif_min'],p['motif_max']);motif=window(m)
        for b,off in zip((1,2),p['motif_offsets']):
            s=r.randint(op[b]+1,len(text[b])-m-off)
            for at in (s,s+off):text[b][at:at+m]=motif
        for t,g,children in p['forks']:
            child=r.randrange(len(children));v=window(1)
            for b in children[child]:text[b][t+1:t+2]=v
        if old.tree(text)==p['prefix']:break
    else:raise RuntimeError('synthetic source rejection cap')
    ct=old.encode(key,text);assert physical(key,text)==ct;stem=f'{tag}_L{L}'
    save(f'generated/solver/{stem}.input.json',dict(tag=tag,language=arm,params=p,ciphertext=ct))
    save(f'generated/evaluator/{stem}.answer.json',dict(key=key,plaintext=text,source=arm,attempts=attempt+1))
    return stem


def inputs_seal(stage,stems):
    save(stage+'_INPUT_SEAL.json',dict(files={f'generated/solver/{s}.input.json':digest(ROOT/f'generated/solver/{s}.input.json') for s in stems},protocol_sha256=digest(ROOT/'PROTOCOL.json'),checkpoint=clock(stage+'_inputs_sealed')))

