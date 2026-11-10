"""Reserve disjoint public narrative works before practice generation."""
from tq1283_common import *
import urllib.request, urllib.parse
ns=dict(globals());defs(ROOT/'scripts/rw1264_sources.py',{'norm','audit','fetch','available'},ns)
norm,audit,fetch,available=[ns[k] for k in ('norm','audit','fetch','available')]
def run():
    clock('stage0_sources_before');subprocess.run(['git','fetch','origin','main'],check=True,timeout=90)
    prior=audit();books=[];attempts=[]
    _,page=fetch('https://fi.wikisource.org/wiki/Luokka:Novellit','fi_category.html')
    candidates=list(dict.fromkeys(html.unescape(urllib.parse.unquote(v[6:])).replace('_',' ') for v in re.findall(r'href="(/wiki/[^"#]+)"',page) if ':' not in urllib.parse.unquote(v[6:])))
    for title in candidates:
        if len(books)==5:break
        if not available(title,prior) or title=='Etusivu':continue
        try:
            u='https://fi.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_'));p,h=fetch(u,'WS_'+hashlib.sha256(title.encode()).hexdigest()[:12]+'.html')
            aliases=sorted(set(map(int,re.findall(r'gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)(\d+)',h))))
            assert not set(aliases)&set(prior['numeric']),'PG_ALIAS_USED'
            links=sorted(set(html.unescape(v) for v in re.findall(r'href="([^"]+)"',h) if any(z in v for z in ('gutenberg.org','runeberg.org'))))
            assert all(norm(v) not in prior['strings'] for v in links),'PROVIDER_ALIAS_USED'
            ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',h,re.S)]
            ps=[v for v in ps if len(v)>160 and len(v.split())>25];body='\n\n'.join(ps)
            assert len(normalize(body))>=12000,'SHORT_OR_INDEX'
            counts=collections.Counter(re.findall('[a-zåäö]+',body.lower()));assert counts['ja']>=10 and counts['ja']>3*counts['och'],'NOT_FI'
            bp=G/'books'/f'fi{len(books)}.txt';bp.write_text(body+'\n')
            books.append(dict(id='WS:fi:'+title.replace(' ','_'),title=title,language='fi',url=u,raw=pin(p),body=pin(bp),PG_aliases=aliases,provider_links=links))
            print('RESERVED',books[-1]['id'],len(body),flush=True)
        except Exception as e:attempts.append(dict(id=title,error=str(e)))
    assert len(books)==5,'FIVE_FRESH_FI_WORKS_NEEDED'
    for bid in range(74500,75200):
        if len(books)==10:break
        if bid in prior['numeric']:continue
        try:
            u=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p,s=fetch(u,f'PG{bid}.txt')
            lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi,'NO_MARKERS'
            head=s[:lo.start()];assert re.search(r'^Language:\s*(.+)',head,re.M)[1].strip()=='English','NOT_EN'
            title=re.search(r'^Title:\s*(.+)',head,re.M)[1].strip();assert available(title,prior),'TITLE_USED'
            assert not re.search('poem|magazine|journal|history|manual|science|guide|dictionary|report|essays|biograph|papers|how to|craft|vol\\.',title,re.I),'NOT_PROSE'
            mp,mh=fetch(f'https://www.gutenberg.org/ebooks/{bid}',f'PG{bid}_metadata.html')
            subs=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<a[^>]*href="/ebooks/subject/[^>]*>(.*?)</a>',mh,re.S)]
            assert any(re.search('fiction|stories',v,re.I) for v in subs),'NOT_NARRATIVE'
            body=s[lo.end():hi.start()];assert len(normalize(body))>=12000,'SHORT'
            bp=G/'books'/f'en{len(books)-5}.txt';bp.write_text(body)
            books.append(dict(id='PG:'+str(bid),title=title,language='en',url=u,raw=pin(p),body=pin(bp),metadata=pin(mp),subjects=subs,PG_aliases=[bid]))
            print('RESERVED',bid,title,len(body),flush=True)
        except Exception as e:attempts.append(dict(id=bid,error=str(e)))
    write(G/'source_attempts.json',attempts)
    assert len(books)==10
    for lang in ('en','fi'):
        for j,b in enumerate(v for v in books if v['language']==lang):
            b['role']=('train','train','heldout','plant','plant')[j];b['index']=j
    # Whole normalized titles, provider IDs and visible linked aliases must be
    # pairwise disjoint too, not merely absent from historical reservations.
    assert len({norm(b['title']) for b in books})==10
    sets=[set(b.get('PG_aliases',[])) for b in books]
    assert all(not sets[i]&sets[j] for i in range(10) for j in range(i))
    dump('SOURCES',dict(books=books,attempts=attempts,audit_revision=prior['revision'],audit_metadata_files=len(prior['files']),audit_bulk=pin(G/'source_audit.json'),alias_scope='Exact provider IDs, normalized whole titles, WS IDs and visible PG/Runeberg links. No author or collection independence claim.',reserved_before_plants=True))
    dump('RESERVATIONS',dict(books=books,reserved_before_plants=True,training_never_used_for_plants=True))
    clock('stage0_sources_after',works=len(books))
if __name__=='__main__':run()
