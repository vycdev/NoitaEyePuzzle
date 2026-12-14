"""W713 exposure, boundary receipts, and 99 paired control menus."""
import argparse
from collections import Counter
import hashlib
from random import Random
from time import perf_counter

import field
import frames
import replay


def fingerprint(y,canonical=False):
    remap = {}
    return hashlib.sha256(bytes([remap.setdefault(v,len(remap)) if canonical else v
                                 for z in y for v in z])).hexdigest()


def key(machine):
    name,f,u = machine
    return name+'_'+f+'_U'+str(u)


def profile(y,detail):
    cells = {}
    for spec in field.MENU:
        r,evidence = field.screen(y,*spec,detail=detail)
        replay.check(y,spec,evidence)
        r['explicit'] = sorted(evidence)
        q,a,b,mode = spec
        if q==3 and (a or b)==2:
            alias = cells[(3,-a%3,-b%3,mode)]
            assert r==alias
        cells[spec] = r
    return cells


def menu(bases, msgs, detail):
    result, info, rows = {},{},[]
    for name,f,u in frames.MACHINES:
        machine = key((name,f,u))
        y,bad = frames.packet(bases[name],f,u,msgs)
        meta = dict(top=frames.initial(bases[name],f)[0],forbidden=bad)
        info[machine] = meta
        result[machine] = {}
        if bad:
            rows.extend([None]*len(field.MENU))
            continue
        meta.update(support=len(set().union(*map(set,y))),hash=fingerprint(y),
                    pattern=fingerprint(y,True),n=sum(map(len,y)))
        for spec,r in profile(y,detail).items():
            result[machine]['_'.join(map(str,spec))] = r
            z = r['full']
            rows.append([r['first'],z['dim'],z['largest'],z['pairs'],r['tried']])
    return info,result,rows


def summary(rows):
    valid = [r for r in rows if r]
    return dict(top=len(rows)-len(valid),pass_count=sum(r[0] is None for r in valid),
                cap=sum(r[0]=='UNKNOWN' for r in valid),
                latest=max((r[0] for r in valid if type(r[0]) is int),default=0),
                dim=max((r[1] for r in valid),default=0),tried=sum(r[-1] for r in valid))


def main(null):
    start = perf_counter()
    msgs = frames.inputs()
    bases = frames.decks()
    if not null:
        info,result,rows = menu(bases,msgs,True)
        s = summary(rows)
        print(s)
        for k,r in result.items():
            print(k,info[k]['support'],info[k]['pattern'][:12],
                  [(c,v['first'],v['full']['dim'],v.get('loss',{}).get('status')) for c,v in r.items()
                   if not c.startswith('3_2')])
        frames.save('eye.json',dict(inputs=frames.file_hashes([frames.MSG,frames.TRI,frames.LIB,frames.DEAL]),
                    info=info,cells=result,summary=s,seconds=round(perf_counter()-start,3)))
    else:
        rng = Random(713)
        data = []
        stats = []
        for i in range(1,100):
            idx = list(range(74))
            rng.shuffle(idx)
            decks = {k:[d[j] for j in idx]+d[74:] for k,d in bases.items()}
            info,_,rows = menu(decks,msgs,False)
            stats.append(summary(rows))
            data.append(dict(rows=rows,info=info))
            if i%10==0 or i in (1,99):
                print(i,round(perf_counter()-start,3),stats[-1],flush=True)
        for k in ('latest','pass_count','dim','top','cap'):
            print(k,Counter(s[k] for s in stats))
        frames.save('heads.json',dict(machines=list(map(key,frames.MACHINES)),specs=field.MENU,
                    fields=['first','dim','largest','pairs','tried'],data=data,stats=stats,
                    seconds=round(perf_counter()-start,3)))


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--null',action='store_true')
    main(parser.parse_args().null)
