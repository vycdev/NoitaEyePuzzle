"""Last-occurrence distances, separate train/extend verifier, physical layouts."""
from recheck import *
from verify_optional import layouts
from collections import defaultdict

def distances(seq):
    last={}
    ans=[]
    for j,x in enumerate(seq):
        ans.append(j-last.get(x,j))
        last[x]=j
    return bytes(ans) if len(seq)<=136 else ans

def verify(t,wire):
    k=len(t)*2//3
    table={}
    inv={}
    seen=set()
    a=b=novel=0
    for j,(x,y) in enumerate(zip(t,wire)):
        if j==k:old=set(table)
        if table.setdefault(x,y)!=y or inv.setdefault(y,x)!=x:return 0
        if x.startswith('#'):
            pair=(t[j-1],x)
            if j<k:seen.add(pair)
            elif x in old:
                b+=1
                novel+=j>k and t[j-1] in old and pair not in seen
        elif j>=k and x in old:a+=1
    return a+b if a>=2 and b>=2 and novel else 0

def check_roles():
    data=json.loads((out/'opportunity.json').read_text())
    for item in json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())['rows']:
        s=item['core_signature']
        k=2*len(s)//3
        bound=[i for i in range(k,len(s)) if s[i] in s[:k]]
        claim=data['roles'][item['id']]
        assert bound==claim['bound']
        if len(bound)<4:
            assert not claim['feasible_tags']
            continue
        masks=set()
        for widths in layouts(len(s)):
            marks=''.join('S#'[:w] for w in widths)
            if len(set(zip(s,marks)))!=len(set(s)):continue
            if len({x for x,v in zip(s,marks) if v=='#'})>12:continue
            if verify([v+str(x) for v,x in zip(marks,s)],s):
                masks.add(tuple(i for i,v in enumerate(marks) if v=='#' and s[i] in {s[j] for j in bound}))
        assert sorted(masks)==sorted(map(tuple,claim['feasible_tags']))

def run():
    start=time.monotonic()
    check_roles()
    data=json.loads((out/'anywhere.json').read_text())
    b=rebuild()
    lengths=[int(x) for x in data if x.isdigit()]
    total={n:Counter() for n in lengths}
    full=defaultdict(list)
    prefix=Counter()
    ranges=defaultdict(Counter)
    plants=Counter()
    for n in lengths:
        k=2*n//3
        for label,row in b.items():
            if n>34 and len(row)!=n:continue
            for i in range(len(row)-n+1):
                d=distances(row[i:i+n])
                full[d].append((label,i))
                prefix[n,d[:k]]+=1
                total[n]['target']+=1
                total[n]['four_opportunities']+=int(sum(1 for j in range(k,n) if row[i+j] in row[i:i+k])>=4)
                if n>34:total[n]['body_inventory']=d.count(0)
    for row in book():
        seq=[x for u,v in row for x in ([u,'#'+v] if v else [u])]
        d=distances(seq)
        boundaries={i for i,v in enumerate(seq) if v[0]!='#'}|{len(seq)}
        for end in boundaries:
            for n in lengths:
                if end-n not in boundaries:continue
                k=2*n//3
                c=total[n]
                z=bytes(v if v<=i else 0 for i,v in enumerate(d[end-n:end]))
                count=z.count(0)
                ranges[n][count]+=1
                clean=1 not in z
                c['source']+=1
                c['training']+=prefix[n,z[:k]]
                c['no_double']+=clean
                c['fits_83']+=count<=83
                if n>34:
                    c['equal_inventory']+=count==c['body_inventory']
                    c['equal_and_clean']+=count==c['body_inventory'] and clean
                hits=full.get(z,[])
                c['full']+=len(hits)
                t=seq[end-n:end]
                if n<=34:
                    # Plant using distance links, assigning signs in descending order.
                    wire=[]
                    for v in z:wire.append(wire[-v] if v else 82-len(wire))
                    if verify(t,wire):
                        j=next(j for j in range(k,n) if t[j][0]=='#' and t[j] in t[:k])
                        wire[j]=0
                        assert verify(t,wire)==0
                        plants[n]+=1
                        c['qualified_source']+=1
                for label,i in hits:
                    c['qualified_full']+=bool(verify(t,b[label][i:i+n]))
    for n,c in total.items():
        obs=data[str(n)]
        want=Counter(obs['counts'])
        if n>34:del want['qualified_source']
        assert +c==+want,(n,c,want)
        assert [min(ranges[n]),max(ranges[n])]==obs['inventory']
    res=dict(seconds=time.monotonic()-start,verified=len(total),planted_and_corrupted=plants)
    print(res)
    (out/'verify_anywhere.json').write_text(json.dumps(res,indent=2)+'\n')
if __name__=='__main__':run()
