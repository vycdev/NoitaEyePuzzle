"""Independent frozen TB3/A+BE3 source. Public books and synthetic data only."""
import hashlib, json, pathlib, re
ROOT=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/action_strength_dose_v2_20261030')
PUBLIC=ROOT/'generated/public'
LENGTHS=(98,102,117,101,136,123,118,119,113)
PREFIX=(24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20)
OPEN=(24,24,24,5,9,5,20,20,20)
MASK=2**32-1
class Stream:
    def __init__(self,seed): self.state=int(seed)&MASK
    def below(self,n):
        assert n>0
        self.state=(self.state+0x6d2b79f5)&MASK; z=self.state
        z=((z^(z>>15))*(z|1))&MASK
        z^=(z+(((z^(z>>7))*(z|61))&MASK))&MASK
        return (((z^(z>>14))&MASK)*n)>>32
    def shuffle(self,seq):
        a=list(seq)
        for i in range(len(a)-1,0,-1):
            j=self.below(i+1);a[i],a[j]=a[j],a[i]
        return a
    def sample(self,seq,n):return self.shuffle(seq)[:n]
def tagged(namespace,*args):
    s=json.dumps([namespace,*args],separators=(',',':'),ensure_ascii=False).encode()
    return Stream(int.from_bytes(hashlib.sha256(s).digest()[:4],'little'))
def load_books():
    paths=json.loads((ROOT/'reused611/vendor/results/fingerprint_catalogue_20261029/PROTOCOL.json').read_text())['source']['books']
    out=[]
    for b in paths:
        raw=(PUBLIC/b['path']).read_bytes()
        assert len(raw)==b['bytes'] and hashlib.sha256(raw).hexdigest()==b['sha256']
        s=raw.decode('utf-8',errors='replace');m=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',s,re.I)
        if m:s=s[m.end():]
        m=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',s,re.I)
        if m:s=s[:m.start()]
        # JavaScript uppercase differs from Python for a few historical Unicode cases;
        # fixture replay checks the positions actually used, while length is audited below.
        alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÄÖÅ' if b['language']=='fi' else '')+' '
        text=re.sub('[^A-ZÄÖÅ]+' if b['language']=='fi' else '[^A-Z]+',' ',s.upper()).strip()
        out.append({**b,'text':text,'alphabet':alphabet})
    return out
P=[[0]*9 for _ in range(9)];it=iter(PREFIX)
for i in range(9):
    for j in range(i+1,9):P[i][j]=P[j][i]=next(it)
def tree():
    out=[]
    for t in range(25):
        done=set()
        for i in range(9):
            if i in done:continue
            parent=[j for j in range(9) if j==i or P[i][j]>=t];done.update(parent)
            children=[]; seen=set()
            for j in parent:
                if j in seen:continue
                group=[h for h in parent if h==j or P[j][h]>t];seen.update(group);children.append(group)
            out.append((t,parent,children))
    return out
TREE=tree()
def lcp(a,b):
    for i,(x,y) in enumerate(zip(a,b)):
        if x!=y:return i
    return min(len(a),len(b))
def opening(pt):return tuple(lcp(pt[i],pt[j]) for i in range(9) for j in range(i+1,9))
def source(trial,books=None,namespace=632000000):
    b=(books or load_books())[trial%9];text=b['text'];alphabet=b['alphabet'];A=len(alphabet)
    base_rng=Stream(202610292314+300000000+trial*107)
    start=base_rng.below(len(text)-400);base=[alphabet.index(x) for x in text[start:start+400]]
    pt=[base[:n] for n in LENGTHS]
    for t,parent,children in TREE:
        if len(children)>1:
            letters=base_rng.sample(range(A),len(children))
            for a,group in zip(letters,children):
                for i in group:pt[i][t]=a
        elif len(parent)>1:
            for i in parent:pt[i][t]=pt[parent[0]][t]
    for i in range(9):
        for t in range(OPEN[i]+1,len(pt[i])):
            if base_rng.below(100)<12:
                a=base_rng.below(A-1);pt[i][t]=a+(a>=pt[i][t])
    motif_rng=Stream(202610290103+500000000+trial*137)
    forced_rng=Stream(202610290201+700000000+trial*151)
    original=24+motif_rng.below(17); motif_start=motif_rng.below(len(text)-original); length=min(original,30)
    motif=[alphabet.index(x) for x in text[motif_start:motif_start+length]];events=[]
    for i in range(9):
        if motif_rng.below(1000000)<600000:
            at=OPEN[i]+1+motif_rng.below(len(pt[i])-OPEN[i]-original)
            if i not in (1,2):events.append((i,at))
    for i,delta in [(1,30),(2,35)]:
        low=OPEN[i]+1;high=len(pt[i])-length-delta;at=low+forced_rng.below(high-low+1)
        events.extend([(i,at),(i,at+delta)])
    for i,at in events:pt[i][at:at+length]=motif
    assert opening(pt)==PREFIX
    r=tagged(namespace,'source','TB3',trial)
    for attempt in range(1,100001):
        result=[p[:] for p in pt]
        for t,parent,children in TREE:
            if len(children)<2:continue
            members=children[r.below(len(children))];s=r.below(len(text)-2);tokens=[alphabet.index(c) for c in text[s:s+3]]
            for i in members:result[i][t+1:t+4]=tokens
        if opening(result)==PREFIX:
            assert tuple(map(len,result))==LENGTHS
            return {'pt':result,'book':b['book'],'language':b['language'],'alphabet':alphabet,'attempts':attempt,'start':start,'motif_start':motif_start,'events':events}
    raise RuntimeError('SOURCE_STRUCTURAL_CAP')
