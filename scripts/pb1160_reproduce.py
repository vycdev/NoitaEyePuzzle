"""Historical input regeneration only. No fresh gate, Eye read or Git mutation."""
from pb1160_source import *
from pb1160_nulls import strict_null

def reproduce():
    if not (G/'independent.dylib').exists():
        c=child(['clang++','-std=c++17','-O3','-dynamiclib',str(ROOT/'scripts/pb1160_detector.cpp'),'-o',str(G/'independent.dylib')],120,G/'outputs/reproduce_compile.log');assert c['returncode']==0,c
    books={b['book']:b for b in read(R/'SOURCES1160.json')['books']};dest=G/'reproduced';dest.mkdir(exist_ok=True);rows=[]
    def check_file(name,obj,expected):
        original=ROOT/expected['path']
        if original.exists():assert pin(original)==expected,expected
        p=dest/name;write(p,obj);got=pin(p);assert got['sha256']==expected['sha256'] and got['bytes']==expected['bytes'],(name,got,expected);return got
    for stage in ['pilot','gate']:
        seal=R/f'{stage.upper()}_INPUT_SEAL1160.json'
        if not seal.exists():continue
        es=read(seal)['entries']
        for e in [e for e in es if e['kind']=='plant']:
            d=next(d for d in DESIGNS if d['id']==e['host']);key=draw(d,e['bank_rung'],e['seed'])
            if e['bank_rung']=='R2':
                c=key['bank'][0];key=dict(bank=[(v-c)%83 for v in key['bank']],dials=[(v+c)%83 for v in key['dials']])
            book=books[e['book']];bp=ROOT/book['normalized']['path']
            if not bp.exists():
                import urllib.request,unicodedata
                rawtext=urllib.request.urlopen(book['url'],timeout=12).read();text=rawtext.decode('utf-8-sig');bodytext=re.split(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*',text,flags=re.S|re.I)[-1];bodytext=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',bodytext,flags=re.I)[0];normal=re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',bodytext).encode('ascii','ignore').decode().lower()).strip();bp.parent.mkdir(parents=True,exist_ok=True);bp.write_text(normal)
            assert pin(bp)==book['normalized'];pt,prov=source(d,key,bp.read_text(),e['seed']);ct=encode(d,key,pt);assert literal(d,key,pt)==ct
            tag=f"{stage}_{d['id']}_{e['bank_rung']}_{e['case']}";cp=check_file(tag+'_ciphertext.json',dict(ciphertext=ct),e['input']);ap=check_file(tag+'_answer.json',dict(key=key,plaintext=pt,provenance=prov,book=e['book'],seed=e['seed']),e['answer']);aux=check_file(tag+'_aux.json',dict(D=key['dials'],C49=[r[:49] for r in pt],C24=[r[:24] for r in pt],C12=[r[:12] for r in pt]),e['aux']);rows.append(dict(stage=stage,host=d['id'],bank_rung=e['bank_rung'],kind='plant',case=e['case'],seed=e['seed'],ciphertext=cp,answer=ap,aux=aux))
            ne=next(n for n in es if n['host']==e['host'] and n['bank_rung']==e['bank_rung'] and n['kind']=='null' and n['case']==e['case']);childct,cert=strict_null(d,ct,ne['seed'],truth=pt);np=check_file(tag+'_null.json',dict(ciphertext=childct),ne['input']);nc=check_file(tag+'_null_cert.json',cert,ne['certificate']);rows.append(dict(stage=stage,host=d['id'],bank_rung=e['bank_rung'],kind='null',case=e['case'],seed=ne['seed'],ciphertext=np,certificate=nc))
    out=G/'outputs/reproduction.json';write(out,dict(status='PASS',records=len(rows),rows=rows,Eye_reads=0,qualification='Historical deterministic input replay, never fresh validation. Recreates only this task ignored inputs and answers under generated/pb1160/reproduced. No old receipts or gate statuses overwritten; no Git calls.'))
    print(json.dumps(dict(status='PASS',records=len(rows),receipt=pin(out))))
if __name__=='__main__':reproduce()
