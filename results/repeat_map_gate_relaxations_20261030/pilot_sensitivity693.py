"""Controlled gate-bit effects on resampled pilot block identities, not new cipher data."""
import json,collections,datetime
from census693 import D,SRC
from analysis693 import ARMS,GATES,tables
G=D/'generated';pilot=[json.loads(x) for x in open(G/'pilot_own_rows.jsonl')];base={}
for r in pilot:base.setdefault(r['trial'],r)
assert len(base)==18
sources=list(base.values());jobs=json.load(open(SRC/'jobs.json'));trial_order=list(dict.fromkeys(j['trial'] for j in jobs));index={t:i for i,t in enumerate(trial_order)}
fixtures=[];noeffect=[]
for j in jobs:
 i=index[j['trial']];src=sources[i%18];f=0 if i%9==0 else 1<<(i%9-1)
 r={'trial':j['trial'],'id':j['id'],'language':src['language'],'book':src['book'],'source_hash':src['source_hash'],'q':True,'eligible':True,'reasons':[],'fail':0 if j['id']=='K0' else f}
 fixtures.append(r);noeffect.append(dict(r,fail=f))
z=tables(fixtures,jobs);same=tables(noeffect,jobs);expected={}
for a in ARMS[1:]:
 js=[j for j in jobs if j['id']==a];cell=z['cells']['all'][a];expected[a]={}
 for g in range(8):
  n=sum(index[j['trial']]%9==g+1 for j in js);expected[a][GATES[g]]=n;assert cell['new_E'][GATES[g]]==n
 for e,x in same['paired']['all'][a].items():assert x['01']==0 and x['10']==0 and x['difference']==0
 # The planted failures differ from the all-pass K0 on exactly the independently counted trials.
 assert z['paired']['all'][a]['E']['10']==sum(index[j['trial']]%9!=0 for j in js)
result={'status':'PASS','pilot_blocks':list(base),'balanced':{'en':9,'fi':9},'source_books':len({(r['language'],r['book']) for r in sources}),'allocated_carriers':len(fixtures),'planted_effects_new_E':expected,'identical_role_paired_differences':'exactly zero for all events and four arm comparisons','scope':'Synthetic gate-bit fixture only, using pilot block metadata and planned job-role allocation; it does not alter or estimate natural gate effects.','utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(D/'PILOT_SENSITIVITY.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
