"""Cost/catalogue controls only; never opens actual-input packets."""
from alph967_common import *
from alph967_source import packet
from alph967_models import drawkey
from alph967_nulls import null904
from alph967_nullcheck import certcheck
ALLRULES=['T1','H2','H3','B3','L1','B2'];ROUTES=list(itertools.permutations(range(6)))
def build():
 source=(ROOT/'scripts/a27_speed946_native.py').read_text().replace('from a27_speed946_common import *','from alph967_common import *\nALLRULES=["T1","H2","H3","B3","L1","B2"];RULES=ALLRULES;ROUTES=list(itertools.permutations(range(6)))').replace("assert A==27 and rule in RULES","assert A in (26,27,29,30) and rule in RULES").replace("G/'engine.dylib'","G/'short967.dylib'")
 (ROOT/'scripts/alph967_shortnative.py').write_text(source)
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib','scripts/alph967_short.cpp','-o',str(G/'short967.dylib')],check=True)
def enc(pt,k):
 out=[];A=len(k['read'])
 for text in pt:
  D=k['deck'][:];row=[]
  for t,a in enumerate(text):
   row.append(D[k['read'][(a+sum(x+1 for x in text[max(0,t-3):t]))%A]])
   pull=k['S']if t<3 else k['actions'][text[t-3]];D=[D[p]for p in pull]
  out.append(row)
 return out
def main():
 clock('stage1_before_short_cost');build()
 from alph967_shortnative import Engine,words
 from alph967_shortref import expand
 eng=Engine();rows=[];checks=[];book=read(R/'SOURCE_FREEZE.json')['chosen'];rng=random.Random(967800000)
 write(R/'SHORT_COST_FREEZE.json',dict(alphabets=['A26','A29','A30P'],rules=ALLRULES,seed=967800000,tuple_controls_per_cell=4,cost_cap=3.,forecast='17 production calls (pilot4+gate8+null4+Eye1), plus17 independent complete censuses, at twice the slower plant/null projected call cost. Complete calls required for a trusted in-step forecast. Capped cost pilots have no demonstrated upper bound and are deferred.',files={str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('alph967_short*'))},before_generation=True))
 for aj,alpha in enumerate(['A26','A29','A30P']):
  A=len(ALPH[alpha])
  for rj,rule in enumerate(ALLRULES):
   params=[]
   for i in range(4):
    k=dict(A=A,w=[rng.randrange(A)for _ in range(6)],mul=rng.randrange(1,83),off=rng.randrange(83));ref=expand(dict(A=A,law=rule,word=k['w'],label_multiplier=k['mul'],label_offset=k['off'],counter=0,table=[]));native=eng.expanded(k,rule)
    for field in ['deck','read','S','actions']:assert ref[field]==native[field],('SHORT_CATALOGUE',alpha,rule,field)
    params.append(k)
   k=params[0];s=packet('PN',alpha,book['Finnish'if alpha=='A29'else'English'][0],967810000+1000*aj+100*rj,drawkey('PN',967820000+1000*aj+100*rj));pt=[[ALPH[alpha].index(c)for c in row]for row in s['plaintext']];ct=enc(pt,eng.expanded(k,rule));assert eng.evaluate(ct,k,rule)==pt;validate_framing(ct)
   # Pricing packet: delayed3 history need not preserve the first three symbols
   # of our cheap-machine copied units. Use the unchanged detector-only law;
   # no full18-copy hard-fact/gate credit is claimed for this cost packet.
   null,cert=null904(ct,967830000+1000*aj+100*rj);assert null is not None,cert;certcheck(ct,null,cert);samples=[]
   for label,data in [('PLANT',ct),('NULL',null)]:
    labels,st=eng.labels(data,A,rule);inp=dict(A=A,labels=labels,ciphertext=data);out=eng.search(inp,rule,[-1]*6,cap=3.);expected=out['expected_words'];tested=out['stats']['tested'];projection=out['seconds']*expected/max(1,tested)
    path=G/'outputs'/f'SHORT_{alpha}_{rule}_{label}.json';write(path,out);samples.append(dict(kind=label,label_candidates=len(labels),labels_seconds=st['seconds'],expected_words=expected,tested=tested,seconds=out['seconds'],capped=bool(out['stats']['capped']),legal=len(out['hits']),projected_full_seconds=projection,output_sha256=sha(path)))
   complete=all(not x['capped']for x in samples);forecast=34*2*max(x['labels_seconds']+x['projected_full_seconds']for x in samples)
   row=dict(alphabet=alpha,rule=rule,catalogue_tuples=4,catalogue_pass=True,samples=samples,forecast_seconds=forecast,forecast_upper_bound_demonstrated=complete,label='REQUEST_DRAFT'if not complete or forecast>=1800 else'COST_ELIGIBLE')
   rows.append(row);checks.append(dict(alphabet=alpha,rule=rule,tuple_count=4,pass_catalogue=True,known_full_text_roundtrip=True));clock('short_cost_checkpoint',alphabet=alpha,rule=rule,forecast_seconds=forecast,label=row['label'])
   if row['label']=='REQUEST_DRAFT':write(R/f'REQUEST_DRAFT_{rule}_{alpha}.json',dict(job_id=f'alphabet967_{rule}_{alpha}',status='DRAFT_ONLY_NOT_SUBMITTED',wait_for='joint_long_964_20261103 terminal collection',reason='No complete full-domain cost bound within3s pilot'if not complete else'Forecast exceeds30minute gate+Eye threshold',forecast_seconds=forecast,alphabet=ALPH[alpha],rule=rule,owner_gate='Fresh2pilot+4gate, legality-tightness before Eye; no actual Eye input in slot job.',source_and_engine_pins=sha(R/'SHORT_COST_FREEZE.json')))
 write(R/'SHORT_COST.json',dict(rows=rows,checks=checks,eye_access=False));clock('stage1_short_checkpoint')
if __name__=='__main__':stage('short_cost',main)
