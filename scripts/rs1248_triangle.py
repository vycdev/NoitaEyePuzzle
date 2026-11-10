"""Optional stage5: source edits at the old triangle, no puzzle key inference."""
from rs1248_common import *
import ast
class DSU:
    def __init__(self,n):self.p=list(range(n))
    def find(self,a):
        while self.p[a]!=a:self.p[a]=self.p[self.p[a]];a=self.p[a]
        return a
    def union(self,a,b):
        a,b=self.find(a),self.find(b)
        if a!=b:self.p[max(a,b)]=min(a,b)
def load_function(path,names,ns):
    tree=ast.parse((ROOT/path).read_text());nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),path,'exec'),ns)
def run():
    clock('stage5_before')
    assert (R/'SUMMARY.json').exists(), 'STAGE4_MUST_FINISH_FIRST'
    paths=['results/coreskel3_1225_20261109/SKELETON1225.json','scripts/ef1247_measure.py','scripts/ef1247_closure.py']
    dump('TRIANGLE_SPEC',dict(inputs=[pin(ROOT/p) for p in paths],premises=[8,10,14],
      rule='Reuse1247 core1071 extraction and chart closure by AST-loading only their pure functions. Independent C0nd keys, keeping no doubles after every edit;100 paired source/key packets (50EN50FI). Start with1247 S3 equality projection and natural prose. Drop one premise from SOURCE equality graph; change a full remaining component, total1 or2 physical letters, preserving every other17 copies/openings/mask. Count strict triangle chart collisions and compare with Eye. Source edits are uniform different-letter changes, not a fitted natural-language error law.',
      cheapest='Price a single premise release by minimum physical edit size preserving all other source equalities, then by independent equality rank lost. Zero chart collisions after a drop is a necessary consistency check, never a complete-key witness.'))
    ns=dict(N=N,DSU=DSU,collections=collections,itertools=itertools,math=math,
            POLICIES={'core1071':dict(margin=4,min_length=24,conflict='longest')})
    load_function('scripts/ef1247_measure.py',{'extract'},ns)
    load_function('scripts/ef1247_closure.py',{'closure'},ns)
    extract,closure=ns['extract'],ns['closure']
    sk=read(ROOT/paths[0]);windows=[dict(id=w['clause'],i=w['i'],s=w['start'],j=w['j'],t=w['other_start'],n=w['length']) for w in sk['windows']]
    offsets=np.cumsum([0]+L).tolist();ct=eye();triangle=[w for w in windows if w['id'] in (8,10,14)]
    assert len(triangle)==3
    def pos(b,t):return offsets[b]+t
    def pairs(w):return [(pos(w['i'],w['s']+k),pos(w['j'],w['t']+k)) for k in range(w['n'])]
    def graph(drop=None):
        d=DSU(sum(L))
        for i,j,n in TREE:
            for t in range(n):d.union(pos(i,t),pos(j,t))
        for t in range(49):
            if ct[0][t]==ct[1][t]:d.union(pos(0,t),pos(1,t))
        for w in windows:
            if w['id']!=drop:
                for p,q in pairs(w):d.union(p,q)
        return d
    full=graph();rank=sum(L)-len({full.find(x) for x in range(sum(L))});assert rank==378
    eye_maps,_=extract(ct,triangle,'core1071');eye_cl=closure(eye_maps)
    designs=[]
    for w in triangle:
        d=graph(w['id']);groups=collections.defaultdict(list)
        for x in range(sum(L)):groups[d.find(x)].append(x)
        lost=[(p,q) for p,q in pairs(w) if d.find(p)!=d.find(q)]
        eligible={d.find(x) for pair in lost for x in pair}
        components=[groups[x] for x in sorted(eligible)]
        r=sum(L)-len(groups)
        m,_=extract(ct,[v for v in triangle if v['id']!=w['id']],'core1071')
        designs.append(dict(premise=w['id'],window=w,rank_lost=rank-r,minimum_physical_edit=min(map(len,components)) if components else None,
            components=components,lost_pairs=lost,eye_closure_after_drop=closure(m)))
    rows=[]
    for i in range(100):
        lang='en' if i%2==0 else 'fi';raw,_=source(lang,1248500000+i);flat=sum(raw,[])
        baseline=[flat[full.find(x)] for x in range(sum(L))]
        text=[baseline[offsets[b]:offsets[b+1]] for b in range(9)]
        deck,us=key('C0nd',1248600000+i);out=encode(text,deck,us)
        maps,_=extract(out,triangle,'core1071');cl=closure(maps);assert cl['row_collisions']==0
        rows.append(dict(index=i,lang=lang,premise=None,edits=0,collisions=0))
        for design in designs:
            comp=design['components'];singles=[x for x in comp if len(x)==1];twos=[x for x in comp if len(x)==2]
            for count in (1,2):
                options=singles if count==1 else twos+[a+b for a,b in itertools.combinations(singles,2)]
                if not options:continue
                rng=random.Random(1248700000+i*1000+design['premise']*10+count)
                for attempt in range(1000):
                    chosen=rng.choice(options);mut=baseline[:]
                    # Each kept component stays a source equality class.
                    kept=graph(design['premise']);cs=collections.defaultdict(list)
                    for x in chosen:cs[kept.find(x)].append(x)
                    for indices in cs.values():
                        old=baseline[indices[0]];new=rng.randrange(A-1);new+=new>=old
                        for x in indices:mut[x]=new
                    if any(mut[p]!=mut[q] for p,q in design['lost_pairs']):break
                else:raise RuntimeError('COULD_NOT_MAKE_DECLARED_PREMISE_EDIT')
                assert sum(a!=b for a,b in zip(mut,baseline))==count
                for w in windows:
                    if w['id']!=design['premise']:assert all(mut[p]==mut[q] for p,q in pairs(w))
                changed=[mut[offsets[b]:offsets[b+1]] for b in range(9)]
                out=encode(changed,deck,us);maps,_=extract(out,triangle,'core1071');cl=closure(maps)
                if i in (0,1,98,99):assert out==physical(changed,deck,us)
                rows.append(dict(index=i,lang=lang,premise=design['premise'],edits=count,collisions=cl['row_collisions'],changed_positions=chosen,
                                 changed_source_pairs=sum(mut[p]!=mut[q] for p,q in pairs(design['window']))))
        if i%20==19:clock('stage5_controls_progress',completed_source_key_packets=i+1)
    write(G/'triangle_rows.json',rows);summary=[]
    for design in designs:
        for count in (1,2):
            vals=[r['collisions'] for r in rows if r['premise']==design['premise'] and r['edits']==count]
            summary.append(dict(premise=design['premise'],edits=count,n=len(vals),with_collision=sum(v>0 for v in vals),
                     central95=np.quantile(vals,[.025,.975],method='inverted_cdf').tolist() if vals else None,
                     at_least_eye=sum(v>=eye_cl['row_collisions'] for v in vals),reason_if_unavailable=None if vals else 'No kept source component(s) of total requested physical edit size.'))
    ranking=sorted(designs,key=lambda z:(z['minimum_physical_edit'] if z['minimum_physical_edit'] is not None else 10000,z['rank_lost'],z['premise']))
    dump('TRIANGLE',dict(eye=eye_cl,designs=designs,controls=summary,baseline_packets=100,total_encoded_packets=len(rows),
         cheapest_by_declared_price=[x['premise'] for x in ranking],
         qualification='Matched synthetic perturbation rates are descriptive; edit locations and source classes are conditional on S3. A release that preserves chart injectivity is necessary only and does not certify an Eye plaintext or key. All ties in minimum edit/rank price must be reported.'))
    clock('stage5_complete',encoded_packets=len(rows))
if __name__=='__main__':run()
