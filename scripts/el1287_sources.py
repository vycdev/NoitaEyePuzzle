"""Reserve source-disjoint public narrative works for dev and fresh practice."""
from el1287_common import *
import html, urllib.request, urllib.parse
defs(ROOT/'scripts/rw1264_sources.py',{'norm','audit','fetch','available'},globals())
def run():
    clock('sources_before')
    subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True,timeout=90)
    a=audit();books=[];attempts=[]
    def remember(b):
        a['titles'].append(norm(b['title']));a['strings'].append(norm(b['id']))
        a['numeric']+=b.get('PG_aliases',[])
        books.append(b);print('RESERVED',b['id'],b['title'],flush=True)
    _,h=fetch('https://fi.wikisource.org/wiki/Luokka:Novellit','novellit.html')
    candidates=list(dict.fromkeys(html.unescape(urllib.parse.unquote(v[6:])).replace('_',' ') for v in re.findall(r'href="(/wiki/[^"#]+)"',h) if ':' not in urllib.parse.unquote(v[6:])))
    for title in sorted(v for v in candidates if v and v!='Etusivu'):
        if len(books)==4:break
        if not available(title,a):attempts.append(dict(title=title,error='PREVIOUS_TITLE'));continue
        try:
            u='https://fi.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_'))
            p,h=fetch(u,'WS_'+hashlib.sha256(title.encode()).hexdigest()[:12]+'.html')
            aliases=sorted(set(map(int,re.findall(r'gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)(\d+)',h))))
            assert not set(aliases)&set(a['numeric']),'PG_ALIAS_USED'
            links=sorted(set(html.unescape(v) for v in re.findall(r'href="([^"]+)"',h) if any(z in v for z in ('gutenberg.org','runeberg.org'))))
            assert all(norm(v) not in a['strings'] for v in links),'PROVIDER_ALIAS_USED'
            ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',h,re.S)]
            ps=[v for v in ps if len(v)>160 and len(v.split())>25]
            assert len(ps)>=10,'SHORT_OR_INDEX'
            s=unicodedata.normalize('NFKD',' '.join(ps).lower());s=''.join(c for c in s if not unicodedata.combining(c));assert len(re.sub('[^a-z]+',' ',s))>5000,'BODY_TOO_SHORT'
            counts=collections.Counter(re.findall('[a-zåäö]+',' '.join(ps).lower()));assert counts['ja']>=10 and counts['ja']>3*counts['och'],'FI_LANGUAGE'
            bp=G/'books'/f'fi{len(books)}.txt';bp.write_text('\n\n'.join(ps)+'\n')
            remember(dict(id='WS:fi:'+title.replace(' ','_'),title=title,language='fi',url=u,raw=pin(p),body=pin(bp),PG_aliases=aliases,provider_links=links,paragraphs=len(ps)))
        except Exception as e:attempts.append(dict(title=title,error=str(e)));print('SKIP_FI',title,str(e),flush=True)
    assert len(books)==4,'NEED_FOUR_FRESH_FI'
    for bid in range(74890,75200):
        if len(books)==8:break
        if bid in a['numeric']:continue
        try:
            u=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p,s=fetch(u,f'PG{bid}.txt')
            lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi,'NO_MARKERS'
            head=s[:lo.start()];assert re.search(r'^Language:\s*(.+)',head,re.M)[1].strip()=='English','NOT_EN'
            title=re.search(r'^Title:\s*(.+)',head,re.M)[1].strip();assert available(title,a),'TITLE_USED'
            assert not re.search('poem|magazine|journal|history|manual|science|guide|dictionary|report|essays|biograph|papers|how to|craft|vol\\.',title,re.I),'NOT_PROSE'
            mp,mh=fetch(f'https://www.gutenberg.org/ebooks/{bid}',f'PG{bid}_metadata.html')
            subs=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<a[^>]*href="/ebooks/subject/[^>]*>(.*?)</a>',mh,re.S)]
            assert any(re.search('fiction|stories',v,re.I) for v in subs),'NOT_NARRATIVE'
            bp=G/'books'/f'en{sum(b["language"]=="en" for b in books)}.txt';bp.write_text(s[lo.end():hi.start()])
            remember(dict(id='PG:'+str(bid),title=title,language='en',url=u,raw=pin(p),body=pin(bp),metadata=pin(mp),subjects=subs))
        except Exception as e:attempts.append(dict(id=bid,error=str(e)));print('SKIP_EN',bid,str(e),flush=True)
    assert len(books)==8,'NEED_FOUR_FRESH_EN'
    for lang in ('en','fi'):
        for i,b in enumerate(v for v in books if v['language']==lang):b.update(book_index=i,phase='dev' if i<2 else 'fresh')
    dump('SOURCES',dict(books=books,attempts=attempts,audit_revision=a['revision'],before_plants=True))
    for phase in ('dev','fresh'):dump('SOURCES_'+phase.upper(),dict(books=[b for b in books if b['phase']==phase]))
    dump('ALIAS_CHECK',dict(passed=True,revision=a['revision'],files=a['files'],audit=pin(G/'source_audit.json'),scope='Committed source/reservation/novelty metadata through current origin/main plus within-this-run titles and PG aliases; normalized title/provider/WS aliases, not author independence.'))
    clock('sources_checkpoint',works=[b['id'] for b in books],metadata_files=len(a['files']))
if __name__=='__main__':run()
