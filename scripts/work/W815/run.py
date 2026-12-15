"""Fixed protocol. Run 'practice' first, then 'focus'."""
import sys
import math
import subprocess
from collections import Counter
import time, json
from data815 import ARMS, CORE, CELLS, FOURS, L, model, select, packet, physical, examples, inputs, OUT, detector
from search import NAMES, NONE, cap, extract, both, verify, direct_tables
from prepare import OLD,ROOT


def stamp():
    return subprocess.check_output(['date','-u','+%Y-%m-%dT%H:%M:%SZ'],text=True).strip()


class Timer:
    def __init__(self):
        self.began=stamp()
        self.cpu=time.process_time()
        self.t0=time.monotonic()

    def end(self):
        return dict(start=self.began,end=stamp(),cpu=round(time.process_time()-self.cpu,3),
                    elapsed=round(time.monotonic()-self.t0,3))


def counts(values):
    return dict(sorted(Counter(values).items()))


def distribution(values):
    return dict(n=len(values),ge35=sum(v>=35 for v in values),hist=counts(values))


def save(name,data):
    p=OUT/(name+'.json')
    p.write_text(json.dumps(data,indent=1)+'\n')
    assert p.stat().st_size<1024**2


def offset(loc):
    c=min(dict(loc).values())
    return tuple(sorted((p,t-c) for p,t in loc))


def evaluate(ct,stats,slow=False):
    anchors,menu,j=select(ct,slow)
    details={v:both(ct,v,stats) for v in anchors}
    peak=[max((a['maxima'][k] for a in details.values()),default=0) for k in range(3)]
    return anchors,menu,j,details,peak


def practice():
    timer=Timer()
    stats=[Counter(),Counter()]
    out={}
    for lang,act in CELLS:
        clock=Timer()
        label=lang+str(act)
        lines=[]
        redraws=Counter()
        for i in range(300):
            texts,loc,cuts,key,draws=packet(lang,act,i)
            redraws.update(dict(zip(('excerpt','packet','panels','starts'),draws)))
            entry=[i,loc,cuts]
            for arm in ARMS:
                ct=model.encode(texts[arm],key)
                assert ct==physical(texts[arm],key)
                assert all(x!=y for row in ct for x,y in zip(row[1:],row[2:]))
                if arm=='long':
                    verify(extract(ct,loc,35),cuts)
                elif arm=='short':
                    verify(extract(ct,[(p,c+3) for p,c in loc],28),NONE)
                anchors,menu,j,details,peak=evaluate(ct,stats)
                aligned=[(v,a) for v,a in details.items() if offset(v)==offset(loc)]
                delta=[v[0][1]-dict(loc)[v[0][0]] for v,a in aligned]
                entry.append([menu,peak,delta,[[list(v),anchors[v],a['maxima']] for v,a in details.items()]])
            lines.append(entry)
            if (i+1)%100==0:
                print(label,i+1,clock.end(),flush=True)
        data={}
        for slot,arm in enumerate(ARMS,3):
            values=[line[slot] for line in lines]
            data[arm]=dict(detections={name:distribution([p[k] for m,p,d,w in values])
                                      for k,name in enumerate(NAMES)},
                           no_anchor=sum(not m[-1] for m,p,d,w in values),
                           no_legal_start=sum(not any(min(c for _,c in loc)>=50 for loc,l,h in w)
                                              for m,p,d,w in values),
                           menu_total=list(map(sum,zip(*(v[0] for v in values)))),
                           planted_offsets=sum(bool(d) for m,p,d,w in values),
                           planted_covered=sum(any(0<=i<=7 for i in d) for m,p,d,w in values),
                           same_offset_ge35=sum(any(offset(v)==offset(line[1]) and x[2]>=35
                                                  for v,l,x in line[slot][-1]) for line in lines),
                           deltas=counts(i for m,p,d,w in values for i in d),
                           pair_gt_joint=sum(p[0]>p[1] for m,p,d,w in values),
                           joint_gt_full=sum(p[1]>p[2] for m,p,d,w in values))
        p=OUT/(label+'.json')
        p.write_text(json.dumps(lines,separators=(',',':'))+'\n')
        assert p.stat().st_size<1024**2
        out[label]=dict(arms=data,redraws=redraws,timing=clock.end(),file=model.receipt(p))
        print(label,[(k,v['no_anchor'],[z['ge35'] for z in v['detections'].values()])
                     for k,v in data.items()],flush=True)
    rule={k:all((v['detections'][k]['ge35']>=240 if a=='long' else v['detections'][k]['ge35']<=15)
                for cell in out.values() for a,v in cell['arms'].items()) for k in NAMES}
    save('practice',dict(cells=out,order=NAMES,arms=ARMS,
        row='index, ordered locations, cuts, then per arm [menu, maxima, anchor shifts vs plant, '
            '[[anchor, span, maxima], ...]]. Menu: intervals, groups, triangles, six-group joins.',
        stats=stats,rule=rule,timing=timer.end()))


