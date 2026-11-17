"""Public catalog metadata fallback for stripped Gutenberg mirror headers.

Only source loading changes. Frozen puzzle generation, banks and search do not.
"""
from b2_1358_common import *
import b2_1358_fresh as fresh
import re
CATALOG={
 3137:dict(title='The Rise of Roscoe Paine',language='en',url='https://www.gutenberg.org/ebooks/3137',aliases=['The Rise of Roscoe Paine']),
 46070:dict(title='Arkielämää: Kertomus',language='fi',url='https://www.gutenberg.org/ebooks/46070',aliases=['Arkielämää: Kertomus','Arkielämää']),
}
def fetch(bid,lang,tag):
    meta=CATALOG[bid];assert meta['language']==lang
    if bid==3137:
        rawpath=G/'books/EN_c_PG3137_raw.txt'
        expected=next(json.loads(x) for x in (R/'FRESH_SOURCE_ATTEMPTS.jsonl').read_text().splitlines() if json.loads(x)['id']=='PG:3137')
        assert pin(rawpath)==expected['raw']
    else:rawpath=G/f'books/HEADER_DIAGNOSTIC_{bid}.txt'
    raw=rawpath.read_bytes()
    try:text=raw.decode('utf-8-sig')
    except UnicodeDecodeError:text=raw.decode('iso-8859-1')
    lo=re.search(r'\*\*\*\s*START OF .*?\*\*\*',text);hi=re.search(r'\*\*\*\s*END OF .*?\*\*\*',text);assert lo and hi
    body=fresh.normalize(text[lo.end():hi.start()]);assert len(body)>10000
    if lang=='fi':
        counts=collections.Counter(body.split());assert counts['ja']>=10 and counts['ja']>3*counts['och']
    bp=G/f'books/{tag}_PG{bid}_catalog_body.txt';bp.write_text(body)
    mp=G/f'books/{tag}_PG{bid}_catalog_metadata.json';write(mp,dict(**meta,provider_id=bid,verified_utc=utc(),provenance='Official Gutenberg catalog read through web search before generation; title/language only. Mirror raw text is unmodified.'))
    result=dict(tag=tag,id=f'PG:{bid}',title=meta['title'],title_aliases=meta['aliases'],PG_aliases=[bid],language=lang,url='https://gutenberg.pglaf.org/'+'/'.join(str(bid)[:-1])+'/'+str(bid)+'/'+str(bid)+'-0.txt',catalog_url=meta['url'],body=pin(bp),raw=pin(rawpath),metadata=pin(mp),loader='catalog fallback for stripped mirror header; body normalization unchanged')
    event('FRESH_SOURCE_ATTEMPTS',result);return result
def main():
    priority();fresh.require_go();clock('source_loader_adapter_before',True)
    assert not (R/'FRESH_SOURCE_SELECTION.json').exists() and not (R/'FRESH_HANDOFF.json').exists()
    freeze=dict(frozen_utc=utc(),before_new_generation=True,reason='Current pglaf raw text may begin directly at START and omit Title/Language. Earlier attempts stop before generation. Official catalog metadata supplies only those fields; no normalized-body byte changes.',catalog=CATALOG,raws=[pin(G/'books/EN_c_PG3137_raw.txt'),pin(G/'books/HEADER_DIAGNOSTIC_46070.txt')],adapter_source=pin(Path(__file__)),frozen_worker_source=pin(ROOT/'scripts/b2_1358_fresh.py'),changed_solver_settings=False,changed_seed_or_budget=False,changed_source_generator=False,old_freeze=pin(R/'FRESH_FREEZE.json'))
    dump('SOURCE_LOADER_ADAPTER_FREEZE',freeze)
    checkpoint('Stage 4 catalog-only header adapter frozen before generation')
    fresh.fetch_book=fetch
    sys.argv=[str(Path(__file__)),'prepare','3137','46070']
    fresh.prepare()
    handoff=read(R/'FRESH_HANDOFF.json');handoff['source_loader_adapter']=pin(R/'SOURCE_LOADER_ADAPTER_FREEZE.json');write(R/'FRESH_HANDOFF.json',handoff)
    checkpoint('Stage 4 final source adapter provenance and sealed lane3 handoff')
if __name__=='__main__':main()
