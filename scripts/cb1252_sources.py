"""Exact public source acquisition and source-metadata-only alias audit."""
from cb1252_common import *
import urllib.request,html

BOOKS={
 'en':dict(title='Fear Stalks the Village',author='Ethel Lina White',provider='Project Gutenberg Australia',
           url='https://gutenberg.net.au/ebooks14/1402101h.html',aliases=['fear stalks the village','1402101']),
 'fi':dict(title='Setä Samulin ylioppilaana',author='Margit Borg',provider='Project Gutenberg',
           url='https://www.gutenberg.org/cache/epub/79956/pg79956.txt',aliases=['setä samulin ylioppilaana','seta samulin ylioppilaana'])}
def normalized(raw,lang):
    s=raw.decode('windows-1252'if lang=='en'else'utf-8-sig')
    if lang=='en':
        # Exclude provider frontmatter/TOC and the trailing license.
        a=s.index('<h2><a name="ch01"');b=s.find('THE END',a)
        s=s[a:b if b>a else None];s=re.sub(r'<(script|style).*?</\1>',' ',s,flags=re.S|re.I)
        s=html.unescape(re.sub('<[^>]+>',' ',s))
    else:
        a=s.index('*** START OF');b=s.index('*** END OF');s=s[s.index('\n',a)+1:b]
    s=unicodedata.normalize('NFKD',s.lower());s=''.join(c for c in s if not unicodedata.combining(c))
    return re.sub('[^a-z]+',' ',s).strip()
def run():
    clock('source_precheck_before');rows=[]
    # Enumerate only committed files explicitly named SOURCE/RESERV. Never
    # traverse scratch, raw, truth, or generated research directories.
    paths=subprocess.check_output(['git','ls-files','results/*/*SOURCE*','results/*/*RESERV*','results/*/*/SOURCE*','results/*/*/RESERV*'],cwd=ROOT,text=True).splitlines()
    paths=[p for p in paths if p.endswith(('.json','.md'))and not any(s in p for s in ['1249','1250','/generated/','/truth/','/raw/','commute_backbone_1252'])]
    audit=[]
    for p in paths:audit.append(dict(pin(ROOT/p,git=False),text=(ROOT/p).read_text()))
    write(G/'source_metadata_audit.json',[{k:v for k,v in r.items()if k!='text'}for r in audit])
    for lang,book in BOOKS.items():
        p=G/f'{lang}.raw'
        if not p.exists():
            b=urllib.request.urlopen(urllib.request.Request(book['url'],headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read();p.write_bytes(b)
        norm=normalized(p.read_bytes(),lang);(G/f'{lang}.normalized.txt').write_text(norm+'\n')
        alias_hits=[r['path']for r in audit if any(a in r['text'].lower()for a in book['aliases'])]
        assert not alias_hits,('TITLE_ALIAS_ALREADY_USED',lang,alias_hits)
        numeric_hits=[r['path']for r in audit if re.search(r'\b79956\b',r['text'])]if lang=='fi'else[]
        rows.append(dict(language=lang,**book,raw=pin(p,False),normalized=pin(G/f'{lang}.normalized.txt',False),
             title_alias_hits=alias_hits,numeric_id_mentions=numeric_hits,
             qualification='FI79956 appears in old bulk candidate/reserved ID ranges, with no selected title/author/content hash found in audited metadata. Freshly downloaded development source, not a claim of unused reservation or blind-gate freshness.'if lang=='fi'else'No selected title/ID alias in audited public metadata.'))
    dump('SOURCES',dict(books=rows,audited_metadata_count=len(audit),audit_pin=pin(G/'source_metadata_audit.json',False),
        cross_provider_check='Search primary provider title/author identities and repository public source metadata. Rejected The Card after audiobook PG20600 alias; rejected FI14950 after known selected use. No guarantee against protected or uncommitted metadata.',
        source_law='Natural contiguous windows, A27 lowercase plus space; Finnish diacritics NFKD transliterated. Project source equalities at the chosen backbone/opening/mask layout; this is constructed copy prose, not an unedited natural-copy law.'))
    clock('source_precheck_complete',books=2,metadata=len(audit))
if __name__=='__main__':run()
