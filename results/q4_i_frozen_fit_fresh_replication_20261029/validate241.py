"""Independent source/RNG/operator, physical scatter, BFS and brute detector audits."""
from common241 import *
import collections,itertools,re,struct
from fractions import Fraction as F
LENGTHS=[98,102,117,101,136,123,118,119,113];OPEN=[24,24,24,5,9,5,20,20,20]
PAIRS=list(itertools.combinations(range(9),2))
PREFIX=[max([2]+[t for t,g in [(5,{3,4,5,6,7,8}),(9,{4,6,7,8}),(20,{6,7,8}),(24,{0,1,2})] if i in g and j in g]) for i,j in PAIRS]
PAIR=[[0]*9 for _ in range(9)]
for (i,j),t in zip(PAIRS,PREFIX):PAIR[i][j]=PAIR[j][i]=t
class RNG:
    def __init__(self,seed):self.x=seed&0xffffffff
    def below(self,n):
        assert n>0,n;self.x=(self.x+0x6d2b79f5)&0xffffffff;z=self.x
        z=((z^(z>>15))*(z|1))&0xffffffff
        z^=(z+(((z^(z>>7))*(z|61))&0xffffffff))&0xffffffff
        return ((z^(z>>14))&0xffffffff)*n//4294967296
    def shuffle(self,a):
        a=list(a)
        for i in range(len(a)-1,0,-1):j=self.below(i+1);a[i],a[j]=a[j],a[i]
        return a
def rng(ns,*tags):return RNG(struct.unpack('<I',hashlib.sha256(json.dumps([ns,*tags],separators=(',',':'),ensure_ascii=False).encode()).digest()[:4])[0])
def prefix(a,b):
    for i,(x,y) in enumerate(zip(a,b)):
        if x!=y:return i
    return min(len(a),len(b))
def tree(pt):return [prefix(pt[i],pt[j]) for i,j in PAIRS]
def forks():
    out=[]
    for t in range(25):
        seen=set()
        for i in range(9):
            if i in seen:continue
            parent=[j for j in range(9) if j==i or PAIR[i][j]>=t];seen.update(parent);groups=[];done=set()
            for a in parent:
                if a in done:continue
                g=[j for j in parent if j==a or PAIR[a][j]>t];groups.append(g);done.update(g)
            if len(groups)>1:out.append(dict(fork=t,parent=parent,children=groups))
    return out
BOOKS=None
def books():
    global BOOKS
    if BOOKS is not None:return BOOKS
    p=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/fingerprint_catalogue_20261029/PROTOCOL.json');meta=json.loads(p.read_text())['source']['books'];BOOKS=[]
    for b in meta:
        path=Path('/Users/vycdev/code/NoitaEyePuzzle')/b['path'];assert pin(path)['sha256']==b['sha256'];raw=path.read_text()
        m=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',raw,re.I)
        if m:raw=raw[m.end():]
        m=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',raw,re.I)
        if m:raw=raw[:m.start()]
        alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÄÖÅ' if b['language']=='fi' else '')+' '
        text=re.sub('[^'+alphabet[:-1]+']+',' ',raw.upper()).strip();BOOKS.append(dict(**b,text=text,alphabet=alphabet))
    return BOOKS
