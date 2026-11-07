"""Rebuild synthetic packets from committed recipes, never ignored answers/Eyes.

Missing books are fetched from frozen public URLs and authenticated. Free
sources replay the recorded RNG traversal; natural sources replay offsets.
"""
from m98_1158_models import *
import argparse, urllib.request, unicodedata
def book_ready(book):
    dst=G/f'books/PG{book["book"]}.txt'
    if not dst.exists():
        raw=urllib.request.urlopen(book['url'],timeout=30).read();assert hashlib.sha256(raw).hexdigest()==book['raw_sha256']
        s=raw.decode('utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',s,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',s,re.I);assert a and z
        text=unicodedata.normalize('NFKD',s[a.end():z.start()].lower()).encode('ascii','ignore').decode();text=re.sub('[^a-z]+',' ',text).strip()
        assert hashlib.sha256(text.encode()).hexdigest()==book['normalized_sha256'];dst.write_text(text)
    assert hashlib.sha256(dst.read_bytes()).hexdigest()==book['normalized_sha256'];return dst.read_text()
def free_source(name,seed,selected_trial):
    cc,neq=union_geometry();roots=sorted(set(sum(cc,[])));relations=collections.defaultdict(list)
    for a,b in neq:relations[a].append((b,None));relations[b].append((a,None))
    for b,row in enumerate(cc):
        for t,(a,z) in enumerate(zip(row,row[1:])):relations[a].append((z,(b,t,t+1)));relations[z].append((a,(b,t+1,t)))
    rng=random.Random(seed)
    for trial in range(selected_trial):
        key=key_draw(name,seed+trial);emission={}
        for b,row in enumerate(cc):
            for t,r in enumerate(row):
                vals=[transform(key[phase(name,b,t)],x) for x in B]
                if t>=49:vals=[chart(b)[x] for x in vals]
                emission[b,t]=vals
        order=sorted(roots,key=lambda r:(-len(relations[r]),rng.random()));values={};empty=False
        for root in order:
            allowed=list(range(27))
            for nb,edge in relations[root]:
                if nb not in values:continue
                if edge is None:allowed=[a for a in allowed if a!=values[nb]]
                else:
                    b,t,s=edge;g=emission[b,s][values[nb]];allowed=[a for a in allowed if emission[b,t][a]!=g]
            if not allowed:empty=True;break
            values[root]=rng.choice(allowed)
    assert not empty;return [[values[r] for r in row] for row in cc],key
def main():
    p=argparse.ArgumentParser();p.add_argument('--destination',required=True);a=p.parse_args();dst=Path(a.destination).resolve();assert dst.is_relative_to(G.resolve()) and not dst.exists();dst.mkdir()
    recipes=read(R/'REPRODUCTION_RECIPES1158.json');books={b['book']:book_ready(b) for b in recipes['books']};rows=[]
    for r in recipes['packets']:
        if r['grammar']=='G_NAT':
            pt=[];text=books[r['book']]
            for n,offsets in zip(L,r['window_offsets']):
                row=[]
                for off in offsets:
                    width=4 if n-len(row)>=8 else n-len(row);row.extend(ABC.index(c) for c in text[off:off+width])
                assert len(row)==n;pt.append(row)
            key=r['key']
        else:pt,key=free_source(r['name'],r['source_seed'],r['selected_trial']);assert key==r['key']
        ct=independent_encode(r['name'],key,pt);out=dst/r['filename'];write(out,dict(name=r['name'],key=key,plaintext=pt,ciphertext=ct))
        assert pin(out)['sha256']==r['canonical_packet_sha256'],r['filename'];rows.append(dict(source=r['filename'],reconstructed=pin(out),characters=sum(map(len,pt))))
    write(dst/'REPRODUCTION.json',dict(status='PASS',rows=rows,Eye_imports=0,ignored_answers_read=0));print(json.dumps(dict(status='PASS',packets=len(rows),characters=sum(r['characters'] for r in rows))))
if __name__=='__main__':main()
