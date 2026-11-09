"""Authenticated A27 v3, reconstructed from its public fixed training books."""
from m111_1233_common import *
import ast, urllib.request
import numpy as np
_MODEL=None
for path,names in [('scripts/fs1076_readability.py',{'model'}),('scripts/m74g_1014_v3.py',{'features','independent_features'})]:
    nodes=[n for n in ast.parse((ROOT/path).read_text()).body if isinstance(n,ast.FunctionDef)and n.name in names]
    exec(compile(ast.Module(body=nodes,type_ignores=[]),path,'exec'),globals())
def prepare():
    setup();clock('A27_prepare');old=read(ROOT/'results/marathon84_1073_20261105/SCORER1073.json')
    for b in old['training']:
        p=G/'books'/('TRAIN'+str(b['book'])+'.txt')
        if not p.exists():
            raw=urllib.request.urlopen(b['source'],timeout=30).read().decode('utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and z
            p.write_text(' '.join(re.sub('[^a-z]+',' ',raw[a.end():z.start()].lower()).split()))
        assert pin(p)['sha256']==b['pin']['sha256']
    model();assert pin(G/'lm27.npy')['sha256']==old['table']['sha256']
    txt=(G/'books/TRAIN11.txt').read_text();offs=list(itertools.accumulate([0]+L))[:-1];pt=[[ABC.index(c)for c in txt[1000+o:1000+o+n]]for o,n in zip(offs,L)];f=features(pt);g=independent_features(pt)
    assert all(abs(f[k]-g[k])<1e-7 and abs(f[k]-old['control'][k])<1e-7 for k in f)
    dump('A27V3_1233',dict(utc=utc(),status='PASS',rule_sha256=old['rule_sha256'],table=pin(G/'lm27.npy'),training=[pin(G/'books'/('TRAIN'+str(b['book'])+'.txt'))for b in old['training']],control=f,independent=g,report_only=True,code=pin(Path(__file__)),no_original_longjob_path_opened=True))
if __name__=='__main__':prepare()
