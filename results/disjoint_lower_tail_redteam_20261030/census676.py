import json,time,itertools as I,collections as C
from rebuild676 import *
from floors676 import calculate
from physical676 import verify
from core652 import writers

def nullcheck(q,p):
 r=q['null_receipt'];P=r['P'];assert sorted(P)==list(range(83)) and r['proposals']==2048 and len(r['attempts'])==9 and all(1<=x<=100000 for x in r['attempts'])
 for i,(a,b) in enumerate(zip(p['S'],q['S'])):
  assert C.Counter(a)==C.Counter(b) and all(x!=y for x,y in zip(b,b[1:]))
  opening=max(lcp(a,x) for j,x in enumerate(p['S']) if i!=j);assert a[:opening+1]==b[:opening+1]
 for h in p['H']:
  for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])):assert q['S'][i][start:start+h['length']]==[P[x] for x in p['S'][i][start:start+h['length']]]
def lcp(a,b):
 for i,(x,y) in enumerate(zip(a,b)):
  if x!=y:return i
 return min(len(a),len(b))
def geometry(S,H):
 W=sorted(set(map(window,H)));pairs=list(I.combinations(W,2));shared=[(x,y) for x,y in pairs if set(x[:2])&set(y[:2])]
 return dict(canonical_windows=len(W),duplicate_records=len(H)-len(W),window_lengths=[w[4] for w in W],window_pairs=len(pairs),shared_body_pairs=len(shared),shared_body_overlapping=sum(not disjoint(x,y) for x,y in shared),disjoint_pairs=sum(disjoint(x,y) for x,y in pairs),opening_lengths=[lcp(a,b) for a,b in I.combinations(S,2)],body_opening_max=[max(lcp(a,b) for j,b in enumerate(S) if i!=j) for i,a in enumerate(S)])
def measure(q,s):
 S,H=q['S'],q['H'];assert len(S)==9 and list(map(len,S))==[98,102,117,101,136,123,118,119,113]
 for h in H:
  i,j,a,b,n=window(h);x=S[i][a:a+n];y=S[j][b:b+n];assert len(x)==len(y)==n>=24 and len(set(x))==len(set(y)) and sorted(map(list,dict(zip(x,y)).items()))==h['arrows'];assert h['distinct']==len(set(x)) and h['strength']==n-len(set(x))>=3 and h['literal_equalities']==sum(a==b for a,b in zip(x,y))<=n/4 and h['end']==a+n and h['other_end']==b+n and h['offset']==b-a
 g=index_graph(H);assert g==pair_graph(H);r={k:q[k] for k in ('id','trial','language','book','source_hash','control')};return r|dict(study=s,status='OK',**{t:g[t]['component'] for t in 'ABF'},graphs=g,floors=calculate(S,H),geometry=geometry(S,H))
def main():
 clock('census_before');assert json.loads((D/'PILOT.json').read_text())['status']=='PASS';design=json.loads((D/'DESIGN.json').read_text());allrows=[];audit={}
 for s,d in design.items():
  clock('census_'+s+'_before');started=time.monotonic();old={(r['trial'],r['id']):r for r in json.loads((OLD/'generated'/('rows_'+s+'.json')).read_text())};qs=list(load_packets(s));identities={(q['trial'],q['id']) for q in qs};expected={(t,a) for t in d['trials'] for a in d['arms']};assert len(qs)==len(identities) and identities==expected and all(not q.get('FAIL') for q in qs)
  by={};rr=[];chars=nulls=0
  for q in qs:
   key=q['trial'],q['id']
   if q['control']:nullcheck(q,by[q['trial'],q['parent_id']]);nulls+=1
   else:chars+=verify(q);by[key]=q
   row=measure(q,s)
   if row!=old[key]:
    save('DISCREPANCY.json',{'study':s,'identity':key,'fields':[k for k in row if row[k]!=old[key].get(k)]});raise AssertionError(('row mismatch',key))
   rr.append(row)
  (G/f'rows_{s}.json').write_text(json.dumps(rr,sort_keys=True,separators=(',',':'))+'\n');allrows+=rr
  audit[s]={'carriers':len(rr),'physical_characters':chars,'nulls':nulls,'seconds':time.monotonic()-started,'complete_rows_graphs_floors_geometry_match_652':True};clock('census_'+s+'_checkpoint')
 assert len(allrows)==2176
 t=time.monotonic();writers(allrows,design,G/'census_report676',reps=2000)
 save('CENSUS.json',{'status':'MEASURED','studies':audit,'report_seconds':time.monotonic()-t,'validation_pending':True});clock('census_checkpoint')
if __name__=='__main__':main()
