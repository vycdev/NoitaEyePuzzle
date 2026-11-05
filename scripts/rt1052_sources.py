"""1040 natural-fork source definitions relocated to task-owned generated paths."""
from rt1052_common import *
import ast,collections,urllib.request,unicodedata
def target_lcp(i,j):
    if i<3 and j<3:return 24
    if i>=6 and j>=6:return 20
    if i in [4,6,7,8]and j in [4,6,7,8]:return 9
    if i>=3 and j>=3:return 5
    return 2
def lcp(a,b):
    for i,(x,y)in enumerate(zip(a,b)):
        if x!=y:return i
    return min(len(a),len(b))
def normalize(s,a):
    return re.sub(r'\s+',' ',''.join(c for c in unicodedata.normalize('NFC',s.lower())if c in ABC[a]or c.isspace())).strip()
def builder():
    names={'pool','groups','branches','triple_options','choose_text'}
    tree=ast.parse((ROOT/'scripts/gp1040_plants.py').read_text());nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in names]
    ns=dict(globals());exec(compile(ast.Module(body=nodes,type_ignores=[]),'1040_public_source_builder','exec'),ns)
    return ns
def fetch(bid,a):
    p=G/f'books/pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
    if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=30).read())
    raw=p.read_text(encoding='utf-8-sig');lang=re.search(r'(?m)^Language:\s*(.*)',raw)
    assert lang and('English'if a==27 else'Finnish')in lang[1],('wrong language',bid)
    lo=re.search(r'\*\*\* START OF .*?\*\*\*',raw);hi=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert lo and hi
    body=raw[lo.end():hi.start()];norm=normalize(body,a);assert len(norm)>20000
    np=G/f'books/A{a}_{bid}.txt';np.write_text(norm);starts=[0]+[m.end()for m in re.finditer(r'[.!?;:,](?:["”’\x27)\]]*)\s+|\n\s*\n',body)]
    segments=[]
    for off in starts:
        s=normalize(body[off:off+1800],a)
        if len(s)>=160:segments.append(dict(offset=off,text=s[:400]))
    sp=G/f'books/segments_{bid}.json';write(sp,segments)
    title=re.search(r'(?m)^Title:\s*(.*)',raw)
    return dict(book=bid,A=a,role='natural_fork_pool',title=title[1]if title else'',url=url,characters=len(norm),raw=pin(p),normalized=pin(np),segments=pin(sp),raw_sha256=sha(p),normalized_sha256=sha(np),collapsed_sha256=hashlib.sha256(norm.replace(' ','').encode()).hexdigest(),used=False)
def prepare():
    clock('source_prepare');res=read(R/'RESERVATIONS1052.json');old=read(G/'freshness_INITIAL.json');hashes=set(old['hashes']);selected=[];rejected=[]
    for a in [27,30]:
        for b in [b for b in res['books']if b['A']==a]:
            try:
                book=fetch(b['book'],a)
                assert not ({book['raw_sha256'],book['normalized_sha256'],book['collapsed_sha256']}&hashes),'source hash reused'
            except(OSError,UnicodeError,AssertionError)as e:
                rejected.append(dict(book=b['book'],A=a,error=str(e)));continue
            selected.append(book);print('source',a,book['book'],book['title'],flush=True)
            if sum(b['A']==a for b in selected)==4:break
        assert sum(b['A']==a for b in selected)==4
    pool=builder()['pool'];quality={str(a):len(pool([b for b in selected if b['A']==a],a))for a in [27,30]}
    res.update(status='SOURCES_SELECTED_BEFORE_PLANTS',books=selected,candidate_ids=res['reserved_ids'],reserved_ids=res['reserved_ids'],used_ids=[],plant_count=0,source_rejects=rejected,quality_clause_starts=quality,book_selection='first4perlanguage passing public language/length/hash checks; no planted source draw or outcome used')
    write(R/'RESERVATIONS1052.json',res);clock('sources_prepared',quality=quality)
if __name__=='__main__':prepare()
