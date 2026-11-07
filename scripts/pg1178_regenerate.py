"""Restore frozen public synthetic puzzle inputs; never imports Eye values."""
from pg1178_common import *
import shutil,urllib.request,unicodedata

def main():
    for book in read(R/'SOURCES1178.json')['books']:
        rawp=ROOT/book['raw']['path'];normp=ROOT/book['normalized']['path']
        if not rawp.exists():rawp.write_bytes(urllib.request.urlopen(book['url'],timeout=60).read())
        assert pin(rawp)==book['raw']
        if not normp.exists():
            s=rawp.read_bytes().decode('utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',s,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',s,re.I);assert a and z
            s=unicodedata.normalize('NFKD',s[a.end():z.start()].lower()).encode('ascii','ignore').decode();normp.write_text(re.sub('[^a-z]+',' ',s).strip())
        assert pin(normp)==book['normalized']
    old=ROOT/'generated/np1174'
    for suffix in ('.keys.npy','.inverse.npy','.forward.npy','.masks.json','.census.json'):
        p=G/('catalog_POLEFIX17'+suffix)
        if not p.exists() and (old/p.name).exists():shutil.copy2(old/p.name,p)
    models.catalog('POLEFIX17')
    if not (G/'np1174_native').exists():
        if (old/'np1174_native').exists():shutil.copy2(old/'np1174_native',G/'np1174_native')
        else:subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/np1174_native.cpp'),'-o',str(G/'np1174_native')],check=True,env=os.environ.copy())
    # Refuse silent binary/source drift; a changed compiler build needs a fresh
    # controls/freeze campaign, never a regrade of these historical receipts.
    check_pins()
    for filename in ('LADDER_INPUT_SEAL1178.json','GATE_INPUT_SEAL1178.json'):
        p=R/filename
        if not p.exists():continue
        for c in read(p)['cohorts']:
            ip=ROOT/c['input']['path'];ap=ROOT/c['answer']['path']
            if not(ip.exists() and ap.exists()):source.produce('POLEFIX17',c['seed'],c['book'],ip.stem)
            assert pin(ip)==c['input'] and pin(ap)==c['answer']
            if c.get('null'):
                np=ROOT/c['null']['path']
                if not np.exists():
                    seed=(1178150000 if filename.startswith('LADDER') else 1178450000)+int(ip.stem.rsplit('_',1)[1])
                    ct,cert=nulls.parent_null(read(ap)['ciphertext'],seed);write(np,dict(ct=ct,certificate=cert))
                assert pin(np)==c['null']
    print('Frozen source books, catalogue, decoder and synthetic base packets verified. No Eye packet imported.')
if __name__=='__main__':main()
