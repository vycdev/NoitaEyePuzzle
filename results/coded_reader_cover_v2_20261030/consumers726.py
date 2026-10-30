"""Production reducers shared by the real score, pilot kills and finalizer."""
import itertools,math,statistics
from scipy.stats import binom
TARGET={'R':363,'J':111,'M':252}
FLOORS={'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25}
EDGES=((0,4),(4,8),(8,16),(16,32),(32,64))
def no_double_kill(rs):return any(r['doubles']>0 for r in rs)
def map_kill(ds):return statistics.median(ds)<-10
def band_kill(s2):return not 45<=statistics.median(s2)<=95
def floor_kill(sj,kj,p):return 2*sj<kj and p<.01
def s2(lags):return sum(lags[:32])
def occupancy(lags,opps):return [sum(lags[a:b])/sum(opps[a:b]) for a,b in EDGES]
def early_check(early):return early<=6/144
def floor_hits(r):return {f:r[f]>=v and not(f=='closures' and r['closure_status']=='UNKNOWN') and not(f=='triangle_agreements' and r['triangle_failures']) for f,v in FLOORS.items()}
def j5(hits):return all(hits.values())
def corner(r):return r['joint'] and 45<=r['S2']<=95 and early_check(r['occupancy_1_4']) and r['occupancy_5_8']>=8/144
def event(r):return r['group_corner'] and all(r[f]>=v for f,v in TARGET.items())
def event_e8(r):return bool(r['E'] and r['E8'] is not None and r['E8']<=.227)
def rjm(S,H,red):return red.repeat_map(S,H)
def paired(a,b):
    assert len(a)==len(b)
    w=sum(bool(x) and not bool(y) for x,y in zip(a,b));l=sum(bool(y) and not bool(x) for x,y in zip(a,b));n=w+l
    return dict(wins=w,losses=l,ties=len(a)-n,n=len(a),p=float(binom.sf(w-1,n,.5)) if n else 1.)
def quant(v,p):
    a=sorted(x for x in v if x is not None);return a[max(0,min(len(a)-1,math.ceil(len(a)*p)-1))] if a else None
def target_band(bands):return all(bands[f]['q025']<=v<=bands[f]['q975'] for f,v in TARGET.items())
def median_rise(early,late):return statistics.median(late)>statistics.median(early)
def null_reaches(count,above):return count>=1 and not above
def run_events(S):
    out=[]
    for i,j in itertools.combinations(range(len(S)),2):
        d=0
        while d<min(len(S[i]),len(S[j])) and S[i][d]==S[j][d]:d+=1
        t=d+1
        while t<min(len(S[i]),len(S[j])):
            if S[i][t]!=S[j][t]:t+=1;continue
            start=t
            while t<min(len(S[i]),len(S[j])) and S[i][t]==S[j][t]:t+=1
            if t-start>=13:out.append(dict(i=i,j=j,start=start,end=t,length=t-start,lag=start-d))
    return out
def mask_count(mask):return mask[:49]=='1'*24+'0'*4+'1'*4+'0'*4+'1'*13
