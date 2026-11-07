from pb1160_native import *
from pb1160_source import source
from pb1160_nulls import strict_null
if __name__=='__main__':
    books=read(R/'SOURCES1160.json')['books'];rows=[]
    for hi,d in enumerate(DESIGNS):
        seed=1160002000+hi;key=draw(d,'R2',seed);c=key['bank'][0];key=dict(bank=[(x-c)%83 for x in key['bank']],dials=[(x+c)%83 for x in key['dials']]);pt,prov=source(d,key,(ROOT/books[hi]['normalized']['path']).read_text(),seed);assert pt;ct=encode(d,key,pt)
        write(G/f'inputs/dev_{hi}.json',dict(ciphertext=ct,dials=key['dials']));write(G/f'answers/dev_{hi}.json',dict(key=key,plaintext=pt,provenance=prov))
        for ladder in ['D','C49']:
            kw=dict(dials=key['dials']) if ladder=='D' else dict(crib=[r[:49] for r in pt]);o=native(d,'R2',ct,f'dev_{hi}_{ladder}',seconds=20,**kw);row=dict(host=d['id'],ladder=ladder,status=o['status'],seconds=o.get('seconds'),nodes=o.get('nodes'),correct=sum(a==b for r,s in zip(pt,o.get('plaintext',[])) for a,b in zip(r,s)) if o['status']=='SAT' else None);rows.append(row);print(row,flush=True);write(G/f'outputs/dev_{hi}_{ladder}.json',o)
    write(R/'DEVELOPMENT1160.json',rows)
