"""Fresh public prose fields and independent framing checks for step970."""
from sact970_model import *
import re
import unicodedata
import urllib.request

BOOKS=[158,1998,1023]
TOPO=(list(range(9)),2,[(list(range(3)),24,[0,1,2]),
      (list(range(3,9)),5,[3,5,([4,6,7,8],9,[4,([6,7,8],20,[6,7,8])])])])
META=read(ROOT/'results/kp_redteam_965_20261103/generated/inputs/pilot0.json')
FORM={k:META[k] for k in ('tree','passages')}
OFF=[sum(L[:i]) for i in range(9)]
CACHE={}

def fetch():
    rows=[]
    historical=[ROOT/'results/joint_passages_v2_20261102/BOOKS.json',
       ROOT/'results/arc_tied_actions_20261102/BOOKS.json',
       ROOT/'results/joint_longrun_962_20261103/BOOKS.json']
    excluded={35,62,145,161,209}
    for p in historical:
        obj=read(p);rs=obj if isinstance(obj,list) else obj.get('rows',obj.get('selected',[]))
        excluded.update(r['book'] for r in rs)
    # 948 and 935 declare identical four-book lists in their pinned builders.
    excluded.update([1232,1250,2814,408])
    assert not set(BOOKS)&excluded
    for bid in BOOKS:
        path=G/'books'/f'pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
        if not path.exists():
            with urllib.request.urlopen(url,timeout=60) as response:path.write_bytes(response.read())
        raw=path.read_text(encoding='utf-8-sig')
        match=re.search(r'\*\*\* START OF .*?\*\*\*(.*)\*\*\* END OF',raw,re.S)
        assert match,'public text markers'
        text=unicodedata.normalize('NFKD',match.group(1)).encode('ascii','ignore').decode().lower()
        text=re.sub('[^a-z]+',' ',text).strip()
        (G/'books'/f'text{bid}.txt').write_text(text)
        rows.append(dict(book=bid,url=url,raw=pin(path),normalized=pin(G/'books'/f'text{bid}.txt'),characters=len(text)))
    write(D/'BOOKS.json',dict(rows=rows,excluded_ids=sorted(excluded),
       disjoint_steps=[931,935,948,962,965],
       references=[pin(p) for p in historical]+[pin(ROOT/'scripts/jlp948_source.py')]))

def groups(context=False):
    parent=list(range(sum(L)))
    def root(i):
        while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
        return i
    def join(i,j):
        i,j=root(i),root(j);parent[max(i,j)]=min(i,j)
    for i,j,f in FORM['tree']:
        for t in range(f):join(OFF[i]+t,OFF[j]+t)
    for h in FORM['passages']:
        for t in range(-3 if context else 0,h['length']):
            join(OFF[h['i']]+h['start']+t,OFF[h['j']]+h['other_start']+t)
    out={}
    for q in range(sum(L)):out.setdefault(root(q),[]).append(q)
    return list(out.values())

def choose(bid,n,trailing,rng,exclude):
    if bid not in CACHE:CACHE[bid]=(G/'books'/f'text{bid}.txt').read_text()
    text=CACHE[bid];cachekey=(bid,n,trailing)
    if cachekey not in CACHE:
        starts=[]
        for m in re.finditer(r'(?<!\S)\S',text):
            q=m.start();end=q+n
            if end>=len(text):continue
            if (text[end-1]==' ') if trailing else (text[end-1]!=' ' and text[end]==' '):starts.append(q)
        CACHE[cachekey]=starts
    starts=[q for q in CACHE[cachekey] if ABC.index(text[q]) not in exclude]
    assert starts,(bid,n,trailing,exclude)
    q=rng.choice(starts)
    return text[q:q+n],dict(book=bid,offset=q,length=n,trailing_space=trailing)

