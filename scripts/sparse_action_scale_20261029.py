"""Conditional Stage 3 driver. It cannot run unless the frozen tiny gate passes."""
from __future__ import annotations
import json
import math
import random
import statistics
from pathlib import Path
from sparse_action_run_20261029 import (ROOT, OUT, GEN, checkpoint, protocol,
    save, sha, sources, make_key, measured)
from sparse_action_verify_20261029 import encrypt


def run():
    checkpoint('stage3_before')
    if not json.loads((OUT/'SUMMARY.json').read_text())['pass']:
        save('STAGE3.json', {'status':'NOT_RUN','reason':'Stage2 gate failed',
                             'plants_generated':0})
        checkpoint('stage3_stopped')
        return
    # This is a new stage driver, not a changed solver/generator/selection rule.
    save('STAGE3_DRIVER_PIN.json', {'sha256':sha(Path(__file__)),
          'seeds':'same frozen formula at new N; m16 secondary adds 16000000',
          'before_any_scaling_instance':True})
    data=sources();rows=[];cells=[]
    sizes=[(29,3),(41,4),(59,6),(83,8)]
    for n,m in sizes:
        if checkpoint('stage3_cell_guard')>=9000-4*121:break
        results=[]
        for lang in ['en','fi']:
            for i in range(2):
                rows.append(one(n,m,lang,i,data));results.append(rows[-1])
                save('SCALING.json',rows)
        cells.append({'N':n,'m':m,'known_length':1027,'solved':sum(r['success'] for r in results),
                      'total':len(results),'capped_median':statistics.median(r['comparison_seconds'] for r in results)})
        checkpoint('stage3_after_N'+str(n))
        if sum(r['success'] for r in results)<3:break
    if cells and cells[-1]['N']==83 and cells[-1]['solved']>=3 and checkpoint('secondary_guard')<9000-1800:
        results=[]
        for lang in ['en','fi']:
            for i in range(2):
                rows.append(one(83,16,lang,i,data));results.append(rows[-1]);save('SCALING.json',rows)
        cells.append({'N':83,'m':16,'known_length':1027,'solved':sum(r['success'] for r in results),
                      'total':4,'capped_median':statistics.median(r['comparison_seconds'] for r in results)})
    good=[x for x in cells if x['solved']>=3 and x['m']!=16]
    fit=None
    if len(good)>=2:
        xs=[math.log(c['N']) for c in good];ys=[math.log(c['capped_median']) for c in good]
        xm,ym=statistics.mean(xs),statistics.mean(ys)
        slope=sum((x-xm)*(y-ym) for x,y in zip(xs,ys))/sum((x-xm)**2 for x in xs)
        fit={'model':'log median time = intercept + exponent log N; descriptive, small cells and changing m',
             'exponent':slope,'intercept':ym-slope*xm,'cells':len(good)}
    save('STAGE3.json',{'status':'COMPLETE_WITH_FIXED_STOPS','cells':cells,
                       'largest_N_3of4':max((x['N'] for x in good),default=None),'fit':fit})
    checkpoint('stage3_after')


def one(n,m,lang,i,data):
    checkpoint('stage3_before_instance')
    seed=protocol()['seed']+100000*n+(100 if lang=='fi' else 0)+i+(16000000 if m==16 else 0)
    key=make_key(n,8,m,random.Random(seed),'sparse')
    book=([1400,1342] if lang=='en' else [11940,13691])[i]
    alphabet,txt=data[book];rng=random.Random(seed+99173)
    lengths=[98,102,117,101,136,123,118,119,113,256]
    bodies=[];offsets=[]
    for length in lengths:
        start=rng.randrange(10000,len(txt)-length-10000);offsets.append(start)
        pt=[alphabet.index(c)%8 for c in txt[start:start+length]]
        bodies.append({'pt':pt,'ct':encrypt(key,pt)})
    ident=f'scale_n{n}_m{m}_{lang}{i}'
    packet={'id':ident,'N':n,'A':8,'m':m,'law':'sparse','dose':1027,'known':bodies[:-1]}
    save(f'generated/answers/{ident}.json',{'key':key,'held_pt':bodies[-1]['pt'],
          'held_ct':bodies[-1]['ct'],'book':book,'seed':seed,'source_offsets':offsets})
    path=f'generated/packets/{ident}.json';save(path,packet)
    return measured(path,'sparse',120,prefix='scale_')


if __name__=='__main__':run()
