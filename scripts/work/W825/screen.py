"""Full W815 scan. Availability, one-exchange and two-exchange masks share bit j
for a placement starting j columns before the selected anchor. No supplied anchor."""
import json
from collections import Counter
from ctypes import c_int
from local825 import TMP, OUT
from data815 import select, L, CORE, CELLS, model, physical, inputs, stream
from search import positions, extract, cap, native, verify, NONE
from run import Timer, menu, offset
from packets import Case, book, WINDOW, SEED, ARMS
from cost import decision
import limits
import vector

FIELDS = ('selected','aligned','exact','legal35','one','two','hard','hard_aligned','hard_exact',
          'any39','hard39','hard39_aligned','hard39_exact','hard39_window')


def save(name, value, root=OUT):
    path = root/(name+'.json')
    path.write_text(json.dumps(value,separators=(',',':'))+'\n')
    assert root==TMP or path.stat().st_size<2**20


def scan(ct, alt, audit=False, slow=False):
    anchors, sizes, _ = select(ct,slow)
    details = []
    for loc,span in anchors.items():
        masks = [0]*5
        for n in (35,39):
            for w in positions(ct,loc,n,reverse=not alt):
                bit = 1 << (loc[0][1]-w[0][1])
                masks[0 if n==35 else 3] |= bit
                rows = extract(ct,w,n)
                arg = b''.join(rows)
                for k in ((1,2) if n==35 else (2,)):
                    z = (c_int*4)()
                    if limits.lib.check(arg,n,alt,k,z):
                        masks[k if n==35 else 4] |= bit
                        if k==1:
                            masks[2] |= bit
                        if audit:
                            limits.certify(rows,tuple(z),k)
                        break
        assert not masks[4] or masks[2]
        details.append((loc,span,*masks))
    return sizes,details


def score(info, ref=CORE):
    _, details = info
    aligned = [row for row in details if offset(row[0])==offset(ref)]
    exact = [row for row in aligned if row[0]==ref]
    def hit(col,rows=details):
        return any(row[col] for row in rows)
    cheap, full, long = hit(3),hit(4),hit(6)
    hard = full and not cheap
    planted = any(0<=j<=11 and (row[6]>>j)&1 for row in aligned
                  for j in [row[0][0][1]-ref[0][1]+11])
    return dict(zip(FIELDS,(bool(details), bool(aligned), bool(exact), hit(2), cheap,full,
                       hard,hard and hit(4,aligned),hard and hit(4,exact), long,hard and long,
                       hard and hit(6,aligned),hard and hit(6,exact),hard and planted)))


def cost_check(ct,info,alt):
    s = score(info)
    a = {loc:span for loc,span,*m in info[1]}
    c = decision(ct,a,CORE,alt)
    assert [s[k] for k in ('selected','one','two','hard','hard39','hard_aligned')]==[
        bool(c[k]) for k in ('selected','cheap','full','hard','longer','hard_same')]


def planted(ct,cuts):
    return limits.lib.marked(b''.join(extract(ct,WINDOW,39)),39,2,(c_int*4)(*cuts))==5


def primary(alt):
    clock = Timer()
    meta = dict(alt=alt, cells={}, books={})
    for lang, act in CELLS:
        label = lang+str(act)
        b = book(lang)
        meta['books'][lang] = b.report
        if not b.ready:
            continue
        records = []
        stats = {arm:Counter() for arm in ARMS}
        for i in range(1000):
            case = Case(lang,act,i)
            trial = []
            key2 = L.W7.make_key('NC'+str(act),case.K,stream(*case.args,'key'))
            for arm in ARMS:
                tx = case.text(arm)
                ct = model.encode(tx,case.key) if alt else physical(tx,key2)
                assert all(x!=y for r in ct for x,y in zip(r[1:],r[2:]))
                assert L.shared_prefix(ct)==L.SPRE
                info = scan(ct,alt,audit=i<2)
                s = score(info)
                if i<25 or s['any39']:
                    assert ct==(physical(tx,key2) if alt else model.encode(tx,case.key))
                    if i<25 or s['hard39']:
                        cost_check(ct,info,alt)
                if arm in ('edited','shared'):
                    cuts = case.cuts if arm=='edited' else NONE
                    assert planted(ct,cuts)
                    if i<25:
                        verify(extract(ct,WINDOW,39),cuts)
                stats[arm].update(s)
                stats[arm].update(n=1, **{'p'+str(j):sum(row[j].bit_count() for row in info[1])
                                          for j in range(2,7)})
                trial.append(info)
            records.append(trial)
            if (i+1) in (10,100,250,500,750,1000):
                print(alt,label,i+1,clock.end(),[v['hard'] for v in stats.values()],flush=True)
        save(label+'_'+str(alt),records,TMP)
        meta['cells'][label] = stats
        save('route'+str(alt),dict(**meta,timing=clock.end()))
    assert clock.end()['cpu']<1800


if __name__=='__main__':
    import sys
    cap()
    primary(int(sys.argv[1]))
