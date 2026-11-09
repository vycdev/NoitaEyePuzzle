"""Actual-coordinate literal-copy hypothesis; no puzzle key or letter fitting."""
from ck1225_common import *
import unicodedata
class DSU:
    def __init__(self):self.p={}
    def find(self,x):
        x=tuple(x);self.p.setdefault(x,x)
        if self.p[x]!=x:self.p[x]=self.find(self.p[x])
        return self.p[x]
    def join(self,a,b):
        a,b=self.find(a),self.find(b)
        if a!=b:self.p[max(a,b)]=min(a,b)
    def classes(self):
        d=collections.defaultdict(list)
        for a in sorted(self.p):d[self.find(a)].append(list(a))
        return sorted(v for v in d.values() if len(v)>1)
    def rank(self):return sum(len(c)-1 for c in self.classes())
def windows():return read(ROOT/'results/marathon109_1222_20261109/ISOTARGET_RESULT1222.json')['kept']
def skeleton(shift=False):
    d=DSU();edges=[];ranks={}
    for kind,classes in [('opening',read(ROOT/'results/skelr_1205_20261108/SKELETON1205.json')['levels']['S1']),('mask',[x['cells'] for x in read(ROOT/'results/copyspan_1221_20261109/TIE_PROVENANCE1221.json')['classes'] if x['source']=='E1/W1mask'])]:
        before=d.rank()
        for j,c in enumerate(classes):
            for b in c[1:]: d.join(c[0],b);edges.append(dict(kind=kind,source=c[0],target=b,provenance=j))
        ranks[kind]=d.rank()-before
    before=d.rank()
    for w in windows():
        for t in range(w['length']):
            a=[w['i'],w['start']+t];b=[w['j'],w['other_start']+t+int(shift)]
            assert b[1]<L[b[0]];d.join(a,b);edges.append(dict(kind='copy',source=a,target=b,window=w['clause'],offset=t))
    ranks['copy']=d.rank()-before
    return d,edges,ranks
@lru_cache(None)
def corpus(lang,role='panel',mode='A27'):
    books=[x for x in read(R/'SOURCES1225.json')['books'] if x['language']==lang and role in x.get('roles',[x['role']])]
    out=[]
    for b in books:
        s=(ROOT/b['body']['path']).read_text().lower()
        s=re.sub('[^a-zåäö]+',' ',unicodedata.normalize('NFC',s)).strip() if mode=='A30' else re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode()).strip()
        assert len(s)>5000;out.append((b['book'],s))
    assert out,(lang,role);return out
def source(lang,seed,role='panel',mode='A27'):
    rng=random.Random(seed);abc='abcdefghijklmnopqrstuvwxyzåäö ' if mode=='A30' else ABC
    pt=[];prov=[]
    for n in L:
        book,s=rng.choice(corpus(lang,role,mode));off=rng.randrange(len(s)-n);pt.append([abc.index(x) for x in s[off:off+n]]);prov.append(dict(book=book,offset=off,length=n))
    classes=read(R/'SKELETON1225.json')['classes']
    for cl in classes:
        b,t=cl[0];a=pt[b][t]
        for b,t in cl:pt[b][t]=a
    return pt,prov
