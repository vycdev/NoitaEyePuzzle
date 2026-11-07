"""Commit compact reconstruction recipes and verify portable reproduction."""
from m98_1158_common import *
def main():
    clock('stage5_portable_reproduction_start');packets=[]
    for p in sorted((G/'answers').glob('*.json')):
        z=read(p)
        if not all(k in z for k in ('name','key','plaintext','ciphertext')):continue
        canonical={k:z[k] for k in ('name','key','plaintext','ciphertext')};raw=(json.dumps(canonical,indent=2,sort_keys=True)+'\n').encode()
        row=dict(filename=p.name,name=z['name'],grammar=z['grammar'],key=z['key'],canonical_packet_sha256=hashlib.sha256(raw).hexdigest())
        if z['grammar']=='G_NAT':row.update(book=z['book'],window_offsets=[[w['offset'] for w in z['windows'] if w['body']==b] for b in range(9)])
        else:row.update(source_seed=z['seed'],selected_trial=z['trials'])
        packets.append(row)
    books=[dict(book=b['book'],url=b['url'],raw_sha256=b['raw']['sha256'],normalized_sha256=b['normalized']['sha256']) for b in read(R/'SOURCES1158.json')['books']]
    write(R/'REPRODUCTION_RECIPES1158.json',dict(books=books,packets=packets,format='Natural packets: one book and ordered offsets for the frozen4..7character tiling. Free packets: exact RNGseed/trial traversal. Canonical named physical packet hashes authenticate the complete reconstruction.',ignored_answer_files_required=False,Eye_imports=0))
    dest=G/'reproduction_from_committed_recipes';run=child('scripts/m98_1158_reproduce.py',['--destination',dest],300,'portable_reproduction');assert run['returncode']==0
    out=read(dest/'REPRODUCTION.json');assert out['status']=='PASS' and out['ignored_answers_read']==0;write(R/'REPRODUCTION_PORTABLE1158.json',out)
    manifest=read(R/'GENERATED_MANIFEST1158.json');known={p['path'] for p in manifest['files']}
    for p in sorted(G.rglob('*')):
        if p.is_file() and str(p.relative_to(ROOT)) not in known:assert 'eye' not in p.name.lower();manifest['files'].append(pin(p))
    manifest['files'].sort(key=lambda p:p['path']);manifest['total_bytes']=sum(p['bytes'] for p in manifest['files']);manifest['regeneration']='python scripts/m98_1158_reproduce.py --destination generated/m98_1158/reproduction_NEW; reads committedREPRODUCTION_RECIPES1158, authenticates/fetches missing public books, needs noignoredanswerfiles and never importsEyes.';write(R/'GENERATED_MANIFEST1158.json',manifest)
    note=ROOT/'notes/MARATHON98_20261107.md';s=note.read_text();s=s.replace('Synthetic reproduction (new destination only):','Synthetic reproduction (new destination only; committed recipes, no ignored answer files required; missing public books are fetched and hash-checked):')
    s=s.replace('Independent clean-directory reconstruction passes 18 packets / 18,486 characters.','Independent clean-directory reconstruction passes 18 packets / 18,486 characters. A second portable check reconstructs all 18 packets from committed seeds/window recipes without reading ignored answer files.');note.write_text(s)
    clock('stage5_portable_reproduction_complete',packets=len(out['rows']),characters=sum(r['characters'] for r in out['rows']));checkpoint('stage5 portable reconstruction from committed recipes without ignored answers')
if __name__=='__main__':main()
