"""Cross the two word choices. Compare the same words one column later."""
import json
from collections import Counter
from ctypes import c_int
from local825 import TMP
from packets import Case, insert, WINDOW
from data815 import CORE, select, model, physical, CELLS
from search import positions, extract, cap
from run import Timer, offset
from eyes import links
from screen import score, save
from audit import exact
from limits import lib, at


def fast(ct,anchors,alt=1):
    # Only existence is requested. Keep the 39 start separately if it was offered.
    cheap,full,long,where = set(),set(),set(),set()
    for a in anchors:
        if at(ct,a,35,1,alt):
            cheap.add(a)
            full.add(a)
        elif at(ct,a,35,2,alt):
            full.add(a)
        if a in full and at(ct,a,39,2,alt):
            long.add(a)
            if WINDOW in positions(ct,a,39):
                arg = b''.join(extract(ct,WINDOW,39))
                if lib.check(arg,39,alt,2,(c_int*4)()):
                    where.add(a)
    hard = bool(full and not cheap)
    aligned = {a for a in anchors if offset(a)==offset(CORE)}
    return dict(selected=bool(anchors), aligned=bool(aligned), exact=CORE in anchors,
        one=bool(cheap), two=bool(full), hard=hard, hard_aligned=hard and bool(full&aligned),
        hard_exact=hard and CORE in full, any39=bool(long), hard39=hard and bool(long),
        hard39_aligned=hard and bool(long&aligned),hard39_exact=hard and CORE in long,
        hard39_window=hard and bool(where),any_window=bool(where))


def diagnose(case,segs,i):
    tx = insert(case.base,segs)
    ct = model.encode(tx,case.key)
    anchors = select(ct)[0]
    v = fast(ct,anchors)
    audit = i<25 or v['any39']
    if audit:
        assert physical(tx,case.key)==ct and fast(ct,anchors,0)==v
    pred = [s[10] for s in segs]
    sig = links(ct)
    assert all(sig[j]==sig[k] or pred[j]!=pred[k] for j in range(4) for k in range(j))
    assert all(s[11:]==segs[0][11:] for s in segs)
    layout = len(set(sig))==3 and sig[1]==sig[2] and sig[1]==()
    v.update(audit=audit,common_left=len(set(pred))==1,three_left=len(set(pred))>=3,
             three_profiles=len(set(sig))>=3,profile_layout=layout,
             profile_event=layout and v['hard'], profile_long=layout and v['hard39'],
             profile_exact=layout and v['exact'])
    return v


def crossed(case,arm,shift):
    arms = dict(R=case.segs['related'],F=case.segs['free'])
    segs = [x[:5]+y[5:] for x,y in zip(arms[arm[0]],arms[arm[1]])]
    return [bytes([case.K-1])+z[:-1] for z in segs] if shift else segs


def run():
    t = Timer()
    cells = {}
    for lang,act in CELLS:
        label = lang+str(act)
        rows = json.loads((TMP/(label+'_1.json')).read_text())
        stats = {str(z)+a:Counter() for z in (0,1) for a in ('RR','RF','FR','FF')}
        discord = [Counter(),Counter()]
        flags = []
        for i in range(1000):
            case = Case(lang,act,i)
            bits = []
            for shift in (0,1):
                ev = {}
                for arm in ('RR','RF','FR','FF'):
                    v = diagnose(case,crossed(case,arm,shift),i)
                    if not shift and arm in ('RR','FF'):
                        info = rows[i][int(arm=='FF')]
                        for row in info[1]:
                            row[0] = tuple(map(tuple,row[0]))
                        ref = score(info)
                        assert all(v[k]==b for k,b in ref.items() if k!='legal35')
                    stats[str(shift)+arm].update(v)
                    ev[arm] = v['hard']
                    bits.append(sum((1<<j)*v[k] for j,k in enumerate(fields)))
                discord[shift][f"{int(ev['RF'])}{int(ev['FR'])}"]+=1
            flags.append(bits)
            if (i+1)%250==0:
                print(label,i+1,[v['hard'] for v in stats.values()],t.end(),flush=True)
        tests = []
        for d in discord:
            e = exact(d['10'],d['01'])
            del e['passes']
            tests.append(dict(counts=d,test=e,passes=d['10']>d['01'] and e['p']<=.01/8))
        cells[label] = dict(stats=stats,tests=tests,flags=flags)
        save('cross',dict(fields=fields,order=list(stats),cells=cells,timing=t.end()))


fields = ('selected','exact','two','one','hard','hard39','hard39_window','hard39_exact',
          'common_left','three_left','three_profiles','profile_layout','any39','any_window')


if __name__=='__main__':
    cap()
    run()
