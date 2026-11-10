"""Preplant pins, public-source alias audit and stage-zero practice checks."""
from pt1270_puzzle import *
import html,urllib.request,urllib.parse
defs('scripts/cg1268_sources.py',{'norm','audit','fetch'},globals())
# Include1268 itself (the inherited auditor excluded its own reservation),
# and inspect only exact public-source metadata paths from the Git inventory.
_src=(ROOT/'scripts/cg1268_sources.py').read_text().replace("not p.startswith('results/tccore_1268_20261110/')and", "p.startswith('results/')and not p.startswith('results/tcpartial_1270_20261110/')and")
_node=next(n for n in ast.parse(_src).body if isinstance(n,ast.FunctionDef) and n.name=='audit')
exec(compile(ast.Module(body=[_node],type_ignores=[]),'owned_reservation_audit','exec'),globals())

def main():
    clock('stage0_start')
    subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True)
    paths=['scripts/rx1254_soft.py','scripts/rd1256_soft.py','scripts/rd1256_solver.py','scripts/rd1256_puzzle.py','scripts/rd1256_common.py','scripts/tc1245_model.py','scripts/tc1245_sat.py','scripts/tc1245_fold.py','scripts/kc1152_models.py','scripts/tc2_1165_models.py','scripts/rj1224_models.py','scripts/cg1268_exact.py','scripts/cg1268_sources.py','results/editcells_1267_20261110/REPAIRED_CONTRACT.json','results/tcwall_1249_20261110/PROTOCOL1249.json']
    pins=[pin(ROOT/p) for p in paths]
    for x in read(ROOT/'results/tcround_1256_20261110/PINS1256.json')['pins']:
        if x['path'].startswith('scripts/'):
            assert sha((ROOT/x['path']).read_bytes())==x['sha256']
    dump('PINS',dict(utc=utc(),pins=pins,prior1256code_pins_verified=True,selected_branch=[[6,70],[7,83]],unused_ignored_fixtures_not_required=True))
    # Restrict the inherited audit's metadata inventory to public reservations.
    a=audit(); write(G/'audit.json',a); books=[]; attempts=[]
    cp,ch=fetch('https://fi.wikisource.org/wiki/Luokka:Novellit','discovery_novellit.html')
    titles=list(dict.fromkeys(html.unescape(urllib.parse.unquote(v[6:])).replace('_',' ') for v in re.findall(r'href="(/wiki/[^"#]+)"',ch) if ':' not in urllib.parse.unquote(v[6:])))
    for title in titles:
        if len(books)==2:break
        if norm(title) in a['titles'] or norm(title) in a['strings'] or title=='Etusivu':continue
        try:
            u='https://fi.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_')); rp,h=fetch(u,'WS_'+sha(title.encode())[:12]+'.html')
            aliases=sorted(set(map(int,re.findall(r'gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)(\d+)',h))))
            assert not set(aliases)&set(a['numeric']),'RESERVED_PG_ALIAS'
            links=sorted(set(html.unescape(v) for v in re.findall(r'href="([^"]+)"',h) if any(z in v for z in ('runeberg.org','gutenberg.org'))))
            assert all(norm(v) not in a['strings'] for v in links),'RESERVED_PROVIDER_ALIAS'
            ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',h,re.S)]
            ps=[v for v in ps if len(v)>160 and len(v.split())>25]
            assert len(ps)>=8,'TOO_SHORT'
            c=collections.Counter(re.findall('[a-zåäö]+',' '.join(ps).lower()));assert c['ja']>=5 and c['ja']>3*c['och'],'LANGUAGE'
            bp=G/'books'/('FI_'+sha(title.encode())[:12]+'.json');write(bp,ps)
            books.append(dict(id='WS:fi:'+title.replace(' ','_'),title=title,url=u,language='FI',body=pin(bp),raw=pin(rp),PG_aliases=aliases,provider_links=links,paragraphs=len(ps)))
            print('RESERVE',books[-1]['id'],flush=True)
        except Exception as e:attempts.append(dict(title=title,error=str(e)))
    assert len(books)==2,'TWO_FI_SOURCES'
    for bid in range(75800,75960):
        if len(books)==4:break
        if bid in a['numeric']:continue
        try:
            u=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';rp,s=fetch(u,f'PG{bid}.txt')
            lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi
            head=s[:lo.start()];assert re.search(r'^Language:\s*(.+)',head,re.M)[1].strip()=='English'
            title=re.search(r'^Title:\s*(.+)',head,re.M)[1].strip();assert norm(title) not in a['titles'] and norm(title) not in a['strings']
            mp,mh=fetch(f'https://www.gutenberg.org/ebooks/{bid}',f'PG{bid}_metadata.html')
            subjects=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<a[^>]+href="/ebooks/subject/[^>]+>(.*?)</a>',mh,re.S)]
            assert any(re.search('fiction|stories',v,re.I) for v in subjects),'NARRATIVE'
            links=sorted(set(html.unescape(v) for v in re.findall(r'href="([^"]+)"',mh) if any(z in v for z in ('runeberg.org','wikisource.org'))))
            assert all(norm(v) not in a['strings'] for v in links),'PROVIDER_ALIAS'
            ps=[v for v in re.split(r'\n\s*\n',s[lo.end():hi.start()]) if len(v)>200 and len(v.split())>35];assert len(ps)>35
            bp=G/'books'/f'PG{bid}.json';write(bp,ps)
            books.append(dict(id='PG:'+str(bid),title=title,url=u,language='EN',body=pin(bp),raw=pin(rp),metadata=pin(mp),subjects=subjects,provider_links=links,paragraphs=len(ps)))
            print('RESERVE',books[-1]['id'],title,flush=True)
        except Exception as e:attempts.append(dict(id=bid,error=str(e)))
    assert len(books)==4
    dump('SOURCES',dict(utc=utc(),books=books,attempts=attempts))
    dump('RESERVATIONS',dict(utc=utc(),before_any_plant=True,books=books,audit_revision=a['revision'],metadata=a['files'],scope='Exact IDs, normalized whole titles and retained linked cross-provider aliases, including1254–1268; not an unlinked translation or anthology independence claim.'))
    clock('stage0_roundtrips')
    rows=[]
    for i in range(10):
        p,a=plant('EN' if i%2==0 else 'FI',1270000000000+i)
        model.verify(p,a)
        s,es,bg,edits=contract()
        assert all(a['plaintext'][b][t]==a['plaintext'][c][u] for (b,t),(c,u) in es)
        assert all(v['before']!=v['after'] for v in a['changed'])
        rows.append(dict(seed=a['seed'],language=a['language'],characters=sum(L),ties=len(es),rank=s['equalities_kept']['independent_copy_equalities'],edit_cells=list(map(list,sorted(edits))),roundtrip=True))
    dump('STAGE0',dict(status='PASS',roundtrips=rows,characters=10*sum(L),source_ids=[b['id'] for b in books],source_manifest=pin(R/'SOURCES.json'),pins=pin(R/'PINS.json')))
    checkpoint('STAGE0',dict(status='PASS',known_key_roundtrips='10/10',ties=360,independent_copy_equalities=250))
if __name__=='__main__':main()