def baseline(trial,arm):
    b=books()[trial%9];text=b['text'];alpha=b['alphabet'];A=len(alpha);r=RNG(202610292314+300000000+trial*107);start=r.below(len(text)-400);base=list(map(alpha.index,text[start:start+400]));pt=[base[:n] for n in LENGTHS]
    for f in forks():
        letters=r.shuffle(range(A))[:len(f['children'])]
        for g,a in zip(f['children'],letters):
            for i in g:pt[i][f['fork']]=a
    rate=0 if arm=='E' else 30 if arm=='D' else 12
    for i in range(9):
        for t in range(OPEN[i]+1,LENGTHS[i]):
            if r.below(100)<rate:
                a=r.below(A-1);pt[i][t]=a+(a>=pt[i][t])
    if arm in 'AD':
        rr=RNG(202610290103+500000000+trial*137);rp=RNG(202610290201+700000000+trial*151)
        original=24+rr.below(17);source=rr.below(len(text)-original);L=min(original,30);tokens=list(map(alpha.index,text[source:source+L]));events=[]
        for i in range(9):
            if rr.below(1000000)<600000:
                at=OPEN[i]+1+rr.below(LENGTHS[i]-OPEN[i]-original)
                if i not in (1,2):events.append((i,at))
        for body,gap in [(1,30),(2,35)]:
            lo=OPEN[body]+1;hi=LENGTHS[body]-L-gap;at=lo+rp.below(hi-lo+1);events.extend([(body,at),(body,at+gap)])
        for i,at in events:pt[i][at:at+L]=tokens
    if arm=='C':
        sk=[s[:] for s in pt];rc=RNG(202610290860+600000000+trial*163)
        for f in forks():
            t=f['fork']
            for g in f['children']:
                n=max(LENGTHS[i] for i in g)-t-1;start=rc.below(len(text)-n);tokens=list(map(alpha.index,text[start:start+n]))
                for i in g:pt[i][t]=sk[i][t];pt[i][t+1:]=tokens[:LENGTHS[i]-t-1]
    assert tree(pt)==PREFIX;return pt

def edited(trial,arm):
    base=baseline(trial,arm);b=books()[trial%9];r=rng(121000000,'source','TB3',trial)
    for attempt in range(1,100001):
        pt=[s[:] for s in base];events=[]
        for f in forks():
            members=f['children'][r.below(len(f['children']))];start=r.below(len(b['text'])-3+1);tokens=list(map(b['alphabet'].index,b['text'][start:start+3]));at=f['fork']+1
            for i in members:pt[i][at:at+3]=tokens
            events.append(dict(members=members,at=at,tokens=tokens))
        if tree(pt)==PREFIX:return pt,events,attempt
    raise AssertionError('SOURCE_CAP')
def independent(group,trial):
    pt=baseline(trial,'E');b=books()[trial%9];r=rng(266000000,'independent-window',group);windows=[]
    for i in range(9):
        at=OPEN[i]+1;L=LENGTHS[i]-at;start=r.below(len(b['text'])-L+1);pt[i][at:]=list(map(b['alphabet'].index,b['text'][start:start+L]));windows.append(dict(body=i,at=at,start=start,length=L))
    assert tree(pt)==PREFIX;return pt,windows

def copy_plan(ns,group,arm,c):
    r=rng(ns,'copy',group,arm,c);K=[0,103,205,308,411,514][c];left=K;lengths=[]
    while left:L=min(left,[24,32,40][r.below(3)]);lengths.append(L);left-=L
    for attempt in range(1,10001):
        cap=[0]+[LENGTHS[i]-OPEN[i]-1 for i in range(1,9)];jobs=[[] for _ in range(9)]
        for L in sorted(lengths,reverse=True):
            eligible=[i for i in range(1,9) if cap[i]>=L]
            if not eligible:break
            i=eligible[r.below(len(eligible))];jobs[i].append(L);cap[i]-=L
        else:break
    else:raise AssertionError('packing')
    events=[]
    for i in range(1,9):
        jobs_i=r.shuffle(jobs[i]);slack=LENGTHS[i]-OPEN[i]-1-sum(jobs_i);bars=sorted(r.shuffle(range(slack+len(jobs_i)))[:len(jobs_i)]);last=-1;at=OPEN[i]+1
        for L,bar in zip(jobs_i,bars):
            at+=bar-last-1;j=r.below(i);u=r.below(LENGTHS[j]-L+1);events.append(dict(body=i,at=at,length=L,source_body=j,source_start=u));at+=L;last=bar
    return dict(c=c,K=K,lengths=lengths,packing_attempts=attempt,events=events)
