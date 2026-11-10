"""Repair the cross-lane reservation race without reusing old trial answers."""
from tq1283_v2_common import *
import urllib.request,urllib.parse,copy
ns=dict(globals());defs(ROOT/'scripts/rw1264_sources.py',{'norm','audit','fetch','available'},ns)
norm,audit,fetch,available=[ns[k] for k in ('norm','audit','fetch','available')]
def run():
    clock('v2_source_replacement_before');subprocess.run(['git','fetch','origin','main'],check=True,timeout=60);prior=audit()
    old=read(ROOT/'results/tcladder_1283_20261110/SOURCES.json');books=copy.deepcopy(old['books']);replacements=[];attempts=[]
    _,page=fetch('https://fi.wikisource.org/wiki/Luokka:Novellit','fi_category.html')
    candidates=list(dict.fromkeys(html.unescape(urllib.parse.unquote(v[6:])).replace('_',' ') for v in re.findall(r'href="(/wiki/[^"#]+)"',page) if ':' not in urllib.parse.unquote(v[6:])))
    for title in reversed(candidates):
        if not available(title,prior) or title=='Etusivu':continue
        try:
            u='https://fi.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_'));p,h=fetch(u,'WS_'+hashlib.sha256(title.encode()).hexdigest()[:12]+'.html')
            aliases=sorted(set(map(int,re.findall(r'gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)(\d+)',h))))
            assert not set(aliases)&set(prior['numeric']),'PG_ALIAS_USED'
            links=sorted(set(html.unescape(v) for v in re.findall(r'href="([^"]+)"',h) if any(z in v for z in ('gutenberg.org','runeberg.org'))))
            assert all(norm(v) not in prior['strings'] for v in links),'LINKED_ALIAS_USED'
            ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',h,re.S)]
            ps=[v for v in ps if len(v)>160 and len(v.split())>25];body='\n\n'.join(ps);assert len(normalize(body))>=12000,'SHORT'
            counts=collections.Counter(re.findall('[a-zåäö]+',body.lower()));assert counts['ja']>=10 and counts['ja']>3*counts['och'],'NOT_FI'
            bp=G/'books/fi_train.txt';bp.write_text(body+'\n')
            b=dict(id='WS:fi:'+title.replace(' ','_'),title=title,language='fi',url=u,raw=pin(p),body=pin(bp),PG_aliases=aliases,provider_links=links,role='train',index=0)
            idx=next(i for i,b in enumerate(books) if b['id']=='WS:fi:Kana,_joka_hautoi_ankanpoikia');replacements.append(dict(old=books[idx]['id'],new=b['id']));books[idx]=b;print('REPLACED_FI',b['id'],len(body),flush=True);break
        except Exception as e:attempts.append(dict(id=title,error=str(e)))
    assert len(replacements)==1,'REPLACEMENT_FI_NEEDED'
    ens=[]
    for bid in range(75100,75500):
        if len(ens)==2:break
        if bid in prior['numeric']:continue
        try:
            u=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p,s=fetch(u,f'PG{bid}.txt')
            lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi,'NO_MARKERS'
            head=s[:lo.start()];assert re.search(r'^Language:\s*(.+)',head,re.M)[1].strip()=='English','NOT_EN'
            title=re.search(r'^Title:\s*(.+)',head,re.M)[1].strip();assert available(title,prior),'TITLE_USED'
            assert not re.search('poem|magazine|journal|history|manual|science|guide|dictionary|report|essays|biograph|papers|how to|craft|vol\\.',title,re.I),'NOT_PROSE'
            mp,mh=fetch(f'https://www.gutenberg.org/ebooks/{bid}',f'PG{bid}_metadata.html');subs=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<a[^>]*href="/ebooks/subject/[^>]*>(.*?)</a>',mh,re.S)]
            assert any(re.search('fiction|stories',v,re.I) for v in subs),'NOT_NARRATIVE'
            body=s[lo.end():hi.start()];assert len(normalize(body))>=12000,'SHORT'
            bp=G/'books'/f'en_train{len(ens)}.txt';bp.write_text(body)
            ens.append(dict(id='PG:'+str(bid),title=title,language='en',url=u,raw=pin(p),body=pin(bp),metadata=pin(mp),subjects=subs,PG_aliases=[bid],role='train',index=len(ens)))
            print('REPLACED_EN',bid,title,flush=True)
        except Exception as e:attempts.append(dict(id=bid,error=str(e)))
    assert len(ens)==2
    for idx,b in zip([i for i,b in enumerate(books) if b['language']=='en' and b['role']=='train'],ens):replacements.append(dict(old=books[idx]['id'],new=b['id']));books[idx]=b
    assert len({norm(b['title']) for b in books})==len(books)
    assert not set(b['id'] for b in books if b['role']=='train')&set(b['id'] for b in read(ROOT/'results/affinerep_1282_20261110/SOURCES.json')['books'])
    dump('SOURCES',dict(books=books,replacements=replacements,attempts=attempts,audit_revision=prior['revision'],audit_metadata_files=len(prior['files']),audit_bulk=pin(G/'source_audit.json'),alias_scope='Original audited source pool plus1281/1282/1284 and original1283 reservations; exact IDs, normalized titles and visible links. Retained training work Kymmenniekka has no plant overlap.',reserved_before_v2_plants=True))
    dump('RESERVATIONS',dict(books=books,reason='Replace three source works concurrently used as1282 plants; decoder-training/heldout/plant roles remain disjoint, no reused v1 plant seed.'))
    clock('v2_sources_replaced_after');checkpoint('replacement training reservations before new plants')
if __name__=='__main__':run()