def menu():
    # Earliest start is the boundary in a unique panel. Assign other
    # starts in ascending order of their nested ranges.
    def distinct(sizes):
        return math.prod(max(0,w-i) for i,w in enumerate(sorted(sizes)))
    def offsets(n,lo):
        return sum(distinct([L.LENS[p]-n-lo for p in ps if p!=start])
                   for ps in FOURS for start in ps)
    def places(n):
        return sum(distinct([L.LENS[p]-n-49 for p in ps]) for ps in FOURS)
    return dict(nonzero_diagonals_ge24=sum(len([d for d in range(45-L.LENS[p],L.LENS[q]-44) if d])
                                     for p,q in detector.PAIRS),
                quartet_offsets_ge28_c21=offsets(28,21),
                quartet_offsets_ge28_c50=offsets(28,50),quartet_offsets_ge35_c50=offsets(35,50),
                placements35=places(35),orders35=24*places(35),
                cuts35=[math.comb(4,j)*math.perm(35,j) for j in range(5)])


def focus():
    timer=Timer()
    stats=[Counter(),Counter()]
    source=inputs()
    for f in ('detector.py','base.py','short.py','examples.py','joint.py','flex.cpp',
              'scan.cpp','slide.cpp','all.cpp','unrestricted.py','main.py','placement.py',
              'replay.py','setup.py','flexible.py'):
        source['inputs'][str((OLD/f).relative_to(ROOT))]=model.receipt(OLD/f)
    for f in ('epochs.py','local.py','closure.py','audit.py'):
        path=OLD.parent/'W780'/f
        source['inputs'][str(path.relative_to(ROOT))]=model.receipt(path)
    save('inputs',source)
    data={}
    def one(name,ct,core,check):
        a,m,j,d,peak=evaluate(ct,stats,True)
        known=both(ct,core,stats)
        info=dict(core=core,core_result=known,menu=m,maxima=peak,triangles=sorted(j.items()),
                  hits=detector.enumerate_intervals(ct),previous=check,alignments=[])
        for v,obj in list(d.items())+[(core,known)]:
            if v in d and obj==known and v==core and len(info['alignments'])==len(d):
                continue
            cert=None
            if obj['maxima'][2]:
                where,cuts=obj['witnesses'][2]
                rows=extract(ct,where,obj['maxima'][2])
                cert=verify(rows,cuts)
                direct_tables(rows)
            info['alignments'].append(dict(loc=v,span=a.get(v),result=obj,certificate=cert))
        data[name]=info
        print(name,m,a,peak,known,flush=True)
    for i,ct,core,check in examples():
        one('FI50_'+str(i),ct,core,check)
    one('eyes',L.EYES,CORE,None)
    save('focus',dict(menu=menu(),order=NAMES,cases=data,stats=stats,timing=timer.end()))


if __name__=='__main__':
    cap()
    {'focus':focus,'practice':practice}[sys.argv[1]]()
