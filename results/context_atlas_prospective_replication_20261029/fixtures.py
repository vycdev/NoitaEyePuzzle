"""Pre-draw saved-packet measurement fixtures; no fresh cohort is generated."""
import hashlib,json,datetime
from pathlib import Path
from itertools import combinations
P=Path(__file__).parent
ROOT=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/generated')
FILES={'confirm_packets.jsonl':'5b09b19d5a186161110146529c8820e58c90ce779bd105424292aacb67ac74a3','confirm_scores.jsonl':'8613b50eaf622423e8b4d486bb46cb828900812f21557cde12a2e62e7d6673c5'}
for name,digest in FILES.items():
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
rows=[]
with (ROOT/'confirm_packets.jsonl').open() as f:
    for line in f:
        q=json.loads(line)
        if q['id']=='TB3' and sum(r['language']==q['language'] for r in rows)<4: rows.append(q)
        if len(rows)==8:break
assert len(rows)==8 and len({q['trial'] for q in rows})==8

def divergence(a,b):
    return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def full(S):
    total=near=opportunities=early_opportunities=0
    for i,j in combinations(range(len(S)),2):
        a,b=S[i],S[j]; d=divergence(a,b); end=min(len(a),len(b))
        if not 0<d<end: continue
        for t in range(d+1,min(d+33,end)):
            opportunities+=1;early_opportunities+=t-d<=8
            total+=a[t]==b[t];near+=(t-d<=8 and a[t]==b[t])
    return total,near,opportunities,early_opportunities

def local(S,row,pos,value):
    total=near=op=eo=0
    for j in range(len(S)):
        if j==row:continue
        a,b=S[row],S[j];d=divergence(a,b);end=min(len(a),len(b))
        assert pos>d, (row,j,pos,d)
        if 0<d<end and d<pos<min(d+33,end):
            change=int(value==b[pos])-int(a[pos]==b[pos]);total+=change
            near+=change*(pos-d<=8)
    return total,near,op,eo
out=[]; fingerprints=set()
for q in rows:
    S=q['S'];before=full(S); buckets={'positive':None,'negative':None,'boundary':None,'no_effect':None}
    # Changes after every relevant divergence keep all opportunity counts fixed.
    for row in range(9):
        maxd=max(divergence(S[row],S[j]) for j in range(9) if j!=row)
        for pos in range(maxd+1,len(S[row])):
            for value in set([0,1,82]+[S[j][pos] for j in range(9) if pos<len(S[j])]):
                if value==S[row][pos]:continue
                delta=local(S,row,pos,value)
                ds=[pos-divergence(S[row],S[j]) for j in range(9) if j!=row and pos<len(S[j]) and 0<divergence(S[row],S[j])<pos]
                kind='positive' if delta[0]>0 else 'negative' if delta[0]<0 else 'no_effect' if delta[:2]==(0,0) else None
                if kind and buckets[kind] is None:buckets[kind]=(row,pos,value,delta)
                if buckets['boundary'] is None and (8 in ds or 9 in ds or 32 in ds or 33 in ds):buckets['boundary']=(row,pos,value,delta)
            if all(buckets.values()):break
        if all(buckets.values()):break
    assert all(buckets.values()),(q['trial'],buckets)
    for kind,(row,pos,value,predicted) in buckets.items():
        altered=[s[:] for s in S];old=altered[row][pos];altered[row][pos]=value
        observed=tuple(b-a for a,b in zip(before,full(altered)))
        assert observed==predicted,(q['trial'],kind,predicted,observed)
        blob=json.dumps([S,row,pos,value],separators=(',',':')).encode();fingerprint=hashlib.sha256(blob).hexdigest()
        assert fingerprint not in fingerprints;fingerprints.add(fingerprint)
        out.append(dict(trial=q['trial'],language=q['language'],kind=kind,row=row,pos=pos,old=old,new=value,predicted=predicted,observed=observed,sha256=fingerprint))
assert len(out)==len(fingerprints)==32
receipt={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS','fixtures':len(out),'packets':len(rows),'pinned_inputs':FILES,'fields':['S2','early','opportunities','early_opportunities'],'rows':out}
(P/'FIXTURES.json').write_text(json.dumps(receipt,indent=2)+'\n')
print('PASS',len(out),'distinct fixtures',[(q['trial'],q['language']) for q in rows])
