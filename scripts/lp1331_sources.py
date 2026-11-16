"""Reserve public prose before LAWPLACE2 plants; exact predecessor alias scope."""
from lp1331_common import *
import collections
import html
import re
import unicodedata
import urllib.request
import urllib.parse

def norm(s):
    s = html.unescape(urllib.parse.unquote(str(s)))
    return re.sub('[^a-z0-9]+',' ',unicodedata.normalize('NFKD',s).lower().encode('ascii','ignore').decode()).strip()

def fetch(url,name):
    p = G/'books'/name
    if not p.exists():
        req = urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (public prose puzzle research)'})
        p.write_bytes(urllib.request.urlopen(req,timeout=25).read())
    return p,p.read_text(encoding='utf-8-sig')

def run():
    clock('stage2_sources_before')
    assert (R/'DIAGNOSIS.json').exists()
    assert not (R/'SOURCES.json').exists(), 'NO_SOURCE_RETRY_AFTER_RESERVATION'
    old = read(OLD_R/'SOURCES.json')
    spent = old['dev_books']+old['fresh_books']
    # Reuse the exact archived pre1279 audit, rather than searching result trees.
    historic_path = ROOT/'generated/eg1279/source_audit.json'
    historic = read(historic_path)
    used_titles = set(historic['titles'])|set(historic['strings'])
    used_nums = set(historic['numeric'])
    for b in spent:
        used_titles.update([norm(b['title']),norm(b['id'])])
        used_nums.update(b.get('PG_aliases',[]))
        if b['id'].startswith('PG:'):
            used_nums.add(int(b['id'].split(':')[1]))
    books,attempts = [],[]
    _,category = fetch('https://fi.wikisource.org/wiki/Luokka:Novellit','discovery_novellit.html')
    candidates = list(dict.fromkeys(html.unescape(urllib.parse.unquote(v[6:])).replace('_',' ')
        for v in re.findall(r'href="(/wiki/[^"#]+)"',category)
        if ':' not in urllib.parse.unquote(v[6:])))
    candidates = [v for v in candidates if v and v[0].upper()>='K']
    for title in candidates:
        if len(books)==2:
            break
        clock('source_candidate_before',language='fi',title=title)
        if norm(title) in used_titles:
            attempts.append(dict(title=title,error='PRIOR_TITLE'))
            continue
        try:
            url = 'https://fi.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_'))
            p,h = fetch(url,'WS_'+hashlib.sha256(title.encode()).hexdigest()[:12]+'.html')
            aliases = sorted(set(map(int,re.findall(r'gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)(\d+)',h))))
            assert not set(aliases)&used_nums, 'PRIOR_PG_ALIAS'
            links = sorted(set(html.unescape(v) for v in re.findall(r'href="([^"]+)"',h)
                               if any(z in v for z in ('gutenberg.org','runeberg.org'))))
            assert all(norm(v) not in used_titles for v in links), 'PRIOR_PROVIDER_ALIAS'
            ps = [html.unescape(re.sub('<[^>]+>','',v)).strip()
                  for v in re.findall(r'<p\b[^>]*>(.*?)</p>',h,re.S)]
            ps = [v for v in ps if len(v)>160 and len(v.split())>25]
            assert len(ps)>=10, 'SHORT_OR_INDEX'
            counts = collections.Counter(re.findall('[a-zåäö]+',' '.join(ps).lower()))
            assert counts['ja']>=10 and counts['ja']>3*counts['och'], 'NOT_FI'
            bp = G/'books'/f'fi{len(books)}.txt'
            bp.write_text('\n\n'.join(ps)+'\n')
            books.append(dict(id='WS:fi:'+title.replace(' ','_'),title=title,language='fi',
                url=url,raw=pin(p),body=pin(bp),PG_aliases=aliases,provider_links=links,
                paragraphs=len(ps),genre='natural narrative prose'))
            print('RESERVED',title,flush=True)
        except Exception as e:
            attempts.append(dict(title=title,error=str(e)))
    if len(books)==2:
        candidates_en = ['The Doom that Came to Sarnath','The Music of Erich Zann',
            'The Cats of Ulthar','The Outsider','The White Ship','The Terrible Old Man',
            'The Beast in the Cave','The Nameless City','The Picture in the House',
            'The Quest of Iranon','The Moon-Bog','The Statement of Randolph Carter']
        for title in candidates_en:
            if len(books)==4:
                break
            if norm(title) in used_titles:
                attempts.append(dict(title=title,error='PRIOR_TITLE'))
                continue
            clock('source_candidate_before',language='en',title=title)
            try:
                url = 'https://en.wikisource.org/wiki/'+urllib.parse.quote(title.replace(' ','_'))
                p,h = fetch(url,'WS_en_'+hashlib.sha256(title.encode()).hexdigest()[:12]+'.html')
                aliases = sorted(set(map(int,re.findall(r'gutenberg.org/(?:etext/|ebooks/|files/|cache/epub/)(\d+)',h))))
                assert not set(aliases)&used_nums, 'PRIOR_PG_ALIAS'
                links = sorted(set(html.unescape(v) for v in re.findall(r'href="([^"]+)"',h)
                    if any(z in v for z in ('gutenberg.org','runeberg.org'))))
                assert all(norm(v) not in used_titles for v in links), 'PRIOR_PROVIDER_ALIAS'
                ps = [html.unescape(re.sub('<[^>]+>','',v)).strip()
                      for v in re.findall(r'<p\b[^>]*>(.*?)</p>',h,re.S)]
                ps = [v for v in ps if len(v)>160 and len(v.split())>25]
                assert len(ps)>=10, 'SHORT_OR_INDEX'
                counts = collections.Counter(re.findall('[a-z]+',' '.join(ps).lower()))
                assert counts['the']>=20 and counts['and']>=10, 'NOT_EN'
                bp = G/'books'/f'en{sum(b["language"]=="en" for b in books)}.txt'
                bp.write_text('\n\n'.join(ps)+'\n')
                books.append(dict(id='WS:en:'+title.replace(' ','_'),title=title,language='en',url=url,
                    raw=pin(p),body=pin(bp),PG_aliases=aliases,provider_links=links,paragraphs=len(ps),
                    genre='natural narrative prose'))
                print('RESERVED',title,flush=True)
            except Exception as e:
                attempts.append(dict(title=title,error=str(e)))
    if len(books)<4:
        dump('SOURCE_SEARCH_INCOMPLETE',dict(reason='Candidate menu exhausted before two qualifying prose books per language',books=books,attempts=attempts,raw_eye_reads=0))
        clock('stage2_source_stop',books=len(books))
        return
    for lang in LANGS:
        for i,b in enumerate(x for x in books if x['language']==lang):
            b['book_index'] = i
    # Check normalized bodies in both directions; distributed samples catch aliases.
    checked = []
    allbooks = spent+books
    for b in books:
        body = ''.join(map(chr,normalize_body(ROOT/b['body']['path'])))
        for other in allbooks:
            if b['id']==other['id']:
                continue
            assert norm(b['title'])!=norm(other['title']) and b['id']!=other['id']
            assert b['body']['sha256']!=other['body']['sha256']
            if b['language']==other['language']:
                rhs = ''.join(map(chr,normalize_body(ROOT/other['body']['path'])))
                assert all(body[i:i+128] not in rhs for i in range(0,len(body)-128,4096)), 'BODY_ALIAS'
                assert all(rhs[i:i+128] not in body for i in range(0,len(rhs)-128,4096)), 'BODY_ALIAS_REVERSE'
                checked.append([b['id'],other['id']])
    dump('SOURCES',dict(books=books,spent_books=spent,attempts=attempts,
        alias_pass=True,body_comparisons=checked,historical_alias_audit=pin(historic_path),
        alias_scope='Archived pre1279 provider/title audit plus exact eight1264/1279/1329 books, normalized titles/provider IDs/PG links/body hashes/bidirectional distributed128-character overlap. No author independence claim.',
        public_provider_fallback='Gutenberg returned HTTP503 on all93 attempted English IDs and a known prior URL. Switched to English Wikisource before any new plant, count inspection or freeze.',
        source_search_receipts=[pin(R/p) for p in ('SOURCE_STOP.json','SOURCE_SEARCH_INCOMPLETE.json') if (R/p).exists()],
        before_any_new_packet=True))
    clock('stage2_sources_checkpoint',books=4,alias_pass=True)

if __name__=='__main__':
    run()
