"""Which pivot placements are even testable on isomorphic legs?"""
import json
import time
from collections import defaultdict, Counter
from screen import OUT, anchors, code, compile_pair, legal, load, menu, pairs, token, windows


def permitted(pair,k,sig):
    n=len(sig)
    ts=[]
    local=[]
    lo,hi=0,n
    for word,h in pair:
        start=k-h
        stop=start+len(word)
        left,right=max(start,0),min(stop,n)
        ts.append({start+i:c for i,c in enumerate(token(word)) if 0<=start+i<n})
        lo,hi=max(lo,start),min(hi,stop)
        substring=token(word)[left-start:right-start]
        local.append(code(substring)==code(sig[left:right]))
    a,b=ts
    compatible=code(a[x] for x in range(lo,hi))==code(b[x] for x in range(lo,hi))
    return compatible,tuple(local)


def replay_selection(pair,back,sig):
    # Work in distances from last included clock, without clipping any slices.
    locations=[]
    for word,h in pair:
        chars={}
        for i,c in enumerate(word):
            offset=back+h-i
            if 0<=offset<len(sig):
                chars[offset]=c.lower() if i and c==word[i-1] else c
        locations.append(chars)
    def matrix(m,keys):
        return {(i,j) for i in keys for j in keys if i<j and m[i]==m[j]}
    a,b=locations
    shared=a.keys() & b.keys()
    return matrix(a,shared)==matrix(b,shared),tuple(
        matrix(m,m)==matrix(sig[::-1],m) for m in locations)


def construct(pair,k,n):
    # Fix joint text labels first. Extend an isomorphism by copying classes
    # onto fresh symbols where a phrase leaves part of its partner uncovered.
    _,target,shape=compile_pair(pair)
    d=len(pair[0][0])
    rows=[{},{}]
    for arr,(_,h),part in zip(rows,pair,[target[:d],target[d:]]):
        arr.update(enumerate(part,k-h))
    unique=iter(range(max(target)+1,82))
    a,b=rows
    forward,reverse={},{}
    for t in range(n):
        if t in a and t in b:
            forward[a[t]]=b[t]
            reverse[b[t]]=a[t]
    for t in range(n):
        if t not in a:
            a[t]=reverse[b[t]] if t in b and b[t] in reverse else next(unique)
        if t not in b:
            b[t]=forward[a[t]] if a[t] in forward else next(unique)
        forward[a[t]]=b[t]
        reverse[b[t]]=a[t]
    start=1-min(min(a),min(b))
    wires={}
    for name,row in zip('ab',rows):
        # Left pad only if its partner overhangs farther.
        arr=[82]+[80+(i%2) for i in range(start+min(row)-1)]
        arr.extend(row[i] for i in range(min(row),max(row)+1))
        assert legal(arr)
        wires[name]=tuple(arr)
    pivot=start+k
    assert code(windows(wires,('a',pivot,'b',pivot),shape))==target
    sig=code(wires['a'][start:start+n])
    assert sig==code(wires['b'][start:start+n])
    assert permitted(pair,k,sig)==(True,(True,True))
    assert replay_selection(pair,n-1-k,sig)==(True,(True,True))


def run():
    start=time.monotonic()
    _,atlas=load()
    signatures={r['id']:r['core_signature'] for r in atlas}
    out={}
    for key,pair in menu():
        raw,unique,inside=Counter(),Counter(),Counter()
        reasons=defaultdict(list)
        for pos,legs in anchors(atlas).items():
            verdicts=[]
            for pid,s,t,u,v in legs:
                k=pos[1]-s
                sig=signatures[pid]
                ok,local=permitted(pair,k,sig)
                assert (ok,local)==replay_selection(pair,v-1-pos[3],sig)
                assert ok or not all(local)
                if ok:
                    construct(pair,k,t-s)
                flags=dict(generic=ok,fixed=all(local),hide=local[int(key[-1]=='0')],
                           wall=local[int(key[-1]=='1')])
                raw.update(flags)
                if all(0<=k-h and k-h+len(w)<=len(sig) for w,h in pair):
                    inside.update(flags)
                    inside['total']+=1
                verdicts.append(flags)
                if flags['fixed']:
                    reasons[pid].append(k)
            unique.update({tag:all(f[tag] for f in verdicts) for tag in flags})
        out[key]=dict(raw=raw,unique=unique,inside=inside,local_survivors=dict(reasons))
    out['seconds']=time.monotonic()-start
    (OUT/'selection.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)


if __name__=='__main__':
    run()
