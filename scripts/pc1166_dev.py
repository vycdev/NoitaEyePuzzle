from pc1166_solver import *
from pc1166_source import source
if __name__=='__main__':
    clock('calibration_development_before');books=read(R/'SOURCES1166.json')['books'];rows=[]
    for hi,d in enumerate(DESIGNS):
        seed=1166003000+hi;key=draw(d,'R2',seed);c=key['bank'][0];key=dict(bank=[(x-c)%83 for x in key['bank']],dials=[(x+c)%83 for x in key['dials']]);pt,prov=source(d,key,(ROOT/books[hi]['normalized']['path']).read_text(),seed);assert pt;ct=encode(d,key,pt)
        write(G/f'inputs/dev{hi}.json',dict(ciphertext=ct));write(G/f'answers/dev{hi}.json',dict(key=key,plaintext=pt,provenance=prov))
        for l in ['D','C49','C24']:
            o=solve(d,ct,f'dev{hi}_{l}',seconds=20,crib=[r[:int(l[1:])] for r in pt] if l.startswith('C') else None,dials=key['dials'] if l=='D' else None);write(G/f'outputs/dev{hi}_{l}.json',o);row=dict(host=d['id'],rung=l,status=o['status'],seconds=o['total_seconds'],correct=sum(a==b for x,y in zip(pt,o.get('plaintext',[])) for a,b in zip(x,y)) if o['status']=='SAT' else None);print(row,flush=True);rows.append(row);write(R/'DEVELOPMENT1166.json',rows)
    clock('calibration_development_complete')
