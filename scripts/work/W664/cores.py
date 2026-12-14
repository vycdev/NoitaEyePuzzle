"""Small equality-only contradictions at fixed length."""
from time import monotonic
from subprocess import check_output
import json
from weave import OUT, TEXT, WORDS, panels, windows, rng, route, ARMS, weave, tokens, pattern
from routes import bitpath


def check(w,path,tag,names):
    letters=list(map(iter,TEXT))
    t=tokens([(l,next(letters[l])) for l in path],tag)
    assert path.count(0)==13
    earlier={}
    for j,(lang,c,b) in enumerate(t):
        if (lang,c) in names:
            assert earlier.setdefault((lang,c,b),w[j])==w[j]


def solve(rows,tag):
    keys=[(0,c) for c in 'HAO']+[(1,c) for c in 'SE'] if tag else [(None,c) for c in 'HAMOISNE']
    cmd=f'{tag} {len(rows)}\n'+''.join(' '.join(map(str,w))+'\n' for n,s,w in rows)
    lines=check_output(['generated/work_W664/cores'],input=cmd,text=True).splitlines()
    results={}
    for line in lines:
        mask,*flat=map(int,line.split())
        hits=dict(zip(flat[::2],flat[1::2]))
        assert 2*len(hits)==len(flat)
        names={x for j,x in enumerate(keys) if mask>>j&1}
        for z,path in hits.items():
            check(rows[z][2],bitpath(path,31),tag,names)
        results[mask]=hits
    assert len(results)==2**len(keys)
    zero=[]
    for mask,h in results.items():
        subs=[mask^(1<<j) for j in range(len(keys)) if mask>>j&1]
        assert all(h.keys()<=results[u].keys() for u in subs)
        if not h and all(results[u] for u in subs):
            examples=[]
            for sub in subs:
                k,path=next(iter(results[sub].items()))
                examples.append([sub,len(results[sub]),*rows[k][:2],''.join(map(str,bitpath(path,31)))])
            zero.append(dict(mask=mask,letters=[c for j,(l,c) in enumerate(keys) if mask>>j&1],
                             remove_one=examples))
    return dict(order=keys,spans=[len(results[i]) for i in range(len(results))],minimal=zero)


def main():
    start=monotonic()
    out=[]
    rows=list(windows(panels()))
    for tag in (1,0):
        planted=[]
        for i in range(12):
            r=rng('core',12*tag+i)
            path=list(route(*ARMS[i%8][:2]))
            if i>=4:
                r.shuffle(path)
            it=list(map(iter,TEXT))
            t=tokens([(l,next(it[l])) for l in path],tag)
            planted.append(('plant',i,pattern(t)))
        assert min(solve(planted,tag)['spans'])==12
        ans=solve(rows,tag)
        print(tag,[(x['letters'],[r[1] for r in x['remove_one']]) for x in ans['minimal']],monotonic()-start,flush=True)
        out.append(ans)
    (OUT/'cores.json').write_text(json.dumps(dict(results=out,seconds=monotonic()-start),indent=2)+'\n')


if __name__=='__main__':
    main()
