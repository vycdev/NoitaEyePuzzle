"""Fresh tail sample with no selection on truth or observed precision."""
import json, sys, time
from statistics import median
from collections import Counter
import source as s
import audit, diagnose, replay, replicate
from run import write, score

fields='master attempt windows raw_pairs margin_pairs margin_false margin_direct final_pairs final_false final_direct same_loss same_false same_steps composed_steps'.split()

def draw(master,detector,dist,books):
    lang='EN' if master%2 else 'FI'
    attempt,offsets,arms=s.twins(books[lang],master)
    c,text,windows=arms[0]
    raw=list(map(list,detector(c)))
    assert raw==dist(c)
    margin=[[i,x+4,j,y+4,n-8] for i,x,j,y,n in raw]
    p=dict(lengths=s.L,glyphs=c,opening_pairs=s.PAIRS,n=83)
    w=margin
    steps=[]
    same=0
    middle=margin
    while True:
        try:
            trial,step=s.choose_trim(p,w)
        except ValueError as exc:
            if 'No further endpoint' not in str(exc): raise
            return [master,attempt,-1],None
        if not step: break
        if 'conflict' in step:
            assert len(steps)==same
            same+=1
            middle=trial
        steps.append((w,step,trial))
        w=trial
    wanted=s.ties(windows)
    a,t,b=[score(v,text,wanted) for v in (margin,middle,w)]
    record=[master,attempt,len(w),len(s.ties(raw)),a['pairs'],a['false'],a['direct'],
            b['pairs'],b['false'],b['direct'],a['pairs']-t['pairs'],a['false']-t['false'],same,len(steps)-same]
    assert len(record)==len(fields)
    if not 18<=a['pairs']-b['pairs']<=28: return record,None
    assert text==audit.restore(books[lang],dict(master=master,offsets=offsets),windows)
    assert c==audit.circular(text,s.key(master+attempt*100000))
    for before,step,after in steps:
        replay.adjudicate(before,c,s.PAIRS,step,after)
        diagnose.locate(step,before,text)
    replay.adjudicate(w,c,s.PAIRS,None,w)
    law,peak,checked=replicate.contiguous(margin,w,text)
    assert law is None or b['false'] in law
    return record,dict(master=master,margin=a,final=b,contiguous=law,peak=peak,checked=checked)

def shard(index):
    start=time.monotonic()
    books={x:s.corpus(x) for x in ('EN','FI')}
    detector=s.Detector(s.WORK)
    dist=audit.distance_detector()
    s.law_free=diagnose.fast_audit
    rows=[]
    selected=[]
    def save():
        write('band'+str(index)+'.json',dict(fields=fields,rows=rows,selected=selected,
                                            seconds=time.monotonic()-start))
    for i in range(1200):
        if time.monotonic()-start>=2400: break
        row,extra=draw(46300001+index*1200+i,detector,dist,books)
        rows.append(row)
        if extra: selected.append(extra)
        if len(rows)%50==0:
            print(index,len(rows),len(selected),round(time.monotonic()-start,2),flush=True)
            save()
    save()

def counts(rows):
    if not rows: return dict(n=0)
    def ratio(r): return r['bad']/r['drop']
    return dict(n=len(rows),baseline=sum(r['margin_pairs'] for r in rows),
                final=sum(r['final_pairs'] for r in rows),
                lost=sum(r['drop'] for r in rows),removed_false=sum(r['bad'] for r in rows),
                left=sum(r['final_false'] for r in rows),
                direct_remaining=sum(r['final_direct'] for r in rows),
                direct_before=sum(r['margin_direct'] for r in rows),
                median_false_share=median(map(ratio,rows)),range_false_share=[min(map(ratio,rows)),max(map(ratio,rows))],
                range_left=[min(r['final_false'] for r in rows),max(r['final_false'] for r in rows)],
                precision_wins=sum(r['diff']>0 for r in rows),precision_losses=sum(r['diff']<0 for r in rows),
                high_selectivity=sum(10*r['bad']>=9*r['drop'] for r in rows),
                enough=sum(10*r['margin_false']>=9*r['drop'] for r in rows),
                feasible=sum(10*r['margin_false']>=9*r['drop'] and r['margin_false']<=r['drop']+1 for r in rows),
                compatible=sum(10*r['bad']>=9*r['drop'] and r['final_false']<=1 for r in rows),
                one_left_or_less=sum(r['final_false']<=1 for r in rows),
                mean_gain=sum(r['diff'] for r in rows)/len(rows))

def summary():
    sets=[json.loads((s.OUT/('band'+str(i)+'.json')).read_text()) for i in range(2)]
    rows=[]
    selected=[]
    failed=[]
    total=0
    for i,data in enumerate(sets):
        assert data['fields']==fields
        for j,row in enumerate(data['rows']):
            assert row[0]==46300001+i*1200+j
            total+=1
            if row[2]<0:
                failed.append(row[0])
                continue
            r=dict(zip(fields,row))
            drop=r['margin_pairs']-r['final_pairs']
            if 18<=drop<=28:
                assert r['final_pairs']>0
                rows.append(dict(r,drop=drop,bad=r['margin_false']-r['final_false'],
                        diff=r['margin_false']/r['margin_pairs']-r['final_false']/r['final_pairs']))
        for rec in data['selected']:
            if rec['contiguous'] is not None:
                rec['contiguous']={int(k):v for k,v in rec['contiguous'].items()}
            selected.append(rec)
    assert [r['master'] for r in rows]==[x['master'] for x in selected]
    # JSON serialization sorts keys. Use ascending integer order for count sampling.
    for x in selected:
        if x['contiguous']: x['contiguous']=dict(sorted(x['contiguous'].items()))
    result=dict(n=total,failed=failed,seconds=[x['seconds'] for x in sets],
          band=counts(rows),exact=counts([r for r in rows if r['drop']==23]),
          similar=counts([r for r in rows if 216<=r['margin_pairs']<=322]),
          composed=counts([r for r in rows if 2*r['same_loss']<r['drop']]),
          both=counts([r for r in rows if 216<=r['margin_pairs']<=322 and 2*r['same_loss']<r['drop']]),
          null=replicate.compare(selected,'contiguous') if any(r['contiguous'] for r in selected) else None)
    print(result)
    write('band_summary.json',result)

if __name__=='__main__':
    if sys.argv[1]=='summary': summary()
    else: shard(int(sys.argv[1]))
