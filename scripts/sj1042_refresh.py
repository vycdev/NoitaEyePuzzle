"""Pushed reservation delta, filtered before discovery; no text scoring."""
from sj1042_common import *
from sj1042_stage0 import safe,DENY
import subprocess
def main():
    clock('reservation_delta_check')
    f=read(R/'FRESHNESS1042.json');base=f['heads'][str(ROOT)]
    subprocess.run(['git','fetch','origin','main'],check=True,capture_output=True)
    head=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip()
    specs=['results']+[':(exclude,icase)*'+s+'*' for s in DENY[:4]]
    names=subprocess.check_output(['git','diff','--name-only',base,head,'--',*specs],text=True).splitlines()
    chosen=set(read(R/'RESERVATIONS1042.json')['reserved_ids']);rows=[];collisions=[]
    def visit(x,ctx=False):
        if isinstance(x,dict):
            for k,v in x.items():
                low=k.lower();visit(v,ctx or 'book' in low or low in ['used_ids','reserved_ids','sources'])
        elif isinstance(x,list):
            for v in x:visit(v,ctx)
        elif ctx and isinstance(x,int) and x in chosen:collisions.append(x)
    for rel in names:
        if not safe(rel) or '/generated/' in rel or not rel.endswith('.json'):continue
        if rel.startswith('results/salad_judge_1042_'):continue
        if not re.search('RESERV|SOURCE|BOOK|FRESHNESS|MODELS|CORPUS',Path(rel).name,re.I):continue
        raw=subprocess.check_output(['git','show',head+':'+rel])
        try:visit(json.loads(raw))
        except ValueError:continue
        rows.append(dict(path=rel,commit=head,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw)))
    p=R/'RESERVATION_DELTA1042.json'
    write(p,dict(base=base,head=head,metadata=rows,selected_book_collisions=sorted(set(collisions)),status='PASS' if not collisions else 'COLLISION',
        before_new_samples=True,filter_before_discovery=True))
    assert not collisions,('new reservation collision',sorted(set(collisions)))
    print('DELTA PASS',len(rows),'metadata files')
if __name__=='__main__':main()