def reconstruct(base,events):
    pt=[s[:] for s in base]
    for e in events:
        i,t,L,j,u=(e[k] for k in ('body','at','length','source_body','source_start'));assert j<i and t>OPEN[i];pt[i][t:t+L]=pt[j][u:u+L]
    return pt

def physical(q):
    k=q['key'];deck=k['deck'];read=k['read'];actions=k['actions'];assert sorted(deck)==list(range(83));assert len(set(read))==len(read)==(27 if q['language']=='en' else 30)
    bank={v:a for a,v in enumerate(read)};ui=[]
    for a,u in enumerate(actions):
        assert sorted(u)==list(range(83)) and all(u[v]!=read[a] for v in read)
        inverse=[0]*83
        for j,v in enumerate(u):inverse[v]=j
        ui.append(inverse)
    for word,cs in zip(q['pt'],q['S']):
        # Decode using label locations, unlike producer deck-gather encoder.
        loc=[deck.index(c) for c in range(83)];got=[]
        for c in cs:
            a=bank[loc[c]];got.append(a);loc=[ui[a][p] for p in loc]
        assert got==word
        # Independently reencrypt via old-position -> new-position scatter.
        d=deck[:];out=[]
        for a in word:
            out.append(d[read[a]]);nxt=[0]*83
            for old in range(83):nxt[ui[a][old]]=d[old]
            d=nxt
        assert out==cs
    assert list(map(len,q['S']))==list(map(len,q['pt']))==LENGTHS
    assert tree(q['S'])==tree(q['pt'])==PREFIX
    assert all(0<=x<83 and (not t or s[t-1]!=x) for s in q['S'] for t,x in enumerate(s))
    sites=set()
    for e in q['copy_events']:
        i,t,L,j,u=(e[k] for k in ('body','at','length','source_body','source_start'));assert j<i and t>OPEN[i] and 0<=u<=LENGTHS[j]-L and t+L<=LENGTHS[i]
        assert q['pt'][i][t:t+L]==q['pt'][j][u:u+L]==e['tokens']
        for x in range(t,t+L):assert (i,x) not in sites;sites.add((i,x))
    assert len(sites)==q['K']==[0,103,205,308,411,514][q['c']]

def bfs(S,H):
    off=[];n=0
    for s in S:off.append(n);n+=len(s)
    adj=collections.defaultdict(set)
    for h in H:
        assert 0<=h['start']<h['end']<=len(S[h['i']]) and 0<=h['other_start']<h['other_end']<=len(S[h['j']])
        for t in range(h['length']):
            a=off[h['i']]+h['start']+t;b=off[h['j']]+h['other_start']+t;adj[a].add(b);adj[b].add(a)
    todo=set(adj);sizes=[]
    while todo:
        frontier=[todo.pop()];count=0
        while frontier:
            a=frontier.pop();count+=1
            for b in adj[a]:
                if b in todo:todo.remove(b);frontier.append(b)
        sizes.append(count)
    assert all(n>1 for n in sizes)
    return dict(R=sum(sizes),J=len(sizes),rank=sum(n-1 for n in sizes))
def brute(S):
    cuts=[max([prefix(s,t) for t in S[:i]],default=0) for i,s in enumerate(S)];H=[]
    for i,j in itertools.combinations(range(len(S)),2):
        a,b=S[i],S[j]
        for delta in range(1-len(a),len(b)):
            lo=max(cuts[i],cuts[j]-delta,0,-delta);hi=min(len(a),len(b)-delta)
            if hi-lo<24:continue
            rights=set()
            for left in range(lo,hi):
                f={};g={};eq=0;end=left
                while end<hi:
                    x,y=a[end],b[end+delta]
                    if x in f and f[x]!=y or y in g and g[y]!=x:break
                    f[x]=y;g[y]=x;eq+=x==y;end+=1
                if end not in rights:
                    L=end-left
                    if L>=24 and eq*4<=L and L-len(f)>=3:H.append((i,j,left,end,left+delta,end+delta,delta,L,L-len(f),len(f),eq,tuple(sorted(f.items()))))
                    rights.add(end)
    return cuts,sorted(H)
