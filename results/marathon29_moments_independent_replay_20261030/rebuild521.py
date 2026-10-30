"""Recompute into initially empty owned storage and validate sealed consumers."""
import json,datetime
from pathlib import Path
from model521 import IDS,build
from consumer521 import verify,dumps,summary,prose
from run521 import ROOT,GEN,clock,calculate,snapshot

def main():
    clock('empty_rebuild_start'); out=GEN/'empty_rebuild';out.mkdir(exist_ok=False)
    seal=json.loads((ROOT/'INDEPENDENT_SEAL.json').read_text())
    from run521 import pin
    for path,p in seal['files'].items():assert pin(ROOT/path)==p
    old=json.loads((GEN/'snapshot.json').read_text()); fresh=snapshot();assert old==fresh
    curves=json.loads((GEN/'curves.json').read_text()); exact=json.loads((GEN/'exact.json').read_text()); rows=json.loads((ROOT/'SUMMARY.json').read_text()); erows=json.loads((ROOT/'EXACT_SUMMARY.json').read_text()); txt=(ROOT/'NUMERICAL_PROSE.txt').read_text()
    ids={(A,build(name,A)[0].tobytes()):name for name in IDS for A in (27,30)}; newf={};newe={}
    def calc(u,r,b):
        name=ids[(len(b['counts']),u.tobytes())];k=f'{name}:{b["book"]}';f,e=calculate(u,r,b);newf[k]=f;newe[k]=[str(x) for x in e];return f,e
    verify(old,curves,exact,rows,erows,txt,calc,lambda:fresh['books'])
    for filename,obj in [('snapshot.json',fresh),('curves.json',newf),('exact.json',newe),('summary.json',summary(newf,fresh['books'])),('exact_summary.json',summary(newe,fresh['books'],True))]: (out/filename).write_text(dumps(obj))
    (out/'numerical_prose.txt').write_text(prose(summary(newf,fresh['books'])))
    (ROOT/'RECONSTRUCTION.json').write_text(dumps({'status':'PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'curves':len(newf),'exact_values':sum(map(len,newe.values())),'recomputed_files':{p.name:pin(p) for p in sorted(out.iterdir())}}))
    clock('empty_rebuild_checkpoint')
if __name__=='__main__':main()
