print('770_VALIDATE_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common770 import *
from anatomy770 import *
import reduce770 as V
import stages770 as S
def recount(S,pt,m,hs):
 sm=slow_merge(hs);O=sum(max(h['end'] for h in w['windows'])-min(h['start'] for h in w['windows'])-max(h['end']-h['start'] for h in w['windows']) for w in sm if len(w['windows'])>1);lm=sum(w['end']-w['start'] for w in sm if len(w['windows'])>1)
 v=dict(M=len(sm),X=len(hs)-len(sm),closures_m=slow_closures(sm),sumO=O,sumLm=lm,OS=O/lm if lm else None)
 fast=metrics(hs);assert all(v[k]==fast[k] for k in v),(v,fast)
 allbad=[]
 for w in sm:
  if len(w['windows'])<2:continue
  i,j,d,s,t=[w[k] for k in ['i','j','offset','start','end']]
  for p,q in itertools.combinations(range(s,t),2):
   left=S[i][p]==S[i][q] and all(S[i][x]!=S[i][p] for x in range(p+1,q));right=S[j][p+d]==S[j][q+d] and all(S[j][x+d]!=S[j][p+d] for x in range(p+1,q))
   if left!=right:allbad.append(dict(i=i,j=j,offset=d,p=p,q=q,classification=slow_class(pt,i,j,d,p,q,0 if m=='K0' else 3)))
 fastbad=anatomy(S,pt,m,hs,verify=True)['conflicts'];assert sorted(allbad,key=canon)==sorted(fastbad,key=canon)
 return dict(metrics=v,conflict_classes=dict(collections.Counter(e['classification'] for e in allbad)),conflict_hash=digest(sorted(allbad,key=canon)))
def stage2_validate(stage='pilot'):
 clock('validation_stage2_'+stage+'_start');folder=G/stage;rs=list(rows(folder/'overhang_rows.jsonl'));active=MACHINES if stage=='pilot' else read(D/'OVERHANG_GATE.json')['active'];n=len(rs)//len(active)//len(HYP);keys={q['trial']:q for q in rows(folder/'keys.jsonl')};base=min(keys);saved={(r['index'],r['machine'],r['hypothesis']):r for r in rs};assert len(saved)==n*len(active)*len(HYP);checks=[];objects=[];chars=0;count=collections.Counter()
 for i in range(32):
  trial=base+i;s=W.source(trial,i)
  for h in HYP:
   pt,acts,fresh,ed=W.edited(s,h)
   for m in active:
    k=keys[trial]['keys'][m];ct=W.encode(k,pt,acts,fresh);r=saved[i,m,h];assert digest(ct)==r['cipher_hash'];chars+=W.physical_control(k,pt,acts,fresh,ct);count[m,h]+=1
    if i<16:
     hs=[z for z in IO.detect(ct) if z['i'] in TRIO and z['j'] in TRIO];z=recount(ct,pt,m,hs);assert all(z['metrics'][kk]==r[kk] for kk in ['M','X','sumO','sumLm','OS']);checks.append(dict(index=i,machine=m,hypothesis=h,**z))
    if i<8:
     ob=digest([s,k,pt,acts,[[b,p,v] for (b,p),v in fresh.items()],ed,ct]);assert ob==r['object_hash'];objects.append(dict(trial=trial,machine=m,hypothesis=h,object_hash=ob))
  if (i+1)%8==0:clock('validation_stage2_checkpoint',stage_name=stage,trials=i+1,characters=chars)
 assert all(n==32 for n in count.values());save('OVERHANG_'+stage.upper()+'_VALIDATION.json',dict(all_pass=True,blocks_per_cell=32,recount_blocks_per_cell=16,balanced=True,physical_characters=chars,separate759_physical=True,recounts=checks,full_object_regeneration_trials=8,objects=objects))
def census_validate():
 clock('validation_census_start');expected=read(D/'CENSUS_ALLOCATION.json')['counts'];rs=list(rows(G/'census_main.jsonl'));V.validate_rows(rs,expected);lookup={(r['trial'],r['id']):r for r in rs};source={}
 for s in rows(SAVED/'sources.jsonl'):
  if s['index']<16:source[s['source_hash']]=s
 checks=[];coverage=collections.Counter();replays=[];phys=0
 # Saved full legal keys are already in original packets (no constructor draw).
 for q in rows(SAVED/'packets.jsonl'):
  if q['id'] not in PRIMARY or q['index']>=16:continue
  ss=source[q['source_hash']];m=q['machine'];hs=IO.detect(q['S']);z=recount(q['S'],ss['pt'],m,hs);r=lookup[q['trial'],q['id']];assert z['metrics']['M']==r['M_merged'] and z['metrics']['closures_m']==r['closures_m'];checks.append(dict(trial=q['trial'],id=q['id'],**z));coverage[q['id']]+=1
  if q['index']<8:
   ct=[IO.codec(q['key'],seq) for seq in ss['pt']];assert ct==q['S'];assert all(IO.codec(q['key'],c,True)==p for c,p in zip(ct,ss['pt']));phys+=1027
   obj=digest([q['trial'],q['id'],q['stage'],q['key_hash'],q['source_hash'],ct]);assert obj==q['packet_hash'];replays.append(dict(trial=q['trial'],id=q['id'],packet_hash=obj,source_object_hash=digest(ss),key_hash=digest(q['key'])))
  if sum(coverage.values())==64:break
 assert dict(coverage)=={a:16 for a in PRIMARY};save('CENSUS_VALIDATION.json',dict(all_pass=True,recount_per_primary=16,balanced=True,checks=checks,regenerated_cipher_trials=8,physical_characters=phys,packet_replays=replays,no_new_draw=True,source_objects_read_from_saved_cohort=True))
def rebuild():
 clock('validation_empty_rebuild_start');empty=G/'empty_rebuild';empty.mkdir(exist_ok=False);proof=[]
 for stage in ['pilot','main']:
  rs=list(rows(G/('census_'+stage+'.jsonl')));expected=read(D/('CENSUS_'+stage.upper()+'_TABLES.json'))['expected'];V.validate_rows(rs,expected);z=V.tables(rs,expected);old=read(D/('CENSUS_'+stage.upper()+'_TABLES.json'));assert canon(z)==canon(old);(empty/(stage+'.json')).write_text(canon(z));label='PILOT_DESCRIPTIVE' if stage=='pilot' else merged_finalizer(z['decision']);text=V.renderer(z,label);assert text==(D/('CENSUS_'+stage.upper()+'_TABLES.md')).read_text();proof.append(dict(table='CENSUS_'+stage.upper(),n=len(rs),hash=digest(z),canonical_equal=True,renderer_equal=True))
 for stage in ['pilot']+(['overmain'] if read(D/'OVERHANG_MAIN_STATUS.json')['status']=='COMPLETE' else []):
  rs=list(rows(G/stage/'overhang_rows.jsonl'));active=MACHINES if stage=='pilot' else read(D/'OVERHANG_GATE.json')['active'];n=len(rs)//len(active)//len(HYP);z=S.over_tables(rs,n,active);assert canon(z)==canon(read(D/('OVERHANG_'+stage.upper()+'_TABLES.json')));(empty/(stage+'_over.json')).write_text(canon(z));proof.append(dict(table='OVERHANG_'+stage.upper(),n=len(rs),hash=digest(z),canonical_equal=True))
 ar=list(rows(G/'stage1/anatomy.jsonl'));z=summarize(ar);assert canon(z)==canon(read(D/'STAGE1.json')['cells']);proof.append(dict(table='STAGE1',n=len(ar),hash=digest(z),canonical_equal=True))
 pin=read(D/'SCIENCE_FREEZE.json');frozen={n:sha(D/n)==h for n,h in pin['code'].items()};assert all(frozen.values()),frozen
 save('EMPTY_REBUILD.json',dict(all_pass=True,tables=proof,input_counts_asserted_first=True,empty_directory=str(empty),frozen_code=frozen));clock('validation_empty_rebuild_complete')
if __name__=='__main__':
 if sys.argv[1]=='stage2':stage2_validate(sys.argv[2] if len(sys.argv)>2 else 'pilot')
 elif sys.argv[1]=='census':census_validate()
 elif sys.argv[1]=='rebuild':rebuild()
