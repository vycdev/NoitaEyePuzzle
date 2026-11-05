"""Fresh public-domain books and punctuation-preserving sentence starts."""
from gp1040_common import *
import urllib.request, unicodedata
def normalize(s,a):
    s=unicodedata.normalize('NFC',s.lower())
    # Match the established models: punctuation removed, whitespace collapsed.
    return re.sub(r'\s+',' ',''.join(c for c in s if c in ABC[a] or c.isspace())).strip()
def fetch(bid,a,role):
    p=G/f'books/pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
    if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=25).read())
    raw=p.read_text(encoding='utf-8-sig');lang=re.search(r'(?m)^Language:\s*(.*)',raw)
    assert lang and ('English'if a==27 else'Finnish')in lang[1],('language',bid,lang[1]if lang else None)
    start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert start and end
    body=raw[start.end():end.start()];norm=normalize(body,a);assert len(norm)>20000
    np=G/f'books/A{a}_{bid}.txt';np.write_text(norm)
    # Record offsets in the punctuation-preserving public body. Every continuation
    # is normalized from that offset onward, never stitched within a segment.
    starts=[0]+[m.end()for m in re.finditer(r'[.!?;:,](?:["”’\x27)\]]*)\s+|\n\s*\n',body)]
    segments=[]
    for off in starts:
        tail=body[off:off+1800];t=normalize(tail,a)
        if len(t)>=160 and t[0]!=' ':
            segments.append(dict(offset=off,text=t[:400]))
    sp=G/f'books/segments_{bid}.json';write(sp,segments)
    title=re.search(r'(?m)^Title:\s*(.*)',raw)
    return dict(book=bid,A=a,role=role,title=title[1].strip()if title else'',url=url,characters=len(norm),raw=pin(p),normalized=pin(np),segments=pin(sp),sentence_clause_starts=len(segments),normalized_sha256=sha(np),collapsed_sha256=hashlib.sha256(norm.replace(' ','').encode()).hexdigest())
def prepare():
    clock('stage1_sources_start');inv=read(G/'freshness_INITIAL.json');used=set(inv['ids']);hashes=set(inv['hashes']);res=read(R/'RESERVATIONS1040.json')
    # These are inherited, explicitly unplanted reservations. Read the final
    # source-use descriptors before consuming any of them.
    f38=read(ROOT/'results/marathon78_1038_20261105/FRESHNESS1038.json');assert f38['used_ids']==[] and not f38['selected_actual_use_descriptors']
    f34=read(ROOT/'results/skeleton_census_1034_20261105/FRESHNESS_FINAL1034.json');assert f34['all_books_remain_unplanted_here']
    allbooks=[]
    for a,ids in [(27,[56602,56603,56605,56608]),(30,[64477,60577,53293,70141])]:
        for k,bid in enumerate(ids):
            role='natural_plant'if k<2 else'pilot_reserved'
            allbooks.append(fetch(bid,a,role));print('book',role,a,bid,flush=True)
    # New training/heldout books never used or reserved in any audited task.
    reject=[]
    for a in [27,30]:
        cat=read(ROOT/f'results/skeleton_fields_1026_20261104/generated/CATALOG_A{a}.json')['ids'];random.Random(1040000000+a).shuffle(cat)
        wanted=['prior_train']*8+['prior_heldout']*2
        selected=[]
        for bid in cat:
            if bid in used or bid in [56900,56902,56903,56904]:continue
            clock('before_public_source',A=a,book=bid)
            try:
                b=fetch(bid,a,wanted[len(selected)])
                assert not ({b['raw']['sha256'],b['normalized_sha256'],b['collapsed_sha256']}&hashes),'duplicate source hash'
            except (OSError,UnicodeError,AssertionError)as e:
                reject.append(dict(book=bid,reason=str(e)));continue
            selected.append(b);used.add(bid);hashes.update([b['raw']['sha256'],b['normalized_sha256'],b['collapsed_sha256']]);allbooks.append(b)
            print('book',b['role'],a,bid,flush=True)
            if len(selected)==len(wanted):break
        assert len(selected)==len(wanted),('not enough fresh sources',a)
    res.update(status='SOURCES_FROZEN',books=allbooks,book_ids=[b['book']for b in allbooks],training_ids=[b['book']for b in allbooks if b['role']=='prior_train'],heldout_ids=[b['book']for b in allbooks if b['role']=='prior_heldout'],plant_ids=[b['book']for b in allbooks if b['role']=='natural_plant'],pilot_ids=[b['book']for b in allbooks if b['role']=='pilot_reserved'],rejected_downloads=reject,used_ids=[b['book']for b in allbooks if b['role']!='pilot_reserved'],prior_sources_disjoint=True,preferred_authority=[pin(ROOT/'results/marathon78_1038_20261105/FRESHNESS1038.json'),pin(ROOT/'results/skeleton_census_1034_20261105/FRESHNESS_FINAL1034.json')])
    write(R/'RESERVATIONS1040.json',res);clock('stage1_sources_complete')
if __name__=='__main__':prepare()
