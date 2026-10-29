"""Independent finite witnesses for the predeclared >=69 closure predicate.

This never supplies an exact closure count. Original capped receipts remain
unchanged. Each counted witness is a distinct lexical length<=8 elementary
cycle with zero net offset and nonempty timed interval, the frozen definition.
"""
import json,time
from t01_tracker_followup_20261029 import *
def certificate(H,S,threshold=69):
    edges=[];adj=[[] for _ in S]
    for k,h in enumerate(H):
        i,j,s,t,L=h['i'],h['j'],h['start'],h['other_start'],h['length']
        for a,b,l,r,d in [(i,j,s,s+L,t-s),(j,i,t,t+L,s-t)]:
            adj[a].append(len(edges));edges.append((a,b,l,r,d))
    order=sorted(range(len(H)),key=lambda k:str(2*k)+',');ranks={k:r for r,k in enumerate(order)}
    witnesses=[];began=time.monotonic();visits=0
    def dfs(start,cur,used,lo,hi,shift,first,path):
        nonlocal visits
        visits+=1
        if visits%1024==0 and time.monotonic()-began>3:raise TimeoutError('certificate cap')
        for ei in adj[cur]:
            if path and ei//2!=first//2 and ranks[ei//2]<ranks[first//2]:continue
            if not path and ei%2:continue
            a,b,l,r,d=edges[ei];low=max(lo,l-shift);high=min(hi,r-shift)
            if low>=high:continue
            if b==start:
                if not path or ei//2==first//2 or shift+d or len(path)+1>8:continue
                witnesses.append(dict(edges=path+[ei],start=start,lo=low,hi=high))
                if len(witnesses)>=threshold:return True
            elif b not in used and len(path)+1<8 and (not path or ranks[ei//2]>ranks[first//2]):
                if dfs(start,b,used|{b},low,high,shift+d,first if path else ei,path+[ei]):return True
        return False
    try:
        for s in range(len(S)):
            if dfs(s,s,{s},0,len(S[s]),0,-1,[]):break
        status='CERTIFIED' if len(witnesses)>=threshold else 'INCOMPLETE'
    except TimeoutError:status='UNKNOWN'
    # Independent replay, including uniqueness and the frozen representative.
    sequences=set()
    for w in witnesses:
        p=w['edges'];assert 2<=len(p)<=8 and len(set(e//2 for e in p))==len(p)
        assert p[0]%2==0 and ranks[p[0]//2]==min(ranks[e//2] for e in p)
        assert tuple(p) not in sequences;sequences.add(tuple(p))
        cur=w['start'];nodes={cur};shift=0;lo=0;hi=len(S[cur])
        for pos,ei in enumerate(p):
            a,b,l,r,d=edges[ei];assert a==cur
            lo=max(lo,l-shift);hi=min(hi,r-shift);shift+=d;cur=b
            if pos<len(p)-1:assert cur not in nodes;nodes.add(cur)
        assert cur==w['start'] and shift==0 and lo<hi and lo==w['lo'] and hi==w['hi']
    return dict(status=status,certified_lower_bound=len(witnesses),visits=visits,seconds=time.monotonic()-began,witnesses=witnesses)
def summarize_confirmation(rows):
    cohorts={id:summarize([r for r in rows if r['id']==id]) for id in ['T01','full','m8','G02']};tests=[]
    for k in STRUCT+['joint']:
        a=[r for r in rows if r['id']=='T01'];b=[r for r in rows if r['id']=='full'];ah=[joint(r) if k=='joint' else hits(r,k) for r in a];bh=[joint(r) if k=='joint' else hits(r,k) for r in b]
        valid=None not in ah+bh;alt='greater' if k=='joint' else 'two-sided'
        pv=float(fisher_exact([[ah.count(True),ah.count(False)],[bh.count(True),bh.count(False)]],alternative=alt).pvalue) if valid else None
        discord=[sum(x is True and y is False for x,y in zip(ah,bh)),sum(x is False and y is True for x,y in zip(ah,bh))]
        pairpv=float(binomtest(discord[0],sum(discord),.5,alternative=alt).pvalue) if valid and sum(discord) else 1. if valid else None
        bounds=[]
        if k=='joint':
            for aa in [ah.count(True),ah.count(True)+ah.count(None)]:
                for bb in [bh.count(True),bh.count(True)+bh.count(None)]:bounds.append(float(fisher_exact([[aa,400-aa],[bb,400-bb]],alternative=alt).pvalue))
        tests.append(dict(item=k,T01_hits=ah.count(True),full_hits=bh.count(True),T01_unknown=ah.count(None),full_unknown=bh.count(None),raw_p=pv,corrected_p=pv if k=='joint' else min(1,6*pv) if valid else None,paired_discordance=discord,paired_sign_descriptive_p=pairpv,primary_completion_p_bounds=[min(bounds),max(bounds)] if bounds else None))
    return dict(status='COMPLETE',cohorts=cohorts,tests=tests,scalar_corrected_floor=8/401,paired_sources=True,exact_capped_counts_remain_unknown=True,closure_classification='>=69 only, with independent explicit cycle witnesses where the exact counter capped; predeclared in PROTOCOL')
def main():
    clock('Stage4 before independent closure certificates')
    rows=json.loads((GEN/'confirmation_rows.json').read_text());packets=[json.loads(l) for l in (GEN/'confirmation_packets.jsonl').read_text().splitlines()];certs=[]
    for r,p in zip(rows,packets):
        if r['closures'] is not None:continue
        c=certificate(p['H'],p['S']);c.update(id=r['id'],trial=r['trial']);certs.append(c)
        if c['status']=='CERTIFIED':r['closure_certificate_lower_bound']=c['certified_lower_bound']
    put('CLOSURE_CERTIFICATES.json',dict(utc=now().isoformat(),rows=certs,rule='Original exact counts remain null. Explicit distinct cycle witnesses establish only >=69, with independent replay. No planted packet, detector, exact counter, threshold, or3s cap changed.'))
    (GEN/'confirmation_certified_rows.json').write_text(json.dumps(rows)+'\n')
    put('CONFIRMATION_CERTIFIED.json',summarize_confirmation(rows));clock('Stage4 certified threshold checkpoint')
if __name__=='__main__':main()