def canonical(h):return tuple(h[k] for k in ('i','j','start','end','other_start','other_end','offset','length','strength','distinct','literal_equalities'))+(tuple(map(tuple,h['arrows'])),)
def source_audit():
    clock('stage1_before_independent_source_topology_audit');n=0
    for q in rows('sources.jsonl'):
        if q['condition']=='I':pt,ww=independent(q['group'],q['source_trial']);assert ww==q['windows']
        else:
            pt,ee,attempt=edited(q['source_trial'],q['condition']);assert attempt==q['attempts'];assert ee==[{k:e[k] for k in ('members','at','tokens')} for e in q['edits']]
        assert pt==q['pt'],(q['group'],q['condition']);n+=1
    for q in read('TOPOLOGY.json'):
        assert q['plans']==[copy_plan(241000000,q['group'],'fixed-topology',c) for c in range(6)]
    sel=read('SELECTION.json');assert len(sel)==72 and len({q['source_trial'] for q in sel})==72
    for split,n0 in [('train',16),('test',16),('pilot',4)]:assert collections.Counter(q['language'] for q in sel if q['split']==split)=={'en':n0,'fi':n0}
    save('SOURCE_AUDIT.json',dict(status='PASS',independent_full_background_reconstructions=n,independent_topology_reconstructions=72*6,book_normalization='Python regex, separately authenticated raw pins',no_score_rejections=True));clock('stage1_source_topology_checkpoint_PASS')
def validate(stage):
    clock('validation_'+stage+'_before');background={(q['group'],q['condition']):q['pt'] for q in rows('sources.jsonl')};top={q['group']:q['plans'] for q in read('TOPOLOGY.json')};wanted={tuple(z) for z in read('PROTOCOL.json')['validation']['full_detector_group_conditions']};keypins={};n=chars=ndet=copy=0;scores=[]
    for q in rows(stage+'_packets.jsonl'):
        physical(q);assert bfs(q['S'],q['H'])=={k:q['score'][k] for k in ('R','J','rank')}
        p=top[q['group']][q['c']];assert [{k:e[k] for k in ('body','at','length','source_body','source_start')} for e in q['copy_events']]==p['events']
        assert reconstruct(background[q['group'],q['condition']],p['events'])==q['pt']
        k=(q['group'],q['id']);digest=sha(json.dumps(q['key'],sort_keys=True).encode())
        assert keypins.setdefault(k,digest)==digest
        if (stage=='production' and (q['group'],q['condition']) in wanted) or (stage=='pilot' and q['group']==64):
            cuts,H=brute(q['S']);assert cuts==q['cuts'] and H==sorted(canonical(h) for h in q['H']),q['uid'];ndet+=1
        n+=1;chars+=1027;copy+=q['K'];scores.append({k:v for k,v in q.items() if k not in ('pt','S','key','copy_events','H','cuts')})
        if n%504==0:clock('validation_'+stage+'_progress_'+str(n))
    assert n==(288 if stage=='pilot' else 4032)
    assert scores==list(rows(stage+'_scores.jsonl'))
    if stage=='production':assert ndet==216
    save('VALIDATION_'+stage.upper()+'.json',dict(status='PASS',packets=n,independent_decoded_characters=chars,independent_reencrypted_characters=chars,independent_BFS_graphs=n,full_brute_detector_packets=ndet,distinct_written_destinations_audited=copy,all36_openings_per_packet=True,acyclic_lineage=True,keys_paired_across_conditions_quotas=True,copy_topology_paired_across_conditions_mechanisms=True,exact_source_reconstruction=True));clock('validation_'+stage+'_checkpoint_PASS')