def prose(bid,seed):
    rng=random.Random(seed)
    for attempt in range(100):
        text=['']*9;windows=[]
        def grow(node,start,exclude=()):
            if isinstance(node,int):ids=[node];end=L[node];children=[];trailing=False
            else:ids,end,children=node;trailing=True
            segment,window=choose(bid,end-start,trailing,rng,exclude)
            for b in ids:text[b]+=segment;windows.append(dict(body=b,target_start=start,**window))
            initials=[]
            for child in children:initials.append(grow(child,end,initials))
            return ABC.index(segment[0])
        grow(TOPO,0)
        flat=[ABC.index(c) for s in text for c in s];original=flat[:]
        for group in groups(True):
            for q in group:flat[q]=original[min(group)]
        pt=[flat[o:o+n] for o,n in zip(OFF,L)]
        if any(pt[i][:f]!=pt[j][:f] or pt[i][f]==pt[j][f] for i,j,f in FORM['tree']):continue
        return dict(pt=pt,base=[[ABC.index(c) for c in s] for s in text],windows=windows,
                    book=bid,seed=seed,attempts=attempt+1,source_note='Word-aligned prose segments with copied passage and preceding-three-letter fields; seams can be broken.')
    raise RuntimeError('100 source draws fail fork geometry')

def geometry(p,pt):
    relations=[]
    for h in FORM['passages']:
        x=p['cipher'][h['i']][h['start']:h['end']]
        y=p['cipher'][h['j']][h['other_start']:h['other_end']]
        relations.append(all((x[a]==x[b])==(y[a]==y[b]) for a in range(len(x)) for b in range(a)))
        assert pt[h['i']][h['start']-3:h['end']]==pt[h['j']][h['other_start']-3:h['other_end']]
    forks=[]
    for i,j,f in FORM['tree']:
        a,b=p['cipher'][i],p['cipher'][j]
        forks.append(a[:f]==b[:f] and a[f]!=b[f])
        assert pt[i][:f]==pt[j][:f] and pt[i][f]!=pt[j][f]
    assert sum(relations)==18 and sum(forks)==36
    return dict(passages_passed=18,forks_passed=36,characters=sum(map(len,pt)))

def make(ident,family,bid,seed,kernel=False):
    src=prose(bid,seed);key,params=make_key(family,seed+970000000000,kernel)
    legal(key)
    if not kernel:family_legal(family,key)
    p=dict(id=ident,N=83,A=27,K=3,family=family,cipher=encrypt(key,src['pt']),**FORM)
    audit=geometry(p,src['pt']);assert decode(key,p['cipher'])==src['pt']
    answer=dict(key=key,parameters=params,source=src,framing=audit,seed=seed,kernel=kernel)
    write(G/'inputs'/f'{ident}.json',p);write(G/'answers'/f'{ident}.json',answer)
    return p,answer

def pilot_inputs():
    receipts=[]
    for family,name in enumerate(NAMES):
        for i in range(2):
            ident=f'P_{name}_{i}';p,a=make(ident,family,BOOKS[i],970101000+100*family+i)
            path=G/'inputs'/f'{ident}.txt';native_input(path,p,a['source']['pt'],family,180,970201000+100*family+i)
            receipts.append(dict(tag=ident,kind='plant',family=family,input=pin(path),packet=pin(G/'inputs'/f'{ident}.json'),answer=pin(G/'answers'/f'{ident}.json'),**a['framing']))
        # Nulls use natural prose with the same copied-field geometry. A wrong
        # plaintext is paired with plant0; kernel has its own legal random actions.
        wrong=prose(BOOKS[2],970151000+family)
        plant=read(G/'inputs'/f'P_{name}_0.json')
        ident=f'W_{name}';path=G/'inputs'/f'{ident}.txt'
        native_input(path,plant,wrong['pt'],family,30,970251000+family)
        write(G/'answers'/f'{ident}.json',dict(source=wrong))
        receipts.append(dict(tag=ident,kind='wrong',family=family,input=pin(path),packet=pin(G/'inputs'/f'P_{name}_0.json'),answer=pin(G/'answers'/f'{ident}.json')))
        ident=f'N_{name}';p,a=make(ident,family,BOOKS[2],970171000+family,True)
        path=G/'inputs'/f'{ident}.txt';native_input(path,p,a['source']['pt'],family,30,970271000+family)
        receipts.append(dict(tag=ident,kind='kernel',family=family,input=pin(path),packet=pin(G/'inputs'/f'{ident}.json'),answer=pin(G/'answers'/f'{ident}.json'),**a['framing']))
    write(D/'PILOT_INPUTS.json',receipts)
    return receipts
