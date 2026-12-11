"""Locate errors responsible for conflicts, separately from deletions."""
import json, time, sys
from collections import Counter, defaultdict
from copy import deepcopy
from itertools import chain
import source as s
from run import score, classify, write
from audit import exact_tail
from replicate import contiguous
import replay

def endpoints():
    start=time.monotonic()
    books={x:s.corpus(x) for x in ('EN','FI')}
    rows=json.loads((s.OUT/'plant.json').read_text())
    laws=[]
    details=[]
    for r in rows:
        base,_=s.tree_source(books[r['lang']],s.derive(r['master'],'source'),'P')
        text=s.graph_copy(base,s.FULL)
        margin=[[i,x+4,j,y+4,n-8] for i,x,j,y,n in r['raw']]
        law,peak,checked=contiguous(margin,r['final'],text)
        a,b=[r['counts'][stage] for stage in ('margin','final')]
        assert b['false'] in law
        mean=sum(v*k for k,v in law.items())/sum(law.values())
        details.append(dict(master=r['master'],law=law,peak=peak,checked=checked,
                            expected=a['false']/a['pairs']-mean/b['pairs']))
        laws.append((law,b['pairs'],b['false']))
    result=dict(packets=details,tail=exact_tail(laws),
                expected=sum(d['expected'] for d in details)/len(details),seconds=time.monotonic()-start)
    write('endpoints.json',result)
    print(result['tail'],result['expected'],sum(d['checked'] for d in details),result['seconds'])

def referenced(proof):
    for a,b,(h,why,k) in proof:
        yield h
        if not isinstance(why,int): yield from referenced(why[1])

def errors(es,text):
    return es-classify(es,text)

def locate(step,w,text):
    if 'proof' in step:
        indices=sorted(set(referenced(step['proof'])))
        bad=errors(s.ties([w[i-1] for i in indices]),text)
        assert bad
        return 'composed',dict(windows=indices,errors=sorted(bad))
    clash=step['conflict']
    i,j,d=clash['alignment']
    l,r=clash['conflict_left_clocks']
    group={e for e in s.ties(w) if (e[0],e[2],e[3]-e[1])==(i,j,d)}
    segment={(i,k,j,k+d) for k in range(l,r+1)}
    bad=errors(segment,text)
    assert bad
    if any(x[1] in (l,r) for x in bad): mode='clocks'
    elif bad&group: mode='interior'
    else: mode='gap'
    return mode,dict(alignment=[i,j,d],clocks=[l,r],errors=sorted(bad),kept_errors=sorted(bad&group),
                     union_errors=len(errors(group,text)))

def fast_audit(packet,ws):
    # All individual spans are subintervals of verified detector hits.
    clash=replay.direct([s.coordinates(w) for w in ws],packet['glyphs'])
    return {'alignments':[clash] if clash else []}

def trace(r,books,detector,events,witnesses,rep):
    master=r['master']
    counts=r if rep else r['counts']
    t,off,arms=s.twins(books[r['lang']],master)
    assert t==r['attempt']
    c,text,windows=arms[0]
    wanted=s.ties(windows)
    w=[[i,x+4,j,y+4,n-8] for i,x,j,y,n in detector(c)]
    assert score(w,text,wanted)==counts['margin']
    p=dict(lengths=s.L,glyphs=c,opening_pairs=s.PAIRS,n=83)
    mid=None
    sequence=[]
    while True:
        trial,step=s.choose_trim(p,w)
        if not step: break
        mode,why=locate(step,w,text)
        if mode=='composed':
            if mid is None: mid=score(w,text,wanted)
        else:
            assert mid is None
        lost=set(step['lost_unique_pairs'])
        bad=errors(lost,text)
        kind=('duplicate' if not lost else 'all_true' if not bad else
              'all_false' if bad==lost else 'mixed')
        record=events[mode]
        record.update([kind])
        record.update(steps=1,lost=len(lost),false=len(bad),direct=len(lost&wanted),
            true_union=int(why.get('union_errors')==0),
            occ=sum(len(x['pairs']) for x in step['removed_occurrences']))
        witnesses.setdefault(mode+'_'+kind,dict(master=master,step=len(sequence)+1,reason=why,
                            lost=sorted(lost),lost_false=sorted(bad)))
        sequence.append((mode,kind,len(lost),len(bad)))
        w=trial
    assert score(w,text,wanted)==counts['final']
    assert len(sequence)==(sum(x['steps'] for x in r['cuts'].values()) if rep else len(r['steps']))
    if rep:
        for cls in ('same-alignment','composed'):
            steps=[x for x in sequence if (x[0]=='composed')==(cls=='composed')]
            assert len(steps)==r['cuts'].get(cls,{}).get('steps',0)
            assert sum(x[2] for x in steps)==r['cuts'].get(cls,{}).get('lost',0)
            assert sum(x[2]-x[3] for x in steps)==r['cuts'].get(cls,{}).get('true',0)
    else:
        assert w==r['final']
        assert [(x[2],x[3]) for x in sequence]==[(len(x['lost']),len(x['lost'])-x['true']) for x in r['steps']]
    return dict(master=master,before=counts['margin'],middle=mid or counts['final'],after=counts['final'],
                modes=dict(Counter(x[0] for x in sequence)))

def main():
    start=time.monotonic()
    books={x:s.corpus(x) for x in ('EN','FI')}
    detector=s.Detector(s.WORK)
    s.law_free=fast_audit
    result={}
    for source in ('plant','replicate'):
        rows=json.loads((s.OUT/(source+'.json')).read_text())
        assert len(rows)==(24 if source=='plant' else 240)
        events=defaultdict(Counter)
        first={}
        packets=[trace(r,books,detector,events,first,source=='replicate') for r in rows if 'failure' not in r]
        stats={}
        for a,b in [('before','middle'),('middle','after')]:
            sums=Counter()
            for r in packets:
                x,y=r[a],r[b]
                delta=x['false']*y['pairs']-y['false']*x['pairs']
                sums.update(wins=int(delta>0),losses=int(delta<0),same=int(delta==0),
                            changed=int(x['pairs']!=y['pairs']),true_lost=x['true']-y['true'],
                            false_lost=x['false']-y['false'],left=y['false'])
            stats[b]=sums
        result[source]=dict(events=events,first=first,packets=packets,stats=stats)
        print(source,stats,events,flush=True)
    result['seconds']=time.monotonic()-start
    write('diagnose.json',result)

if __name__=='__main__':
    if 'endpoints' in sys.argv: endpoints()
    else: main()
