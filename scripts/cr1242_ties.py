"""From-raw opening trie, same-clock mask, and census source hypotheses."""
from cr1242_io import *
from cr1242_stage0 import dump
from cr1242_skeleton import load_raw
import itertools

class DSU:
    def __init__(self,lengths):
        self.cells=[(b,t) for b,n in enumerate(lengths) for t in range(n)]
        self.p={x:x for x in self.cells};self.rank=0
    def find(self,x):
        if self.p[x]!=x:self.p[x]=self.find(self.p[x])
        return self.p[x]
    def add(self,x,y):
        x,y=self.find(tuple(x)),self.find(tuple(y))
        if x==y:return False
        self.p[y]=x;self.rank+=1;return True
    def groups(self):
        g={}
        for x in self.cells:g.setdefault(self.find(x),[]).append(list(x))
        return sorted(g.values())

def build(ct,windows):
    d=DSU(list(map(len,ct)));opening=[];mask=[];copy=[]
    # All pairwise literal opening trie relations; DSU emits a deterministic
    # independent basis, without assuming only the two longest triples.
    for b,c in itertools.combinations(range(9),2):
        for t,(x,y) in enumerate(zip(ct[b],ct[c])):
            if x!=y:break
            if d.add((b,t),(c,t)):opening.append([[b,t],[c,t]])
    opening_rank=d.rank
    # The two long opening triples are data-derived as components sharing
    # at least20initial cells. Mask returns are scoped to these triples,
    # rather than adding accidental same-clock matches between other bodies.
    long=DSU([1]*9)
    for b,c in itertools.combinations(range(9),2):
        if ct[b][:20]==ct[c][:20]:long.add((b,0),(c,0))
    for t in range(49):
        for b,c in itertools.combinations(range(9),2):
            if long.find((b,0))==long.find((c,0)) and ct[b][t]==ct[c][t] and d.add((b,t),(c,t)):mask.append([[b,t],[c,t]])
    mask_rank=d.rank-opening_rank
    for j,w in enumerate(windows):
        b,s=w['left'];c,t=w['right']
        for off in range(w['length']):
            if d.add((b,s+off),(c,t+off)):copy.append(dict(left=[b,s+off],right=[c,t+off],window=j,offset=off))
    return dict(opening=opening,mask=mask,copy=copy,opening_rank=opening_rank,mask_rank=mask_rank,
                copy_rank=d.rank-opening_rank-mask_rank,rank=d.rank,classes=d.groups(),windows=windows)

if __name__=='__main__':
    ct=load_raw('Eye')
    census=json.loads(read(OUT/'SKELETON_CENSUS1242.json','own frozen census'))
    independent=build(ct,census['packets']['Eye']['selected_core_windows'])
    dump('SKELETON_FREEZE1242.json',dict(utc=utc(),method='All literal-prefix trie ties; first49 same-clock returns within data-derived20-cell opening triples; selected maximal-isomorph spans as an explicit inner-copy hypothesis',
        prepush_amendment='Initial all-body same-clock diagnostic yielded47mask edges; this includes accidental cross-opening matches. Scoped to the two known long-opening triples before any S3 receipt content access. Original47diagnostic is retained in the checkpoint/log.',
        qualification='Isomorphism establishes a pattern relation, never proves equal plaintext. New core selection and any extra same-clock ties are hypotheses until source-model checks; all maximal spans separately retained.',**independent))
    print('independent ranks',independent['opening_rank'],independent['mask_rank'],independent['copy_rank'],independent['rank'])
    checkpoint('stage1_ties_frozen')
