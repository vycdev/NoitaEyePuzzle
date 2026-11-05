"""Regenerate historical SYNTHETIC packets only; no solver or Eye invocation.
Dependencies: Python3.12 and the owned generator plus frozen1061 model helpers.
Public book bytes are copied if present, otherwise fetched at recorded URLs.
This is artifact replay, not a fresh owner gate or any Eye authorization.
"""
from rt1065_common import *
from rt1065_decode import physical,plaintext,DOMAIN
import urllib.request,unicodedata,shutil,argparse

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',default=str(G/'regenerated_packets'));args=parser.parse_args();out=pathlib.Path(args.output).resolve();assert out.is_relative_to(G.resolve()) and out!=G.resolve();out.mkdir(parents=True,exist_ok=True)
    definitions=[(R,'pilot'),(R/'v2','pilot'),(R/'v3','pilot'),(R/'v3','gate')]
    source={}
    for folder,stage in definitions:
        for row in read(folder/f'{stage.upper()}_SOURCE_FREEZE1065.json')['books']:source[row['book']]=row
    for row in read(R/'SOURCES1065.json')['books']:source[row['book']]=row
    books={};source_checks=[]
    for bid,row in sorted(source.items()):
        rawpath=out/f'books/pg{bid}.txt';rawpath.parent.mkdir(parents=True,exist_ok=True)
        original=ROOT/row['raw']['path']
        if original.exists():shutil.copyfile(original,rawpath)
        else:
            with urllib.request.urlopen(row['url'],timeout=40) as f:rawpath.write_bytes(f.read())
        assert sha(rawpath)==row['raw']['sha256'],('PUBLIC_SOURCE_VERSION_CHANGED',bid)
        s=rawpath.read_bytes().decode('utf-8-sig');s=re.split(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*',s,flags=re.I|re.S)[-1];s=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',s,flags=re.I)[0]
        s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower();s=' '.join(re.sub('[^a-z]+',' ',s).split());norm=out/f'books/A27_{bid}.txt';norm.write_text(s+'\n');assert sha(norm)==row['normalized']['sha256'];books[bid]=s;source_checks.append(dict(book=bid,raw=pin(rawpath),normalized=pin(norm)))
    checks=[]
    for folder,stage in definitions:
        seal=read(folder/f'{stage.upper()}_INPUT_SEAL1065.json');ids=[b['book'] for b in read(folder/f'{stage.upper()}_SOURCE_FREEZE1065.json')['books']];name='v1' if folder==R else folder.name
        for row in seal['cases']:
            seed=row['seed'];key=random.Random(seed).randrange(DOMAIN);bid=ids[row['i']%len(ids)];text,windows=plaintext(seed,books[bid]);cipher=physical(key,text);pi=list(range(83));random.Random(seed+10000).shuffle(pi);null=[[pi[y] for y in b] for b in cipher]
            objects=dict(plant=dict(ciphertext=cipher),answer=dict(key=key,plaintext=text,book=bid,windows=windows),null=dict(ciphertext=null))
            for kind,obj in objects.items():
                p=out/f'{name}/{stage}/{kind}_{row["i"]}.json';write(p,obj);assert sha(p)==row[kind]['sha256'],(name,stage,kind,row['i']);checks.append(dict(version=name,stage=stage,i=row['i'],kind=kind,output=pin(p),matches_original=True))
    write(R/'REGENERATION_CHECK1065.json',dict(status='PASS',packets=len(checks),public_books=len(books),packet_checks=checks,source_checks=source_checks,output_root=str(out.relative_to(ROOT)),scope='Exact byte reconstruction of all historical synthetic pilot/gate plants, answers and nulls. No recovery solver, Eye input or gate authorization is invoked.'))
    print(json.dumps(dict(status='PASS',synthetic_packets=len(checks),public_books=len(books),eye_calls=0)))
if __name__=='__main__':main()
