"""Post-seal serialized 256-row certificate fault route."""
import copy,json,time
from pathlib import Path
from production_310 import D,encode,validate,analysis,report
from route_fixture_310 import make_rows
from rebuild_310 import structure
from certificates_310 import verify
from compare_310 import compare
from fractions import Fraction
S=[[3*i+j%3 for j in range(30)] for i in range(3)];H=[]
for i,j in ((0,1),(0,2),(1,2)):
 H.append(dict(i=i,j=j,start=0,end=30,other_start=0,other_end=30,offset=0,length=30,strength=27,distinct=3,literal_equalities=0,arrows=[[3*i+k,3*j+k] for k in range(3)]))
g=structure(S,H); rows=make_rows()
for r in rows:
 r['graph']=copy.deepcopy(g);r['passages']=copy.deepcopy(H);r['fixture_bodies']=S;r['book_start']=0
 r['auxiliary']={'flatness':'0','bc':'0','T_b':'0','T_bc':'0','EW_b':0,'doubles':0,'lag_counts':r['lags']+[0]*32,'opportunities':r['opportunities']+[0]*32,'counts':[0]*5,'bin_opportunities':[0]*5,'E8':0,'marginals':[0]*4}

path=D/'certificate_fixture_256.jsonl';path.write_bytes(b''.join(encode(r) for r in rows));ref=path.read_bytes()
def reload():
 data=[json.loads(x) for x in path.read_text().splitlines()];validate(data)
 for r in data:verify(r['fixture_bodies'],r['passages'],r['graph'])
 a=analysis(data);assert len(a['tests'])==9 and 'Onset hit/miss' in report(a)
 history=[];scores=[]
 for r in data:
  h={k:r[k] for k in ('C6','E8_only','S2','b','book','early','key_trial','language','onset','source_trial','trial')};h.update(closure_status=r['graph']['closure_status'],triangle_failures=r['graph']['triangle_failures'],hits=r['hits']);history.append(h)
  scores.append({'trial':r['trial'],'id':'TB3','S2':r['S2'],'book':{'id':r['book'],'language':r['language'],'start':0},'onset':r['onset']})
 old={k:copy.deepcopy(a[k]) for k in ('tables','scalar_distributions','all_hit_intersection','unknown_and_veto','E8_sensitivity')};old['tests']={}
 for f,v in a['tests'].items():
  p=Fraction(v['p']);h=Fraction(v['holm']);old['tests'][f]={'p_reduced':{'numerator':p.numerator,'denominator':p.denominator},'holm_adjusted':{'numerator':h.numerator,'denominator':h.denominator},'reject_at_0.01':v['reject']}
 assert not compare(data,a,history,scores,old)['mismatches']
 return data
assert len(reload())==256
bad=copy.deepcopy(rows);bad[0]['graph']['closure_certificates'][0][0]=9999
path.write_bytes(b''.join(encode(r) for r in bad))
try:reload()
except (AssertionError,IndexError,KeyError):pass
else:raise AssertionError('resealed invalid closure witness accepted')
path.write_bytes(ref);assert len(reload())==256
(D/'serialized_certificate_receipt.json').write_bytes(encode({'status':'PASS','rows':256,'invalid_closure_certificate':'rejected after reload despite consistent count and status','timing':'post-first-two-seals, pre-final-freeze informed control','historical_adapter':'PASS'}))
print('serialized 256-row graph certificate corruption rejected')
