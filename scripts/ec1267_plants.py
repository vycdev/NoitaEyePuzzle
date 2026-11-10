"""Fresh public-script prose projected to the declared copy source hypothesis."""
from ec1267_model import *
import urllib.request

BOOKS={'en':(24761,'The Rivals: A Comedy','Richard Brinsley Sheridan'),
       'fi':(72711,'Laivan kannella','Pasi Jääskeläinen')}
def sources():
    rows=[]
    for lang,(pg,title,author) in BOOKS.items():
        p=G/f'{lang}.raw.txt';url=f'https://www.gutenberg.org/cache/epub/{pg}/pg{pg}.txt'
        if not p.exists():
            with urllib.request.urlopen(url,timeout=45) as f:p.write_bytes(f.read())
        s=p.read_text(encoding='utf-8-sig');a=s.find('*** START OF');b=s.find('*** END OF')
        assert a>=0 and b>a
        s=s[s.find('\n',a)+1:b];s=unicodedata.normalize('NFKD',s.lower());s=''.join(c for c in s if not unicodedata.combining(c));s=re.sub('[^a-z]+',' ',s)
        (G/f'{lang}.normalized.txt').write_text(s)
        rows.append(dict(language=lang,gutenberg_id=pg,title=title,author=author,url=url,raw=pin(p),normalized=pin(G/f'{lang}.normalized.txt'),scope='Fresh downloads for this task, not an assertion that the work never appeared in repository history. A27 projection is synthetic, not unedited natural prose.'))
    dump('SOURCES',dict(books=rows))
class Union:
    def __init__(self,n):self.p=list(range(n))
    def find(self,x):
        while self.p[x]!=x:self.p[x]=self.p[self.p[x]];x=self.p[x]
        return x
    def join(self,a,b):
        a,b=self.find(a),self.find(b)
        if a!=b:self.p[max(a,b)]=min(a,b)
def source(ws,base,lang,seed):
    rng=random.Random(seed);s=(G/f'{lang}.normalized.txt').read_text();corpus=[26 if c==' ' else ord(c)-97 for c in s]
    raw=[];offsets=[]
    for nn in L:
        p=rng.randrange(len(corpus)-nn);offsets.append(p);raw.extend(corpus[p:p+nn])
    u=Union(sum(L))
    for a,b in base:u.join(OFF[a[0]]+a[1],OFF[b[0]]+b[1])
    for w in ws:
        for k in range(w['n']):u.join(OFF[w['i']]+w['s']+k,OFF[w['j']]+w['t']+k)
    flat=[raw[u.find(p)] for p in range(sum(L))]
    return [flat[o:o+nn] for o,nn in zip(OFF,L)],offsets
def key(seed):
    rng=random.Random(seed);deck=rng.sample(range(N),N);moves=[];attempts=[]
    for a in range(27):
        tries=0
        while True:
            tries+=1;u=rng.sample(range(N),N)
            if all(u[3*b]!=3*a for b in range(27)):break
        moves.append(u);attempts.append(tries)
    return deck,moves,attempts
def encode(text,deck,moves):
    ct=[]
    for row in text:
        d=deck[:];out=[]
        for a in row:out.append(d[3*a]);d=[d[x] for x in moves[a]]
        ct.append(out)
    assert all(x!=y for row in ct for x,y in zip(row,row[1:]))
    return ct
def physical(text,deck,moves):
    inverses=[]
    for u in moves:
        v=[0]*N
        for a,b in enumerate(u):v[b]=a
        inverses.append(v)
    ct=[]
    for row in text:
        loc=[deck.index(g) for g in range(N)];out=[]
        for a in row:out.append(loc.index(3*a));loc=[inverses[a][x] for x in loc]
        ct.append(out)
    return ct
def eligible(ws,base,shared=False):
    cover=collections.Counter((w[a],w[b]+k) for w in ws for a,b in (('i','s'),('j','t')) for k in range(w['n']))
    # Controls mutate individual letters without violating the frozen background.
    fixed={tuple(c) for ab in base for c in ab}
    return sorted(c for c,n in cover.items() if c not in fixed and (not shared or n>=2))
def mutate(text,cells,seed):
    rng=random.Random(seed);out=[r[:] for r in text]
    for b,t in cells:
        v=rng.randrange(26);v+=v>=out[b][t];out[b][t]=v
    return out

