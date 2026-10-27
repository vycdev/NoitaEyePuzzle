"""Independent event-pair/entropy/scalar checks of marathon3 receipts.

No producer import, key fitting, broad input discovery or historical answers.
"""
import collections, hashlib, itertools, json, math, os, statistics, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/rapid_fire_marathon_3_20261027'
sys.dont_write_bytecode=True
os.environ.update(TEMP=str(OUT/'generated/tmp'),TMP=str(OUT/'generated/tmp'),PYTHONDONTWRITEBYTECODE='1')
def read(p):return json.loads((OUT/p).read_bytes())
def close(a,b):assert abs(a-b)<1e-9,(a,b)
def entropy(counts):
    n=sum(counts)
    return math.log(n)-sum(c*math.log(c) for c in counts if c)/n
def pm_table(seed):
    state=seed%2147483646+1;deck=list(range(83))
    for high in range(82,0,-1):
        state=state*16807%2147483647;j=int((high+1)*state*4.656612875e-10)
        deck[high],deck[j]=deck[j],deck[high]
    return deck

def main():
    packet=read('generated/PACKETS.json');S=packet['S'];H=packet['headers'];cut=[24,24,24,5,9,5,20,20,20]
    results={r['id']:read(r['id']+'_RESULT.json') for r in read('CATALOG.json') if r['disposition']=='RUN'}
    # Independent exhaustive event-pair representation, no indexed lookup.
    carry=[];rate=[0]*84;opp=[0]*84;offset_audits=0
    for i in range(9):
        for t in range(cut[i],len(S[i])):
            for u in range(t+1,len(S[i])):
                if u-t==83 and S[i][t]==S[i][u]:carry.append((i,t,i,u))
    for i,j in itertools.combinations(range(9),2):
        for t in range(cut[i],len(S[i])):
            for u in range(cut[j],len(S[j])):
                d=abs((len(S[i])-1-t)-(len(S[j])-1-u))
                if d<=83:opp[d]+=1;rate[d]+=S[i][t]==S[j][u]
                if abs(t-u)==83 and S[i][t]==S[j][u]:carry.append((i,t,j,u))
    for d,(hits,n) in enumerate(zip(rate,opp)):close(results['C4']['statistic']['target'][d],hits/n if n else 0)
    assert len(carry)==results['C3']['detail']['total']
    counts=collections.Counter((i,j) for i,t,j,u in carry)
    concentration=sum(q*(q-1) for q in counts.values())/(len(carry)*(len(carry)-1))
    close(concentration,results['C3']['statistic']['target'][0])
    near=sum((t+1)%26 in [0,1,25] for i,t,j,u in carry for t in [t,u])
    assert near==results['M3']['detail']['near_seam']
    for ident,offsets in [('M1',[h[0] for h in H]),('M2',[s[15] for s in S])]:
        for sign in [0,1,-1]:
            hits=n=0
            for i,j in itertools.combinations(range(9),2):
                for t in range(cut[i],len(S[i])):
                    for u in range(cut[j],len(S[j])):
                        if t+sign*offsets[i]==u+sign*offsets[j]:n+=1;hits+=S[i][t]==S[j][u]
            actual=hits/n if n else 0;detail=results[ident]['detail']
            expected=detail['baseline'] if sign==0 else detail['signed_rates'][0 if sign==1 else 1][0]
            close(actual,expected);offset_audits+=1
    for k in range(2,14):
        joint=collections.Counter((S[i][t],t%k) for i in range(9) for t in range(cut[i],len(S[i])))
        a=collections.Counter();b=collections.Counter()
        for (v,t),q in joint.items():a[v]+=q;b[t]+=q
        mi=entropy(a.values())+entropy(b.values())-entropy(joint.values())
        close(mi,results['A2']['detail']['mutual_information'][k-2])
    # Python PM shuffle + inverse table independently replays every JS literal
    # prefix and verifies the first rejected event is outside the fixed book.
    literal_events=0
    for row in read('generated/P3_TRIALS.json'):
        alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÅÄÖ' if row['A']==30 else '')+' '
        for i,res in enumerate(row['messages']):
            seed=H[i][0] if row['seedRule']=='c0' else sum(H[i]);deck=pm_table(seed)
            inv={v:j for j,v in enumerate(deck)};ct=S[i] if row['frame']=='c1' else S[i][15:]
            book={((j if row['map']=='ordinal' else ord(ch))%83):ch for j,ch in enumerate(alpha)}
            output=[]
            for t,c in enumerate(ct):
                q=(inv[c]-t-row['timing'])%83
                if q not in book:break
                output.append(book[q]);literal_events+=1
            assert ''.join(output)==res['text'] and len(output)==res['valid']
            assert (len(output)==len(ct))==res['complete']
    matrices=0
    for ident in ['C1','C2','S1']:
        f=read(f'generated/{ident}_FEATURES.json');ref=f['nulls'][:128];null=f['nulls'][128:]
        mu=[statistics.fmean(x) for x in zip(*ref)];sd=[statistics.pstdev(x) for x in zip(*ref)]
        def score(row):return max(abs(x-m)/s if s>1e-12 else 0 if abs(x-m)<1e-12 else 1e12 for x,m,s in zip(row,mu,sd))
        value=score(f['target']);p=(1+sum(score(x)>=value-1e-10 for x in null))/(1+len(null))
        close(p,results[ident]['statistic']['p']);matrices+=1
    scope=read('SCOPE.json');pins=0
    for p in scope['preserved_and_source_pins']:
        assert hashlib.sha256(Path(p['path']).read_bytes()).hexdigest()==p['sha256'],p['path'];pins+=1
    assert all(r['elapsed_awake_seconds']<=600 for r in results.values())
    assert len(results)==20
    value=dict(status='PASS',independent_lag83_carriers=len(carry),right_anchored_rate_columns=84,
        independent_offset_rates=offset_audits,entropy_MI_columns=12,literal_prefix_events=literal_events,
        independent_literal_trials=288,feature_matrix_tail_recomputations=matrices,preserved_source_pins=pins,
        idea_receipts=20,max_idea_awake_seconds=max(r['elapsed_awake_seconds'] for r in results.values()),
        note='Same-agent independent implementations; not a blind recovery gate or an independent person.')
    with (OUT/'VERIFICATION.json').open('x',encoding='utf8') as f:json.dump(value,f,separators=(',',':'));f.write('\n')
    print(json.dumps(value))
if __name__=='__main__':main()
