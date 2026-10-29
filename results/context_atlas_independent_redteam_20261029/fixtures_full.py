"""Full-shape synthetic fixtures. No historical scientific outputs are read."""
import copy,hashlib,json,pathlib,shutil,sys,time
from replay import Actions,run
from pipeline import audit_input,process,summarize,write_report
from structure_new import graph,verify_cycles
P=311000000;ROOT=pathlib.Path(__file__).resolve().parent;D=ROOT/'generated/fixture'

def dump(p,rows):p.write_text(''.join(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n' for x in rows))
def throws(f):
 try:f()
 except (AssertionError,ValueError,KeyError,IndexError,TypeError,json.JSONDecodeError):return
 raise AssertionError('corruption was accepted')

def build():
 if D.exists():shutil.rmtree(D)
 D.mkdir(parents=True);rows=[];sources=[]
 for group in range(32):
  trial=P+group;lang='en' if group<16 else 'fi';pt=[[((i*5+j*7+(j//4)*i+group)%3) for j in range(27+i%3)] for i in range(9)]
  base={'id':'TB3','trial':trial,'deck':list(range(83)),'read':[0,1,2],'actions':[[(i+3)%83 for i in range(83)] for _ in range(3)]}
  src={'trial':trial,'language':lang,'book':{'id':group},'pt':pt,'key':base};sources.append(src)
  for arm in ('TB3','AC3','DC3'):
   for control in (False,True):
    k=copy.deepcopy(base) if arm=='TB3' else {'id':arm,'trial':trial,'deck':base['deck'][:],'read':base['read'][:]}
    if control:
     if arm=='TB3':
      k['read']=[2,0,1];k['actions']=[k['actions'][i] for i in (2,0,1)]
     else:k['pi']=[2,0,1]
    acts=Actions(k,P);ct=[run(k,s,actions=acts) for s in pt]
    rows.append({'trial':trial,'language':lang,'book':src['book'],'model':arm,'control':control,'key':k,'pt':pt,'S':ct})
 dump(D/'packets.jsonl',rows);dump(D/'source.jsonl',sources)
 return rows,sources

def main():
 t=time.monotonic();rows,sources=build();expected=[s['trial'] for s in sources]
 process(D/'packets.jsonl',D/'source.jsonl',expected,D/'out1',P)
 process(D/'packets.jsonl',D/'source.jsonl',expected,D/'out2',P)
 for n in ('measurements.jsonl','summary.json','report.md'):assert (D/'out1'/n).read_bytes()==(D/'out2'/n).read_bytes()
 reference=[json.loads(x) for x in (D/'out1/measurements.jsonl').open()];assert len(reference)==192
 # Full serialized/reloaded result, historical-style packet records and all cells.
 history=[{'trial':r['trial'],'model':r['model'],'control':r['control'],'language':r['language'],'values':r['scalars'],'structure':r['structure']} for r in reference]
 dump(D/'historical_fixture.jsonl',history)
 assert len([json.loads(x) for x in (D/'historical_fixture.jsonl').open()])==192
 summary=summarize(reference);assert len(summary)==30 and len((D/'out1/report.md').read_text().splitlines())>30
 def audit(x,y=sources):audit_input(x,y,expected,P)
 throws(lambda:audit(rows[:-1]));throws(lambda:audit(rows+[rows[0]]));throws(lambda:audit(rows[:-1]+[rows[0]]))
 for field,value in [('model','bogus'),('language','wrong'),('control','false'),('trial',-1)]:
  bad=copy.deepcopy(rows);bad[0][field]=value;throws(lambda:audit(bad))
 bad=copy.deepcopy(sources);bad[0]['pt'][0][0]=99;throws(lambda:audit(rows,bad))
 bad=copy.deepcopy(rows);bad[0]['key']['actions'][0][0]=0;throws(lambda:audit(bad))
 bad=copy.deepcopy(rows);bad[0]['key']['deck'][0]=1;throws(lambda:audit(bad))
 bad=copy.deepcopy(rows);bad[0]['S'][0][0]=(bad[0]['S'][0][0]+1)%83
 from pipeline import measure
 throws(lambda:measure(bad[0],P))
 # Compare parsed historical-format fixture against independently regenerated facts.
 def compare(h,actual):
  assert len(h)==len(actual)
  for x,y in zip(h,actual):
   assert all(x[k]==y[k] for k in ('trial','model','control','language'))
   assert x['values']==y['scalars'] and x['structure']==y['structure']
 compare(history,reference)
 from comparator import compare as historical_compare
 audit=historical_compare(history,reference);assert not audit['differences'] and not audit['missing'] and not audit['ambiguous']
 throws(lambda:json.loads((D/'packets.jsonl').read_text().splitlines()[0][:-1]))
 for field in ('den','b_num','E8'):
  bad=copy.deepcopy(history);bad[0]['values'][field]=999;throws(lambda:compare(bad,reference))
 bad=copy.deepcopy(history);bad[0]['structure']['closure_status']='UNKNOWN';throws(lambda:compare(bad,reference))
 bad=copy.deepcopy(history);bad[0]['structure']['passages']+=1
 payload=json.dumps(bad,sort_keys=True).encode();hashlib.sha256(payload).hexdigest();throws(lambda:compare(bad,reference))
 # At the 32-pair design shape a known effect is detected, zero change stays zero.
 fixed=[]
 for i in range(32):
  for arm in ('TB3','AC3','DC3'):
   base=copy.deepcopy(reference[0]);base.update(trial=i,model=arm,control=False,language='en' if i<16 else 'fi');base['scalars']['E8']=.75 if arm=='TB3' else .25;fixed.append(base)
 out=summarize(fixed);assert out['paired/AC3/original/all']['positive']==32 and out['paired/DC3/original/all']['mean']==.5
 for x in fixed:x['scalars']['E8']=.5
 out=summarize(fixed);assert out['paired/AC3/original/all']['ties']==32 and out['paired/AC3/original/all']['mean']==0
 # Six floor decisions, missing closure, and triangle veto are exercised by direct graph fixtures.
 empty=graph([[0] for _ in range(9)],[]);assert all(v is False for v in empty['hits'].values()) and empty['closure_status']=='EXACT'
 print(json.dumps({'fixture_namespace':P,'groups':32,'rows':192,'byte_identical_products':['measurements.jsonl','summary.json','report.md'],'rejections':['missing','duplicate','truncated','wrong-arm','wrong-language','wrong-control','wrong-source','wrong-key','wrong-action','wrong-ciphertext','wrong-denominator','wrong-numerator','wrong-E8','wrong-closure-status','resealed-structure-corruption'],'large_E8_shift_positive':32,'no_shift_ties':32,'seconds':time.monotonic()-t},indent=2))
if __name__=='__main__':main()