def violations(pt,classes):return [j for j,c in enumerate(classes) if len({pt[b][t]for b,t in c})!=1]
def main():
    clock('stage1_start');disk('stage1_start',True)
    d,edges,ranks=skeleton();classes=d.classes();ww=windows()
    coverage=collections.defaultdict(list)
    for w in ww:
        for side,b,st in [('source',w['i'],w['start']),('target',w['j'],w['other_start'])]:
            for t in range(st,st+w['length']):coverage[b,t].append(dict(window=w['clause'],side=side,offset=t-st))
    variants={}
    variants['passage_boundaries']=sorted({(b,t) for w in ww for b,st,en in [(w['i'],w['start'],w['end']),(w['j'],w['other_start'],w['other_end'])] for t in (st-1,en) if 0<=t<L[b]})
    variants['outside_all_certified_passages']=[(b,t) for b,n in enumerate(L) for t in range(n) if (b,t) not in coverage]
    variants['multiple_window_contexts']=[cell for cell,v in sorted(coverage.items()) if len(v)>1]
    # Old whole-copy cells receive no transported-map assertion outside a new
    # certified window, even if an opening or transitive plaintext tie remains.
    variants['old_alignment_only']=[(b,t) for b,st in enumerate([54,57,60,50,52,54,56,58,60]) for t in range(st,st+34) if (b,t) not in coverage]
    maps=read(ROOT/'results/marathon109_1222_20261109/ISOTARGET_RESULT1222.json')['maps']
    overlap=[]
    for x,y in itertools.combinations(ww,2):
        if (x['i'],x['j'],x['offset'])!=(y['i'],y['j'],y['offset']):continue
        a=max(x['start'],y['start']);z=min(x['end'],y['end'])
        if a>=z:continue
        m={int(k):v for k,v in maps[x['clause']]['mapping'].items()};n={int(k):v for k,v in maps[y['clause']]['mapping'].items()}
        conflicts=[dict(glyph=g,outputs=[m[g],n[g]]) for g in sorted(m.keys()&n.keys()) if m[g]!=n[g]]
        overlap.append(dict(windows=[x['clause'],y['clause']],aligned_overlap=[a,z],map_context_conflicts=conflicts,no_map_extension_or_merge=True))
    write(G/'outputs/tie_provenance.json',edges)
    history=dict(window_edges=[dict(window=w['clause'],source=[w['i'],w['start'],w['end']],target=[w['j'],w['other_start'],w['other_end']])for w in ww],cell_edges=pin(G/'outputs/tie_provenance.json'),joint_source_classes=classes,within_body_recurrences=[c for c in classes if len({b for b,t in c})<len(c)],window_overlap_maps=overlap,semantics='Undirected equality closure; displayed lower-index-body direction is provenance, not a recovered historical authoring order. Chains are all paths in the serialized cell-edge graph.')
    write(G/'outputs/source_history.json',history)
    sk=dict(name='S3',utc=utc(),body_lengths=L,framing='Drop c0; body0..8; cell0 is original c1; LTR;1027cells',assumption='Literal plaintext equality at the18certified core751 coordinates is a model hypothesis. Ciphertext bijection alone does not prove it.',windows=ww,classes=classes,tie_counts=ranks,equality_rank=d.rank(),comparison=dict(S2=dict(opening=109,mask=17,copy=238,total=364),S2c=dict(opening=109,mask=17,copy=9,total=135)),variants={k:[list(c)for c in v]for k,v in variants.items()},joint_consistency=dict(status='CONSISTENT',minimal_conflict=None,dropped_windows=[],largest_consistent_subset=list(range(18)),inequalities='S1/S2 source contract contains equality only; no glyph-map equality is inferred across variant cells.'),history=pin(G/'outputs/source_history.json'),provenance=pin(G/'outputs/tie_provenance.json'),no_key_fit=True,no_new_resets=True)
    dump('SKELETON1225',sk)
    wrong=skeleton(True)[0].classes();rows=[]
    for i in range(200):
        if i%20==0:clock('stage1_plants')
        lang=('EN','FI')[i%2];pt,prov=source(lang,1262500000+i)
        vv=violations(pt,classes);bad=violations(pt,wrong);assert not vv and bad,(i,vv,bad)
        p=G/f'inputs/skeleton_{i}.json';write(p,dict(plaintext=pt,source=prov,language=lang,seed=1262500000+i));rows.append(dict(i=i,language=lang,packet=pin(p),violations=0,shifted_violations=len(bad)))
    dump('SKELETON_CONTROLS1225',dict(status='PASS',fresh_EN=100,fresh_FI=100,violations=0,shifted_failures=200,rows=rows,variant_cells_left_free=True))
    dump('STAGE1_1225',dict(utc=utc(),seconds=clock('stage1_done'),tie_counts=ranks,total=d.rank(),windows=18,source_classes=len(classes),variant_counts={k:len(v) for k,v in variants.items()},map_overlap_context_conflicts=sum(len(x['map_context_conflicts']) for x in overlap),controls=pin(R/'SKELETON_CONTROLS1225.json')))
    print('S3',ranks,'rank',d.rank(),'controls200/200',flush=True);checkpoint('stage1 SKELETON1225 actual coordinates and 200 controls');pushed('SKELETON1225')
if __name__=='__main__':main()
