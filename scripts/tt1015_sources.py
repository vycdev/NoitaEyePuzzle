"""Public book reservation against the committed source/freeze union.

Only committed metadata manifests are consulted for steps1004/1009/1010.
No generated outputs or job-copy/long-job paths are accessed.
"""
import sys
sys.dont_write_bytecode = True
from tt1015_common import *
from tq1011_source import metadata,urllib,unicodedata

PATTERNS = ['results/*SOURCE*.json','results/*BOOK*.json','results/*FRESHNESS*.json',
            'results/*FREEZE*.json','results/*RESERV*.json']

def inventory(close=False):
    subprocess.run(['git','fetch','origin','main'],check=True,capture_output=True)
    paths = set(subprocess.check_output(['git','ls-files',*PATTERNS],text=True).splitlines())
    changed = subprocess.check_output(['git','diff','--name-only','HEAD','origin/main','--',*PATTERNS],text=True).splitlines()
    paths.update(changed)
    registry = read(ROOT/'results/fn_beam_977_20261103/SOURCE_FREEZE.json')
    paths.update(x['path'] for x in registry['registries'] if x['path'].startswith('results/'))
    # The old registry's already-aggregated IDs/hashes preserve pre958 coverage.
    ids,hashes = metadata(registry)
    selected = sorted(p for p in paths if '/generated/' not in p and
        'jl964' not in p and 'joint_long_964' not in p and
        not p.startswith(str(R.relative_to(ROOT))+'/') and
        re.search(r'/[^/]*(?:SOURCE|BOOK|FRESHNESS|FREEZE|RESERV)[^/]*\.json$',p))
    rows = [];reflections=[]
    rule=read(R/'METADATA_REFLECTION_RULE1015.json') if close and (R/'METADATA_REFLECTION_RULE1015.json').exists() else None
    raw_batch = subprocess.check_output(['git','cat-file','--batch'],input=''.join('origin/main:'+p+'\n' for p in selected).encode())
    offset = 0
    for p in selected:
        end = raw_batch.index(b'\n',offset);header = raw_batch[offset:end].split()
        if header[-1] == b'missing':offset=end+1;continue
        size = int(header[-1]);raw = raw_batch[end+1:end+1+size];offset=end+size+2
        obj=json.loads(raw)
        if rule and p==rule['path']:
            assert hashlib.sha256(raw).hexdigest()==rule['sha256'],'Changed inherited-inventory metadata needs renewed provenance review'
            actual_ids,actual_hashes=metadata(obj['fresh_books'])
            own=read(R/'RESERVATIONS1015.json')['books'];own_ids={b['book'] for b in own}
            own_hashes={b[k] for b in own for k in ['normalized_sha256','collapsed_sha256']}
            assert not actual_ids&own_ids and not actual_hashes&own_hashes
            assert own_ids<=set(obj[rule['field']])
            obj=dict(obj);obj.pop(rule['field'])
            reflections.append(dict(path=p,field=rule['field'],ids=sorted(own_ids),sha256=rule['sha256']))
        a,b = metadata(obj);ids |= a;hashes |= b
        rows.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest()))
    assert any('1004' in r['path'] for r in rows)
    # Verify every currently committed reservation family is represented. Missing
    # uncommitted data is not read from another executor's generated folders.
    write(R/('COMMITTED_METADATA_COVERAGE1015.json'),dict(
        steps={str(step):[r['path'] for r in rows if re.search(r'(?:_|/)'+str(step)+r'(?:_|/)',r['path'])]
               for step in range(958,1015)},
        note='Union of metadata actually committed at fetch time; no uncommitted executor output accessed. Rechecked at closeout.'))
    if close:write(R/'METADATA_REFLECTION_AUDIT1015.json',dict(reflections=reflections,all_other_metadata_fields_preserved=True))
    return ids,hashes,rows

