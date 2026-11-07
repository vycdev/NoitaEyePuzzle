"""Unchanged A27 v3 equations, report only, public training in owned storage."""
from fg1179_common import *
import ast
def defs(path,names,ns):
    nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,ast.FunctionDef)and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),"exec"),ns)
import numpy as np
import urllib.request,unicodedata
_MODEL=None
defs(ROOT/'scripts/fs1076_readability.py',{'model'},globals())
defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())
def prepare():
    old=read(ROOT/'results/free_select_1076_20261105/SCORER1076.json');rows=[]
    for bid in (11,84):
        dst=G/f'books/TRAIN{bid}.txt'
        candidates=[ROOT/f'generated/m100_1169/books/TRAIN{bid}.txt',ROOT/f'generated/sd1151/books/TRAIN{bid}.txt',ROOT/f'generated/m98_1158/books/TRAIN{bid}.txt']
        src=next((p for p in candidates if p.is_file()),None)
        expected=next(x for x in read(ROOT/'results/marathon84_1073_20261105/SCORER1073.json')['training'] if x['book']==bid)['pin']['sha256']
        if src and pin(src)['sha256']==expected:dst.write_bytes(src.read_bytes())
        elif (G/f'books/TRAIN{bid}.exact.txt').exists():dst.write_bytes((G/f'books/TRAIN{bid}.exact.txt').read_bytes())
        else:
            # Exact1073 public cache URL and lowercase-only normalization.
            url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';raw=urllib.request.urlopen(url,timeout=25).read().decode('utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and z
            text=' '.join(re.sub('[^a-z]+',' ',raw[a.end():z.start()].lower()).split());dst.write_text(text)
        assert pin(dst)['sha256']==expected,('Frozen A27 training mismatch',bid)
        rows.append(dict(book=bid,source=str(src) if src else 'publicGutenbergregeneration',normalized=pin(dst)))
    model();table=pin(G/'lm27.npy');same=table['sha256']==old['table']['sha256'];assert same
    off=list(itertools.accumulate([0]+L));txt=(G/'books/TRAIN11.txt').read_text();pt=[[ABC.index(c) for c in txt[1000+off[b]:1000+off[b]+n]] for b,n in enumerate(L)];a=features(pt);b=independent_features(pt);assert all(abs(a[k]-b[k])<1e-7 for k in a)
    write(R/'READABILITY1179.json',dict(status='PASS',rule_sha256=old['rule_sha256'],table=table,table_equals_historical=same,training=rows,control=a,independent=b,report_only=True,code=[pin(ROOT/'scripts/fs1076_readability.py'),pin(ROOT/'scripts/m74g_1014_v3.py')]))
def score(pt):
    a=features(pt);b=independent_features(pt);assert all(abs(a[k]-b[k])<1e-7 for k in a);return a
if __name__=='__main__':prepare()
