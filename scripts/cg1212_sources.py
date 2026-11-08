"""Reserve fresh tail puzzle seeds and public books before generating plants."""
import ast, hashlib, json, pathlib, re, subprocess, urllib.request
from cg1212_run import ROOT,R,G,read,write,pin,clock

def books(x):
    if isinstance(x,dict):
        if 'book' in x: yield x['book']
        for k,v in x.items():
            if k!='excluded_books': yield from books(v)
    elif isinstance(x,list):
        for v in x: yield from books(v)

def prepare():
    clock('tail_reservations_before')
    subprocess.run(['git','fetch','origin'],check=True)
    # Read only named reservation/source metadata, never other lanes' bulk.
    paths=['results/basepre_1206_20261108/RESERVATIONS1206.json',
        'results/basepre_1206_20261108/LONG_DECODER_FREEZE1206.json',
        'results/basepre_1206_20261108/SOURCES1206.json',
        'results/skelr3_1208_20261108/SOURCES1208.json',
        'results/skelr_1205_20261108/GATE_SOURCES1205.json',
        'results/skelr3_1208_20261108/DECODER_FREEZE1208.json',
        'results/m1red_1210_20261108/FREEZE_JOB1210.json',
        'results/m1red_1210_20261108/basepre/SOURCES1206.json',
        'results/m1red_1210_20261108/PILOT_FREEZE1210.json',
        'results/rgate_1199_20261108/RESERVATIONS1199.json',
        'results/marathon107_1211_20261108/RESERVATIONS1211.json',
        'results/marathon107_1211_20261108/SOURCES1211.json']
    audit=[];used=set()
    for p in paths:
        raw=subprocess.check_output(['git','show','origin/main:'+p]);x=json.loads(raw);bb=list(books(x));used.update(bb)
        audit.append(dict(path=p,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),active_books=sorted(set(bb),key=str)))
    chosen=[dict(book=2852,language='EN',role='plant'),dict(book=13745,language='FI',role='plant')]
    assert not {x['book']for x in chosen}&used
    plan=dict(name='TAIL_PLAN1212',seed_range=[1212100000,1212199999],A30=dict(seeds=[1212100000,1212100001],null_seed=1212150000,arms=['S2','R'],cap=1800),M16=dict(seeds=[1212100100,1212100101],arm='S2',cap=1800),books=chosen,reservations=audit,scope='New draws and book-disjoint from active1206/1208/1210/1211 reservations, not globally unseen texts. Same two source books across tail hosts, distinct seeds. Historical excluded-book lists are not active reservations.',success='Diagnostic only, no gate or Eye verdict changes; all outputs per panel sealed before answers; capped plants UNKNOWN.',source_law=pin(ROOT/'scripts/rg1199_sources.py'))
    assert not (R/'TAIL_PLAN1212.json').exists();write(R/'TAIL_PLAN1212.json',plan)
    out=[]
    for x in chosen:
        b=x['book'];url=f'https://www.gutenberg.org/cache/epub/{b}/pg{b}.txt'
        p=G/f'books/PG{b}.raw.txt';p.parent.mkdir(exist_ok=True)
        p.write_bytes(urllib.request.urlopen(url,timeout=45).read())
        raw=p.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and z
        header=raw[:a.start()];assert ('English'if x['language']=='EN'else'Finnish') in re.search(r'^Language:\s*(.+)',header,re.M)[1]
        bp=G/f'books/PG{b}.body.txt';bp.write_text(raw[a.end():z.start()])
        out.append(x|dict(title=re.search(r'^Title:\s*(.+)',header,re.M)[1],raw=pin(p),body=pin(bp),url=url))
    write(R/'TAIL_SOURCES1212.json',dict(books=out,source_law='Unchanged1183/1199 segmented word-boundary source, tree/mask/copy law.'))
    print(json.dumps(dict(status='PASS',books=[(x['book'],x['title'])for x in out])))

if __name__=='__main__':prepare()