def controls():
    clock('stage1_controls_before');sources();ws,contract=geometry();tiny=[]
    # Explicit tiny known-answer contracts: 0, 1, 1, 2, 2, 3 edits.
    # Each independent contradictory block is a length-two copy with one
    # repeated source glyph facing distinct images. Blocks use separate bodies.
    for case,blocks in enumerate((0,1,1,2,2,3)):
        if blocks==0:ct=[[0,1],[0,1]];ww=[dict(id=0,i=0,s=0,j=1,t=0,n=2)]
        else:
            ct=[];ww=[]
            for k in range(blocks):
                ct.extend([[0,1],[2,2]] if case in (2,4) and k==0 else [[0,0],[1,2]]);ww.append(dict(id=k,i=2*k,s=0,j=2*k+1,t=0,n=2))
        # Avoid reset-state identity making the first observed arrow itself
        # impossible; prefix every copied block by an unconstrained character.
        ct=[[3]+row for row in ct]
        for w in ww:w['s']=w['t']=1
        inst=Instance(ct,ww,[],n=4);truth=[]
        for count in range(blocks+1):
            truth=[list(e) for e in itertools.combinations(inst.cells,count) if independent(ct,ww,[],e,n=4)['survives']]
            if truth:break
        assert count==blocks
        got=inst.solve(cap=60,enumerate_cap=5000,known_upper=blocks)
        assert got['status']=='EXACT' and got['enumeration']=='COMPLETE' and got['minimum']==blocks
        assert sorted(got['optimal_sets'])==sorted(truth)
        # Exhaust all subsets, independently replay every emitted support.
        for core in got['cut_supports']:assert inst.oracle(only=set(core))['cores']
        tiny.append(dict(case=case,known_minimum=blocks,optima=len(truth),all_optima_match_bruteforce=True))
    dump('TINY_CONTROLS',dict(rows=tiny,all_passed=True));clock('stage1_tiny_complete',rows=tiny)
    rows=[]
    for case in range(10):
        tag='S3' if case%2==0 else 'U';lang='en' if case%4<2 else 'fi';ww=ws[:18 if tag=='S3' else 29];base=contract[tag]['background'];seed=1267100000+case
        text,offsets=source(ww,base,lang,seed);deck,moves,attempts=key(seed+100000)
        ct=encode(text,deck,moves);assert ct==physical(text,deck,moves)
        inst=Instance(ct,ww,base);fit=inst.solve(cap=60,known_upper=0)
        assert fit['minimum']==0 and fit['enumeration']=='COMPLETE'
        count=1+case%4;cells=random.Random(seed+200000).sample(eligible(ww,base,shared=True),count)
        mut=mutate(text,cells,seed+300000);mct=encode(mut,deck,moves);assert mct==physical(mut,deck,moves)
        mi=Instance(mct,ww,base);assert mi.oracle(cells)['close'] and independent(mct,ww,base,cells)['survives']
        mf=mi.solve(cap=90,enumerate_cap=1,known_upper=count)
        assert mf['status']=='EXACT' and mf['minimum']<=count
        # Optimum is a necessary-contract repair of the physical plant. A lower
        # count can leave actual differences undetected; it is not text recovery.
        assert mf['minimum']==count,'THIS_CONTROL_REQUIRES_PLANTED_OPTIMUM_WITNESS'
        rows.append(dict(case=case,tag=tag,language=lang,seed=seed,source_offsets=offsets,row_attempts=attempts,literal_minimum=0,planted_shared_edits=cells,planted_count=count,minimum=mf['minimum'],selected_optimum=mf['optimal_sets'][0],plant_repair_survives=True,planted_set_is_optimum=True,physical_replay_characters=2054))
        dump('PLANT_CONTROLS',dict(rows=rows,complete=False));clock('stage1_plant_checkpoint',case=case,minimum=mf['minimum'])
    dump('PLANT_CONTROLS',dict(rows=rows,complete=True,all_passed=True,exact_copy_plants=10,shared_edit_plants=10,physical_replay_characters=20540))
    clock('stage1_controls_complete',exact=10,shared=10)
if __name__=='__main__':controls()
