"""Step 707 prospective bibliography; bounded text-only mirror acquisition."""
import datetime, hashlib, json, pathlib, re, time, urllib.request

D = pathlib.Path(__file__).resolve().parent
G = D / 'generated'
CANDIDATES = [
    (74, 'en', 'The Adventures of Tom Sawyer', 'Mark Twain', 1910, 1876),
    (76, 'en', 'Adventures of Huckleberry Finn', 'Mark Twain', 1910, 1884),
    (84, 'en', 'Frankenstein; or, The Modern Prometheus', 'Mary Wollstonecraft Shelley', 1851, 1818),
    (98, 'en', 'A Tale of Two Cities', 'Charles Dickens', 1870, 1859),
    (1260, 'en', 'Jane Eyre', 'Charlotte Brontë', 1855, 1847),
    (2701, 'en', 'Moby-Dick', 'Herman Melville', 1891, 1851),
    (10481, 'fi', 'Rautatie', 'Juhani Aho', 1921, 1884),
    (10492, 'fi', 'Agnes', 'Minna Canth', 1897, 1892),
    (13140, 'fi', 'Hanna', 'Minna Canth', 1897, 1886),
    (13593, 'fi', 'Yksin', 'Juhani Aho', 1921, 1890),
    (13682, 'fi', 'Isänmaa', 'Arvid Järnefelt', 1932, 1893),
    (13733, 'fi', 'Elsa', 'Teuvo Pakkala', 1925, 1894),
]
EXCLUDED = {
    '1400': ['Charles Dickens', 'Great Expectations'],
    '1342': ['Jane Austen', 'Pride and Prejudice'],
    '5186/7000': ['Elias Lönnrot; English translator John Martin Crawford', 'Kalevala'],
    '11940': ['Aleksis Kivi', 'Seitsemän veljestä'],
    '13691': ['Juhani Aho', 'Lastuja I–III'],
    '13920': ['Juhani Aho', 'Kevät ja takatalvi'],
    '36190': ['Zacharias Topelius; Finnish translator Juhani Aho', 'Välskärin kertomuksia 1'],
    '45046': ['Jacob and Wilhelm Grimm', 'Koti-satuja Lapsille ja Nuorisolle'],
}

def put(p, obj):
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + '\n')

def normalize(s, lang):
    m = re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n', s, re.I)
    if m: s = s[m.end():]
    m = re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG', s, re.I)
    if m: s = s[:m.start()]
    return re.sub('[^A-Z]+' if lang == 'en' else '[^A-ZÄÖÅ]+', ' ', s.upper()).strip()

def main():
    t = time.monotonic()
    books = [dict(id=i, book=i, language=l, title=w, author=a, author_death=y,
                  first_publication=p, landing_url=f'https://www.gutenberg.org/ebooks/{i}',
                  catalogue_text_url=f'https://www.gutenberg.org/cache/epub/{i}/pg{i}.txt',
                  text_url=f'https://gutenberg.pglaf.org/cache/epub/{i}/pg{i}.txt',
                  provenance='Project Gutenberg catalogue: Public domain in the USA; original prose by author deceased more than 70 years; no translated edition selected',
                  work_identity=w, duplicate_review='Distinct original work from every excluded work; sequels are distinct works, no alternate editions/translations admitted')
             for i,l,w,a,y,p in CANDIDATES]
    freeze = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), books=books,
                  excluded_work_identities=EXCLUDED, candidate_order='language then numeric Gutenberg ID',
                  drop_criteria=['text access unavailable', 'not public domain', 'wrong language or non-prose',
                                 'same work/translation/edition as excluded or another selected work', 'normalized length <= 1000'],
                  no_replacements=True, min_books_per_language=2,
                  normalization='Unchanged idea_marathon_5.normalize: strip first matching Gutenberg START line and first END marker; JS uppercase; maximal runs outside A–Z (EN) or A–ZÄÖÅ (FI) become one ASCII space; trim. No accent folding; titles/contents within markers retained.',
                  access=dict(metadata='Catalogues inspected via web tool; no search scraping',
                              downloads='Only twelve sequential UTF-8 text requests to the listed Project Gutenberg high-speed mirror, 2-second spacing, 30-second timeout, no retries or alternate endpoints',
                              policy_urls=['https://www.gutenberg.org/policy/robot_access.html', 'https://www.gutenberg.org/help/mirroring.html', 'https://www.gutenberg.org/MIRRORS.ALL'],
                              rationale='Use the documented mirror collection access route, selected prospectively, rather than automate the human catalogue website; no access denial bypass. No login or nontext book formats.'))
    with (D/'BIBLIOGRAPHY_FREEZE.json').open('x') as f: json.dump(freeze, f, indent=2, ensure_ascii=False); f.write('\n')
    receipts=[]
    for b in books:
        dest=G/'texts'/f"pg{b['id']}.txt"
        try:
            req=urllib.request.Request(b['text_url'],headers={'User-Agent':'ResearchTextSubset/707 (12 sequential public-domain text files)'})
            with urllib.request.urlopen(req,timeout=30) as response:
                raw=response.read(8_000_001); content_type=response.headers.get('Content-Type'); final_url=response.url
            if len(raw)>8_000_000: raise ValueError('bounded text size exceeded')
            if content_type and 'text/plain' not in content_type: raise ValueError('not text/plain')
            s=raw.decode('utf-8-sig'); normal=normalize(s,b['language'])
            assert re.search(r'Language:\s*'+('English' if b['language']=='en' else 'Finnish'),s[:12000],re.I), 'language'
            assert '*** START OF' in s and '*** END OF' in s, 'strip markers'
            assert len(normal)>1000,'usable length'
            dest.write_bytes(raw)
            receipts.append(dict(**b,status='ELIGIBLE',retrieved_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                                 raw_bytes=len(raw),raw_sha256=hashlib.sha256(raw).hexdigest(),path=str(dest.relative_to(D)),
                                 normalized_characters=len(normal),normalized_sha256=hashlib.sha256(normal.encode()).hexdigest(),
                                 content_type=content_type,final_url=final_url,
                                 header_stripped=True,footer_stripped=True))
        except Exception as exc:
            receipts.append(dict(**b,status='SOURCE_BLOCKED',error=repr(exc)))
            put(D/'BIBLIOGRAPHY.json',dict(status='SOURCE_BLOCKED',candidates=receipts,seconds=time.monotonic()-t))
            raise
        put(D/'BIBLIOGRAPHY.json',dict(status='IN_PROGRESS',candidates=receipts,seconds=time.monotonic()-t))
        print(b['id'],len(raw),len(normal),flush=True)
        time.sleep(2)
    put(D/'BIBLIOGRAPHY.json',dict(status='PASS',candidates=receipts,seconds=time.monotonic()-t,
                                 eligible_per_language={l:sum(x['language']==l for x in receipts) for l in ('en','fi')},dropped=[]))

if __name__=='__main__': main()
