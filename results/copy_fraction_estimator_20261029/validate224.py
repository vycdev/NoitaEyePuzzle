"""Independent physical, graph, return and canonical strip audits for step224."""
from common import *
import collections
import itertools
import re

LENGTHS=[98,102,117,101,136,123,118,119,113]
OPEN=[24,24,24,5,9,5,20,20,20]
PREFIX=[max([2]+[L for L,g in ((5,{3,4,5,6,7,8}),(9,{4,6,7,8}),(20,{6,7,8}),(24,{0,1,2})) if i in g and j in g]) for i,j in itertools.combinations(range(9),2)]

def prefix(a,b):
    bits=''.join('1' if x==y else '0' for x,y in zip(a,b))
    return len(bits.split('0')[0])

def physical(q):
    k=q['key'];A=len(k['read']);r=k['read'];n=83
    assert sorted(k['deck'])==list(range(n)) and len(set(r))==A
    inverses=[]
    for a,u in enumerate(k['actions']):
        assert sorted(u)==list(range(n))
        assert all(u[v]!=r[a] for v in r)
        ui=[None]*n
        for j,v in enumerate(u):ui[v]=j
        inverses.append(ui)
    decoded=[]
    # label->position forward motion and inverse reader bank, without the
    # producer's deck gather, scatter decoder or helper functions.
    for word,cs in zip(q['pt'],q['S']):
        loc=[k['deck'].index(c) for c in range(n)];got=[]
        for a,c in zip(word,cs):
            bank={j:b for b,j in enumerate(r)}
            b=bank[loc[c]];got.append(b)
            assert b==a and loc[c]==r[a]
            loc=[inverses[b][j] for j in loc]
        decoded.append(got)
    assert decoded==q['pt']
    assert list(map(len,q['S']))==LENGTHS
    assert [prefix(a,b) for a,b in itertools.combinations(q['S'],2)]==PREFIX
    assert [prefix(a,b) for a,b in itertools.combinations(q['pt'],2)]==PREFIX
    assert all(0<=x<83 for s in q['S'] for x in s)
    assert all(a!=b for s in q['S'] for a,b in zip(s,s[1:]))
    flat=[]
    for e in q['copy_events']:
        i,t,L,j,u=(e[k] for k in ('body','at','length','source_body','source_start'))
        assert j<i and t>OPEN[i]
        assert q['pt'][i][t:t+L]==q['pt'][j][u:u+L]==e['tokens']
        flat.extend((i,x) for x in range(t,t+L))
    assert len(flat)==len(set(flat))==q['K']==(q['c']*1027+5)//10

def graph(q):
    starts=[0]
    for L in LENGTHS:starts.append(starts[-1]+L)
    adj=collections.defaultdict(set)
    for h in q['H']:
        for j in range(h['length']):
            a=starts[h['i']]+h['start']+j;b=starts[h['j']]+h['other_start']+j
            adj[a].add(b);adj[b].add(a)
    seen=set();sizes=[]
    for v in adj:
        if v in seen:continue
        todo=[v];comp=set()
        while todo:
            w=todo.pop()
            if w in comp:continue
            comp.add(w);todo.extend(adj[w]-comp)
        seen.update(comp);sizes.append(len(comp))
    assert all(L>1 for L in sizes)
    R=sum(sizes);J=len(sizes)
    assert (R,J,R-J)==tuple(q['score'][k] for k in ('R','J','rank'))

def lag(q):
    bins=[0]*5;opp=0;count=0
    for x,y in itertools.combinations(q['S'],2):
        d=prefix(x,y)
        if not 0<d<min(len(x),len(y)):continue
        bits=''.join('1' if a==b else '0' for a,b in zip(x[d+1:d+65],y[d+1:d+65]))
        for j,(a,b) in enumerate(((0,4),(4,8),(8,16),(16,32),(32,64))):bins[j]+=bits[a:b].count('1')
        count+=len(re.findall('1',bits[:32]));opp+=len(bits[:32])
    assert bins==q['score']['lag_counts'] and count==q['score']['S32'] and opp==q['score']['opportunities32']==1152

def brute_detector(S):
    cuts=[max([prefix(s,t) for t in S[:i]],default=0) for i,s in enumerate(S)]
    H=[]
    # Enumerate left ends independently; no sliding-window or multiplicity
    # structure from the production detector. Keep first interval per right.
    for i,j in itertools.combinations(range(9),2):
        a,b=S[i],S[j]
        for delta in range(1-len(a),len(b)):
            lo=max(cuts[i],cuts[j]-delta,0,-delta);hi=min(len(a),len(b)-delta)
            if hi-lo<24:continue
            seen_right=set()
            for left in range(lo,hi):
                f={};g={};equal=0;end=left
                while end<hi:
                    x,y=a[end],b[end+delta]
                    if (x in f and f[x]!=y) or (y in g and g[y]!=x):break
                    f[x]=y;g[y]=x;equal+=x==y;end+=1
                if end not in seen_right:
                    size=end-left
                    if size>=24 and equal*4<=size and size-len(f)>=3:
                        H.append((i,j,left,end,left+delta,end+delta,delta,size,size-len(f),len(f),equal,tuple(sorted(f.items()))))
                    seen_right.add(end)
    return sorted(H)

def canonical(h):
    return tuple(h[k] for k in ('i','j','start','end','other_start','other_end','offset','length','strength','distinct','literal_equalities'))+(tuple(map(tuple,h['arrows'])),)

def validate(stage):
    clock('validation_'+stage+'_before')
    file=GEN/(stage+'_packets.jsonl');count=chars=detectors=0;copy_tokens=0;keys={};sourceplans={};score_rows=[]
    for line in file.open():
        q=json.loads(line);physical(q);graph(q);lag(q);count+=1;chars+=1027;copy_tokens+=q['K'];score_rows.append(q['score'])
        group=q['group'];id_=q['id']
        key=(group,id_);kh=hashlib.sha256(json.dumps(q['key'],sort_keys=True).encode()).hexdigest()
        if key in keys:assert keys[key]==kh
        else:keys[key]=kh
        sk=(group,q['c']);ph=hashlib.sha256(json.dumps(q['pt']).encode()).hexdigest()
        if sk in sourceplans:assert sourceplans[sk]==ph
        else:sourceplans[sk]=ph
        # Six full independent detector comparisons in precheck; nine in pilot.
        wanted=(q['arm']=='C' and q['c'] in (0,3) and q['language']=='en') if stage=='precheck' else (q['group'] in (0,16,17) and q['c']==3)
        if wanted:
            assert brute_detector(q['S'])==sorted(canonical(h) for h in q['H']),q['uid']
            detectors+=1
    assert count==(180 if stage=='precheck' else 576)
    if stage=='pilot':
        saved=[json.loads(s) for s in (GEN/'pilot_scores.jsonl').read_text().splitlines()]
        assert score_rows==saved
    save('VALIDATION_'+stage.upper()+'.json',dict(status='PASS',packets=count,independent_physical_characters=chars,independent_BFS_graphs=count,independent_regex_lag_recounts=count,independent_full_detectors=detectors,exact_copy_destination_tokens=copy_tokens,matched_keys_across_c=True,matched_sources_across_mechanisms=True,zero_doubles=True,exact_roundtrips=True,all36_openings=True,score_rows_match_packets=True))
    clock('validation_'+stage+'_checkpoint_PASS')

if __name__=='__main__':validate(sys.argv[1])
