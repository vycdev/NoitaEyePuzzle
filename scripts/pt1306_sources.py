"""Fresh public-prose reservation, with a historical provider/title alias audit."""
from pt1306_common import *
import html, urllib.request, urllib.parse
NS=dict(globals());defs(ROOT/'scripts/rw1264_sources.py',{'norm','audit','fetch','available'},NS)
norm,audit,fetch,available=[NS[k] for k in ('norm','audit','fetch','available')]

def run():
    clock('stage1_source_preparation_before')
    subprocess.run(['git','fetch','origin','main'],timeout=90,check=True)
    a=audit();assert any('tctime_1298' in f['path'] for f in a['files']);assert any('retwidth_1264' in f['path'] for f in a['files']);assert any('mapshape_1269' in f['path'] for f in a['files']);assert any('fixedpts_1271' in f['path'] for f in a['files'])
    books=[];attempts=[]
    cp,ch=fetch('https://fi.wikisource.org/wiki/Luokka:Novellit?pagefrom=M','discovery_novellit_M.html')
    candidates=list(dict.fromkeys(html.unescape(urllib.parse.unquote(v[6:])).replace('_',' ') for v in re.findall(r'href="(/wiki/[^"#]+)"',ch) if ':' not in urllib.parse.unquote(v[6:])))
    candidates=[v for v in candidates if v not in ('Etusivu',) and v[0].upper()>='M']
    for title in candidates:
        if len(books)==2:break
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
            counts=collections.Counter(re.findall('[a-zåäö]+',' '.join(ps).lower()));assert counts['ja']>=10 and counts['ja']>3*counts['och'],'FI_LANGUAGE'
            bp=G/'books'/f'fi{len(books)}.txt';bp.write_text('\n\n'.join(ps)+'\n')
            books.append(dict(id='WS:fi:'+title.replace(' ','_'),title=title,language='fi',url=u,raw=pin(p),body=pin(bp),PG_aliases=aliases,provider_links=links,paragraphs=len(ps),genre='natural narrative prose'))
            print('RESERVED',title,len(ps),flush=True)
        except Exception as e:attempts.append(dict(title=title,error=str(e)));print('SKIP',title,str(e),flush=True)
    assert len(books)==2,'NEED_TWO_FRESH_FI_PROSE_WORKS'
    for bid in range(75700,75900):
        if len(books)==4:break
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
            books.append(dict(id='PG:'+str(bid),title=title,language='en',url=u,raw=pin(p),body=pin(bp),metadata=pin(mp),subjects=subs,genre='natural narrative prose'))
            print('RESERVED',bid,title,flush=True)
        except Exception as e:attempts.append(dict(id=bid,error=str(e)));print('SKIP',bid,str(e),flush=True)
    assert len(books)==4
    assert any('postdivtext_1274' in f['path'] for f in a['files']), 'MISSING_1274_RESERVATIONS'
    for lang in ('en','fi'):
        for index,b in enumerate(v for v in books if v['language']==lang):b['book_index']=index
    dump('SOURCES',dict(books=books,attempts=attempts,audit_revision=a['revision'],audit_files=len(a['files']),before_any_control=True))
    dump('RESERVATIONS',dict(books=books,before_any_control=True,source_audit_bulk=pin(G/'source_audit.json'),audit_files=len(a['files']),through_step=1305,prior1273=[x for x in a['files'] if 'tcsync_1273' in x['path']],alias_scope='All prior committed source/reservation/novelty metadata at pinned origin/main, exact PG IDs, normalized titles and WS/provider aliases. No author-level independence claimed.'))
    dump('ALIAS_CHECK',dict(passed=True,revision=a['revision'],metadata_files=len(a['files']),audit=pin(G/'source_audit.json'),books=[dict(id=b['id'],title=b['title'],PG_aliases=b.get('PG_aliases',[]),provider_links=b.get('provider_links',[])) for b in books],scope='All committed source/reservation metadata at pinned origin/main; exact provider IDs, normalized titles, linked PG/Runeberg aliases; no author-level independence claim.'))
    clock('stage2_sources_prepared',books=4)
if __name__=='__main__':run()