def main(close=False):
    clock('freshness_close_before' if close else 'stage1_sources_before')
    ids,hashes,rows = inventory(close=close)
    write(G/('SOURCE_INVENTORY_CLOSE1015.json' if close else 'SOURCE_INVENTORY1015.json'),rows)
    if close:
        books = read(R/'RESERVATIONS1015.json')['books']
        bad = [b['book'] for b in books if b['book'] in ids or b['normalized_sha256'] in hashes or b['collapsed_sha256'] in hashes]
        write(R/'FRESHNESS_CLOSE1015.json',dict(collisions=bad,metadata_manifests=len(rows),
              inherited_summary_reflections=read(R/'METADATA_REFLECTION_AUDIT1015.json')['reflections'],
              inventory_sha256=sha(G/'SOURCE_INVENTORY_CLOSE1015.json')))
        clock('freshness_close_checkpoint',collisions=bad,manifests=len(rows))
        return
    listing = urllib.request.urlopen('https://www.gutenberg.org/browse/languages/fi',timeout=25).read()
    (G/'books/fi_catalog.html').write_bytes(listing)
    candidates = {27:list(range(62001,64001)),
                  30:sorted(set(map(int,re.findall(rb'/ebooks/(\d+)',listing))),reverse=True)}
    books,rejected = [],[]
    for A in [27,30]:
        for bid in candidates[A]:
            if bid in ids:continue
            check(30)
            try:
                url = f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
                p = G/'books'/f'pg{bid}.txt'
                p.write_bytes(urllib.request.urlopen(url,timeout=25).read())
                raw = p.read_text(encoding='utf-8-sig')
                start = re.search(r'\*\*\* START OF .*?\*\*\*',raw)
                end = re.search(r'\*\*\* END OF .*?\*\*\*',raw)
                lang = re.search(r'^Language:\s*(.*)',raw,re.M)
                assert start and end and lang and lang[1].strip() == ('English' if A==27 else 'Finnish'),'language/header'
                body = unicodedata.normalize('NFC',raw[start.end():end.start()].lower())
                text = ''.join(c for c in body if c in ABC[A])
                assert len(text) > 30000,'short source'
                norm = hashlib.sha256(text.encode()).hexdigest()
                collapsed = hashlib.sha256(' '.join(re.sub('[^'+ABC[A][:-1]+']+',' ',body).split()).encode()).hexdigest()
                assert norm not in hashes and collapsed not in hashes,'normalized/collapsed collision'
                (G/'books'/f'A{A}_{bid}.txt').write_text(text)
                books.append(dict(A=A,book=bid,url=url,title=re.search(r'^Title:\s*(.*)',raw,re.M)[1].strip(),
                    raw_sha256=sha(p),normalized_sha256=norm,collapsed_sha256=collapsed,characters=len(text),
                    role='gate_reserved'))
                ids.add(bid);hashes.update([norm,collapsed]);print('source',A,bid,len(text),flush=True)
            except Exception as exc:
                rejected.append(dict(A=A,book=bid,reason=str(exc)))
            write(R/'SOURCE_PROGRESS1015.json',dict(books=books,rejected=rejected,metadata_manifests=len(rows)))
            if sum(b['A']==A for b in books) == 4:break
        assert sum(b['A']==A for b in books) == 4,('PUBLIC_SOURCE_SHORTAGE',A)
    write(R/'RESERVATIONS1015.json',dict(books=books,rejected=rejected,
          role='first2/alphabet ladder; next4/alphabet gate; stages use disjoint public books',
          metadata_manifests=len(rows),inventory_sha256=sha(G/'SOURCE_INVENTORY1015.json'),
          excluded_ids=len(ids)-len(books),excluded_hashes=len(hashes)-2*len(books),
          all_id_normalized_collapsed_hashes_fresh=True,
          restricted_steps='Only committed source/freeze/reservation metadata; no1004/1009/1010 generated outputs; no964 paths',
          identity_rule='1008 metadata collector: identity fields, explicit used/reserved lists, URLs, all hash strings; catalogue candidates are not uses'))
    clock('stage1_sources_checkpoint',books=len(books),manifests=len(rows))

if __name__ == '__main__':main('--close' in sys.argv)
