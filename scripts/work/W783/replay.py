"""Reproduce the W783 counts, including every individual first contradiction.
Compute the exact relaxation by breaking the alignment at erroneous columns."""
from screen import *
from collections import defaultdict

def library():
    lib=ct.CDLL(str(TMP/'replay.dylib'))
    lib.prepare.argtypes=[ct.c_char_p]
    lib.prepare(flat(SPANS))
    lib.replay.argtypes=[ct.c_int]*6+[ct.c_char_p]*3+[ct.c_void_p]*2
    lib.tiny.argtypes=[ct.c_char_p,ct.c_char_p,ct.c_int]
    return lib

def tiny(lib):
    # All pairs of equality patterns on <=6 columns (no alphabet restriction).
    def patterns(prefix,n):
        if len(prefix)==n:
            yield bytes(prefix)
        else:
            for i in range(max(prefix,default=-1)+2):
                yield from patterns(prefix+[i],n)
    checked=0
    for n in range(1,7):
        removals=sorted(range(1<<n),key=lambda d:bin(d).count('1'))
        for x,y in it.product(patterns([],n),repeat=2):
            def ok(d):
                left=0
                for right in range(n+1):
                    if right==n or (d>>right)&1:
                        a,b=x[left:right],y[left:right]
                        if len(set(a))!=len(set(b)) or len(set(a))!=len(set(zip(a,b))):
                            return False
                        left=right+1
                return True
            want=bin(next(d for d in removals if ok(d))).count('1')
            assert lib.tiny(x,y,n)==want
            checked+=1
    return checked

def subsets(hist):
    # hist[passed bitmap] -> count, sum over all supersets of a requirement.
    at=[hist.get(i,0) for i in range(FULL+1)]
    for k in range(NCOLS):
        s=1<<k
        for i in range(FULL+1):
            if not (i&s):
                at[i]+=at[i+s]
    groups=defaultdict(list)
    for i,n in enumerate(at):
        if not n:
            groups[bin(i).count('1')].append(i)
    small=min(groups)
    minimal=groups[small]
    for key in minimal:
        assert all((mask&key)!=key for mask in hist)
        for i in range(NCOLS):
            if key>>i&1:
                assert at[key^(1<<i)]==sum(n for mask,n in hist.items() if mask&(key^(1<<i))==key^(1<<i))
    return dict(total=sum(hist.values()),pass_all=at[FULL],min_needed=small,
                smallest=[[j+1 for j in range(NCOLS) if key>>j&1] for key in minimal],
                excluded_by_size={i:len(groups[i]) for i in range(NCOLS+1)},
                min_failed=NCOLS-max((bin(i).count('1') for i in hist),default=0))

def one(lib,tag,rows,decks,orig):
    t=time.monotonic()
    hist={k:Counter() for k in ['82','83','both','legal']}
    bins={k:[Counter(),Counter()] for k in ['82','83','both','legal']}
    exact=0
    for setting,cell in zip(FAMILIES,orig['cells']):
        stop,start,width,typ=setting
        assert [cell['stop'],cell['frame'],cell['width'],cell['schedule']]==[stop,start,width,TYPES[typ]]
        raw=ct.create_string_buffer(4096*RECORD.size)
        aux=ct.create_string_buffer(4096*8)
        assert lib.replay(*setting,0,4096,bytes(decks[stop]),bytes(map(len,rows)),flat(rows),raw,aux)==4096
        if tag=='eyes':
            assert hashlib.sha256(raw.raw).hexdigest()==cell['sha256']
            exact+=4096
        legal=passes=copy_pass=bar=0
        for failures,edges,physical,bad in struct.iter_unpack('=4H',aux.raw):
            legal+=not bad
            passes+=not bad and not failures
            copy_pass+=not failures
            bar+=bad
            assert physical<=edges and bool(physical)==bool(failures)
            for k in ([str(width),'both'] if bad else [str(width),'both','legal']):
                hist[k][FULL^failures]+=1
                bins[k][0][edges]+=1
                bins[k][1][physical]+=1
        assert [legal,passes,copy_pass,bar]==[cell[k] for k in ('legal','passes','copies_only','double_total')]
    ans={k:dict(**subsets(hist[k]),edge_cuts=dict(sorted(bins[k][0].items())),
           position_lower=dict(sorted(bins[k][1].items()))) for k in hist}
    print(tag,round(time.monotonic()-t,2),[(k,b['min_needed'],len(b['smallest']),min(b['edge_cuts']),min(b['position_lower'])) for k,b in ans.items()],flush=True)
    return dict(tag=tag,profiles=ans,exact_rows=exact,seconds=time.monotonic()-t)

if __name__=='__main__':
    tic=time.monotonic()
    lib=library()
    checks=tiny(lib)
    rows=inputs()
    null_data=json.loads((OUT/'nulls.json').read_text())
    cases=[one(lib,*u,d) for u,d in zip(nulls(rows),null_data)]
    eyes=one(lib,'eyes',rows,DECKS,json.loads((OUT/'screen.json').read_text()))
    dump('breaks.json',dict(tiny=checks,eyes=eyes,nulls=cases,seconds=time.monotonic()-tic))