def instrument_audit():
    clock('stage2_before_independent_instrument_audit');n=0
    for q in rows('instrument.jsonl'):
        assert bfs(q['S'],q['H'])==q['score'];assert q['score']['rank']==q['expected'];K=q['expected'];L=len(q['S'][0]);assert (q['score']['R'],q['score']['J'])==((K+L,L) if K else (0,0));cuts,H=brute(q['S']);assert cuts==q['cuts'] and H==sorted(canonical(h) for h in q['H']);n+=1
    # Finite graph cases isolate duplicate edges, repeated exemplars and overlap cycles.
    def edge(i,j,a,b,L):return dict(i=i,j=j,start=a,end=a+L,other_start=b,other_end=b+L,length=L)
    tests=[([],0),([edge(0,1,0,0,24)],24),([edge(0,1,0,0,24)]*2,24),([edge(0,1,0,0,24),edge(0,2,0,0,24)],48),([edge(0,1,0,0,32),edge(0,1,8,8,32)],40),([edge(0,1,0,0,32),edge(1,2,0,0,32),edge(0,2,0,0,32)],64)]
    for H,rank in tests:assert bfs([list(range(64))]*3,H)['rank']==rank
    # Deliberate finite false positive: arbitrary numeric relabelling is detected
    # without any textual copy provenance; low-repetition and literal filters reject.
    S=[[i%5 for i in range(32)],[(i%5)+10 for i in range(32)]];_,H=brute(S);assert H and bfs(S,[dict(zip(('i','j','start','end','other_start','other_end','offset','length','strength','distinct','literal_equalities','arrows'),h)) for h in H])['rank']>=32
    assert not brute([list(range(24)),list(range(30,54))])[1]
    assert not brute([[i%5 for i in range(32)]]*2)[1]
    clip=[list(range(70,80))+[0,1,2,3,1,4,2,0]*4,list(range(70,80))+[10,11,12,13,11,14,12,10]*4];cuts,ch=brute(clip);assert cuts==[0,10] and ch and all(h[4]>=10 for h in ch)
    assert brute([[],[]])==([0,0],[])
    save('INSTRUMENT_AUDIT.json',dict(status='PASS',known_rank_BFS_and_full_brute_detectors=n,finite_graph_cases=len(tests),finite_false_positive_witness=True,clipping_empty_low_repetition_literal_filters=True,ideal_claim='instrument capability only'))
    clock('stage2_instrument_audit_checkpoint_PASS')
def historical_four():
    clock('stage2_before_four224_independent_physical_replays');old=ROOT/'results/copy_fraction_estimator_20261029';sel=json.loads((old/'SELECTION.json').read_text());source={q['language']:q['source_trial'] for q in sel[:2]};wanted={('en','A',0,'TC'),('en','C',4,'O3'),('fi','D',3,'Q4'),('fi','E',5,'TC')};got=[]
    # Stream exact allowlisted synthetic file only; no historical score used.
    for line in (old/'generated/precheck_packets.jsonl').open():
        q=json.loads(line);k=(q['language'],q['arm'],q['c'],q['id'])
        if k not in wanted:continue
        b,_,_=edited(source[q['language']],q['arm']);plan=copy_plan(224000000,q['group'],q['arm'],q['c']);assert reconstruct(b,plan['events'])==q['pt'];physical(q)
        assert plan['events']==[{k:e[k] for k in ('body','at','length','source_body','source_start')} for e in q['copy_events']]
        got.append(dict(language=k[0],arm=k[1],c=k[2]/10,id=k[3],group=q['group'],source_trial=source[q['language']],characters=1027,exact=True))
    assert len(got)==4;save('FOUR224_REPLAYS.json',dict(status='PASS',cases=got,independent_source_operator_decode_reencrypt=True,characters=4108));clock('stage2_four224_replays_checkpoint_PASS')
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='sources':source_audit()
    elif mode=='instrument':instrument_audit()
    elif mode=='historical':historical_four()
    else:validate(mode)
