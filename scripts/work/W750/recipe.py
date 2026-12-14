"""Reconstruct selected alternative setup arrays from the compact receipts.
Examples from repo root:
  python -B scripts/work/W750/recipe.py symmetric 0
  python -B scripts/work/W750/recipe.py shared 2
  python -B scripts/work/W750/recipe.py outcomes 0
Use --all-rows to include byte arrays. No panel payloads are read.
"""
from fractions import Fraction as F
import argparse
import json
from model import M,P,S,OUT,Budget,base,save,sha


def recipes(group):
    def read(name):
        return json.loads((OUT/(name+'.json')).read_text())
    if group=='shared':
        return read('shared_witness')['examples']
    if group=='outcomes':
        return [v for case in read('outcomes')['cases'] for v in case['examples']]
    if group=='mixed':
        return read('mixed_witness')['examples']
    return read('witnesses')['recipes']


def extract(group,row,all_rows=False):
    if group=='symmetric':
        x=row['first_seed']
        a,b=F(row['a']),F(row['b'])
        m,s=row['shuffle'],row['singleton']
        first,suffix,order=row['starts'][0]
        expected=[first]+row['suffixes'][suffix]
        digest=row['rank_sha256'][order]
        perm=row['sha256']
    else:
        x=row['seed']
        a,b=map(F,row['point'] if 'point' in row else row['pt'])
        m,s=30,1
        expected=row['lengths']
        digest=row['rank_sha256']
        perm=row['shuffle_sha256']
    seed=x
    lengths=[]
    table=[]
    force=row.get('force',[1]*len(expected))
    for h,f in zip(row['holds'],force,strict=True):
        x,l,seq=base.forward(x,83,(a,b),f,h)
        lengths.append(l)
        table.append(bytes(v-(v>h) for v in seq))
    assert lengths==expected and digest==sha(b''.join(table))
    if group=='symmetric':
        a,b=F(0),F(1,2)
    cards=[]
    for n,last in ((m,1-s),(83,1)):
        deck=list(range(n))
        for i in range(n-1,last-1,-1):
            x=x*M%P
            j=int((i+a)*x/P+b)
            deck[j],deck[i]=deck[i],deck[j]
        cards.append(bytes(deck))
        if n==m:
            assert x==S
    assert sha(cards[0])==perm and list(cards[1][74:])==base.deal(S)[-1][74:]
    if 'deal_sha256' in row:
        assert sha(cards[1])==row['deal_sha256']
    result=dict(seed=seed,holds=row['holds'],force=force,lengths=lengths,rank_sha256=digest,
                per_row_sha256=[sha(v) for v in table],input=list(cards[0]),input_sha256=perm,
                deck_sha256=sha(cards[1]))
    if all_rows:
        result.update(ranked=[list(v) for v in table],deck=list(cards[1]))
    return result


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('group',choices=['symmetric','shared','outcomes','mixed','check'])
    args.add_argument('index',type=int,nargs='?',default=0)
    args.add_argument('--all-rows',action='store_true')
    opt=args.parse_args()
    if opt.group=='check':
        b=Budget()
        groups={}
        for g in ('symmetric','shared','outcomes','mixed'):
            groups[g]=[]
            for row in recipes(g):
                info=extract(g,row)
                groups[g].append([info[k] for k in ('seed','rank_sha256','input_sha256','deck_sha256')])
        print({k:len(v) for k,v in groups.items()},b.report())
        save('recipe_check',dict(verified=groups,time=b.report()))
    else:
        print(json.dumps(extract(opt.group,recipes(opt.group)[opt.index],opt.all_rows),indent=1))
