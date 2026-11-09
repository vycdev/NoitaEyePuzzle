"""Exact-token public reservation audit and public narrative source selection."""
from m111_1233_common import *
import urllib.request
NAME=re.compile(r'(?:^|_)RESERVATIONS(?:V\d+)?(?=\d|_|\.|$)',re.I)
def fetch(url,path):
    if not path.exists():path.write_bytes(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'NoitaPuzzle1233 public text research'}),timeout=20).read())
    return path.read_bytes().decode('utf-8-sig')
def audit():
    head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    names=subprocess.check_output(['git','ls-tree','-r','--name-only',head],text=True).splitlines()
    ids=set();titles=set();meta=[]
    def walk(x,key=''):
        if isinstance(x,dict):
            for a,b in x.items():walk(b,a)
        elif isinstance(x,list):
            for b in x:walk(b,key)
        elif type(x)==int and 0<x<100000:
            # Conservative numeric union also reserves numbers in administrative
            # fields. Membership is exact integer equality, never substring.
            ids.add('PG:'+str(x))
        elif isinstance(x,str):
            if 'title' in key.lower():titles.add(norm(x))
            for m in re.finditer(r'(?<![A-Za-z0-9])(?:PG[: ]?|gutenberg[^\s]*/(?:epub/|ebooks/)?)(\d{1,6})(?!\d)',x,re.I):ids.add('PG:'+str(int(m[1])))
            for m in re.finditer(r'(?<![A-Za-z0-9])RB:([A-Za-z0-9_./-]+)',x):ids.add('RB:'+m[1].rstrip('./'))
            if re.fullmatch(r'\d{1,5}',x) and any(z in key.lower() for z in ('book','id','source')):ids.add('PG:'+str(int(x)))
    for p in names:
        bn=Path(p).name
        if not NAME.search(bn):continue
        step=re.search(r'RESERVATIONS(?:V\d+)?(?:_[A-Z]+)?(\d{4})',bn,re.I)
        if step and int(step[1])>1232:continue
        raw=gitbytes(head,p)
        try:walk(json.loads(raw))
        except (json.JSONDecodeError,UnicodeDecodeError):
            walk(raw.decode('utf-8'))
        meta.append(dict(path=p,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
    out=dict(through_commit=head,filename_rule=NAME.pattern,numeric_policy='Conservative all positive integers <100000, exact equality; explicit PG and RB tokens and normalized title equality.',ids=sorted(ids),titles=sorted(titles),metadata=meta)
    write(G/'reservation_audit.json',out);dump('RESERVATION_AUDIT1233',dict(through_commit=head,files=len(meta),reserved_ids=len(ids),normalized_titles=len(titles),audit=pin(G/'reservation_audit.json'),metadata=meta))
    return ids,titles
def main():
    setup();clock('stage0');disk('stage0');ids,titles=audit()
    inherited=read(ROOT/'results/relabeljoin_1224_20261109/PINS1224.json')
    paths=[('02816852c','results/coreskel3_1225_20261109/SKELETON1225.json'),('55d68d544','scripts/s3c1230_base_root.py'),('55d68d544','scripts/s3c1230_root.py'),('55d68d544','scripts/s3c1230_fault_verify.py'),('HEAD','results/marathon108_1216_20261109/ADMISSION_FREEZE1216.json'),('HEAD','scripts/m110_1228_stage2.py'),('HEAD','scripts/m74g_1014_v3.py'),('HEAD','scripts/fs1076_readability.py')]
    pins=[]
    for rev,p in paths:
        dest=G/'pins'/Path(p).name;dest.write_bytes(gitbytes(rev,p));pins.append(dict(commit=rev,source=p,**pin(dest)))
    dump('PINS1233',dict(utc=utc(),pins=pins,S3_commit='02816852c',root_checker_commit='55d68d544',Eye_metadata_only=inherited['Eye_metadata_only'],parents_metadata_only=inherited['parents_metadata_only'],Eye_parent_bytes=0,free_bytes=disk('pins')))
    books=[];attempts=[]
    # First unreserved IDs in a public English range; language/title validated.
    en=[i for i in range(74020,77000) if 'PG:'+str(i) not in ids]
    cat=fetch('https://runeberg.org/katalog.html',G/'books/catalog.html')
    fi=[]
    for row in re.findall(r'<tr\b.*?</tr>',cat,re.S):
        if 'alt="fi"' not in row or 'alt="Book"' not in row:continue
        m=re.search(r'<a href="/([^".]+?)/">([^<]+)</a>',row)
        if m and 'RB:'+m[1] not in ids and norm(m[2]) not in titles:fi.append((m[1],html.unescape(m[2])))
    write(G/'fi_candidates.json',fi)
    # Catalogue narrative terms disallow religious, reference and annual sources.
    narrative=re.compile(r'kertom|novell|romaan|muistel|tarin|lastuj|kuvauk|satu|satuj|elämä|matka|folk|roman',re.I)
    candidates=[('EN','PG:'+str(i),'') for i in en]+[('FI','RB:'+bid,title) for bid,title in fi if narrative.search(title)]
    for lang,bid,title_hint in candidates:
        if sum(b['language']==lang for b in books)>=2:continue
        if clock('source_candidate')>1100:break
        stem=bid.replace(':','_').replace('/','_');raw=G/'books'/(stem+'.raw.txt');body=G/'books'/(stem+'.body.txt')
        try:
            if bid.startswith('PG:'):
                n=int(bid[3:]);url=f'https://www.gutenberg.org/cache/epub/{n}/pg{n}.txt';s=fetch(url,raw)
                a=re.search(r'\*\*\* START OF .*?\*\*\*',s);z=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert a and z
                h=s[:a.start()];assert re.search(r'^Language:\s*(.+)',h,re.M)[1].strip()==lang.replace('EN','English').replace('FI','Finnish')
                title=re.search(r'^Title:\s*(.+)',h,re.M)[1].strip();text=s[a.end():z.start()]
            else:
                url='https://runeberg.org/'+bid[3:]+'/';idx=fetch(url,G/'books'/(stem+'.index.html'));assert 'lang="fi"' in idx
                title=html.unescape(re.search('<title>(.*?)</title>',idx,re.S)[1]);s=fetch('https://runeberg.org/download.pl?mode=ocrtext&work='+bid[3:],raw);assert '<html' not in s[:500].lower();text=html.unescape(re.sub('<[^>]+>',' ',s))
            assert norm(title) not in titles and all(norm(title)!=norm(b['title']) for b in books)
            tok=collections.Counter(re.findall('[a-zåäö]+',text.lower()));counts={k:tok[k] for k in ('ja','että','oli','hän','och','det','the','and')}
            assert len(text)>20000
            assert (counts['ja']>=20 and counts['että']>=3 and counts['oli']+counts['hän']>=20 and counts['ja']>4*(counts['och']+1)) if lang=='FI' else counts['the']>30 and counts['and']>30
            body.write_text(text);books.append(dict(book=bid,title=title,language=lang,url=url,narrative_title_evidence=title_hint,raw=pin(raw),body=pin(body),content_counts=counts));print(lang,bid,title,counts,flush=True)
        except Exception as e:attempts.append(dict(book=bid,title=title_hint,error=repr(e)))
        if len(books)==4:break
    assert sum(b['language']=='EN' for b in books)==2
    if sum(b['language']=='FI' for b in books)!=2:books=[b for b in books if b['language']=='EN']
    dump('SOURCES1233',dict(utc=utc(),books=books,attempts=attempts,Finnish_candidates=fi,Finnish_scope='Narrative title plus Finnish token test, not Swedish; English-only if fewer than two qualify.'))
    dump('RESERVATIONS1233',dict(utc=utc(),through_commit=read(R/'RESERVATION_AUDIT1233.json')['through_commit'],books=books,seeds=[1233000000000,1233009999999],before_any_plant=True,audit=pin(R/'RESERVATION_AUDIT1233.json'),no_substring_matching=True))
    dump('STAGE0_1233',dict(utc=utc(),seconds=clock('stage0_complete'),Eye_parent_bytes=0,books=len(books),free_bytes=disk('stage0_complete')))
    checkpoint('stage0 exact reservations public sources and pins')
if __name__=='__main__':main()
