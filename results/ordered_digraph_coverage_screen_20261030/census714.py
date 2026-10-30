#!/Users/vycdev/eyeloop/venv/bin/python
"""Synthetic census; no Eye data. Uses archived independent physical validators."""
import json,pathlib,time,collections,hashlib,importlib.util
from instrument714 import dense,literal
from pilot714 import null_check
def corner(r,c):
 h=r['lag_counts'] if c=='644' else r['raw_hits'];o=r['opportunities'] if c=='644' else r['raw_opportunities']
 assert sum(h[:32])==r['S2']; joint=r['passages']>=18 and r['extras']>=13 and r['closures']>=69 and r['closure_status']!='UNKNOWN' and r['noncommuting']>=119 and r['triangle_agreements']>=25 and r['triangle_failures']==0
 sel=joint and 45<=sum(h[:32])<=95 and sum(h[:4])*144<=6*sum(o[:4]) and sum(h[4:8])*144>=8*sum(o[4:8])
 assert sel==r['group_corner' if c=='644' else 'C5'];return sel

P=pathlib.Path(__file__).resolve().parent;G=P/'generated';A=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030');B=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/dice_parity_lock_20261030')
def mod(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
pa=mod(A/'reused611/second599.py','physical644');pb=mod(B/'physical646.py','physical662')
def sha_obj(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
roles={'644':('R_6_3','R_6_3_NULL','K0'),'662':('DP24','DP24_NULL','K0')};lengths=[98,102,117,101,136,123,118,119,113];out=(G/'sufficient.jsonl').open('x');summary={}
for cohort,base,packets,rowsfile,jobsfile in [('644',A,A/'generated/main/packets.jsonl',A/'generated/main/rows.jsonl',A/'generated/main/jobs.json'),('662',B,B/'generated/main.jsonl',B/'generated/main_rows.json',B/'generated/main.jobs.json')]:
 t=time.monotonic();rrows=([json.loads(x) for x in rowsfile.open()] if cohort=='644' else json.loads(rowsfile.read_text()));idx={}
 for r in rrows:
  if r['id'] in roles[cohort]:
   key=(r['trial'],r['id']);assert key not in idx;idx[key]=r
 jobs=json.loads(jobsfile.read_text());jobmap={(j['trial'],j['id']):j for j in jobs if j['id'] in (roles[cohort][0],roles[cohort][2])};assert len(jobmap)==(8192 if cohort=='644' else 2048)
 protos=json.loads((B/'PROTOTYPES.json').read_text())['prototypes'] if cohort=='662' else []; groups={};seen_trials=set();current=None;n=collections.Counter(); chars=0
 def finish(group):
  if not group:return
  assert set(group)==set(roles[cohort]);assert len({q['source_hash'] for q in group.values()})==1 and len({json.dumps(q['book'],sort_keys=True) for q in group.values()})==1
  parent=group[roles[cohort][0]];null=group[roles[cohort][1]]
  if cohort=='644':null_check(parent,null)
  else:pb.verify_null(parent,null)
  n['nulls']+=1
 for line in packets.open():
  q=json.loads(line);role=q['id']
  if role not in roles[cohort]:continue
  if q['trial']!=current:
   finish(groups);assert q['trial'] not in seen_trials;seen_trials.add(q['trial']);current=q['trial'];groups={}
  key=(q['trial'],role);assert key in idx and role not in groups;r=idx[key];groups[role]=q
  parent=roles[cohort][0] if role==roles[cohort][1] else role;j=jobmap[(q['trial'],parent)]
  for field in (('stage','trial') if cohort=='644' else ('stage','trial','block','replica','source_trial')):assert q[field]==j[field]
  assert r['book']==q['book'] and r['language']==q['language'] and q['book']['language']==q['language']
  assert len(q['S'])==9 and [len(b) for b in q['S']]==lengths and all(type(v)==int and 0<=v<83 for b in q['S'] for v in b)
  if role.endswith('_NULL'):assert q['parent_id']==parent and q['control'] and not q.get('FAIL')
  else:
   assert sha_obj(q['pt'])==q['source_hash'] and sha_obj(q['key'])==q['key_hash'];assert [len(b) for b in q['pt']]==lengths
   if cohort=='662' and role=='DP24':
    matches=[p for p in protos if p['id']=='DP24' and p['A']==q['key']['A'] and p['replica']==q['replica']];assert len(matches)==1 and all(q['key'].get(k)==v for k,v in matches[0].items()) and set(q['key'])==set(matches[0])|{'D','trial'}
   chars+=(pa.verify(q) if cohort=='644' else pb.verify_original(q));n['physical']+=1
  d=dense(q['S']);assert d==literal(q['S'])
  item={'cohort':cohort,'role':role,'block':q['trial'],'language':q['language'],'book':q['book']['id'],'parent':parent if role.endswith('_NULL') else None,'corner':corner(r,cohort),**d}
  out.write(json.dumps(item,sort_keys=True,separators=(',',':'))+'\n');n[role]+=1;n[(role,q['language'])]+=1
 finish(groups)
 expected=4096 if cohort=='644' else 1024;assert len(seen_trials)==expected and all(n[r]==expected for r in roles[cohort]) and n['physical']==2*expected and n['nulls']==expected
 summary[cohort]={'blocks':len(seen_trials),'roles':{r:{lang:n[(r,lang)] for lang in ('en','fi')} for r in roles[cohort]},'physical_originals':n['physical'],'nulls':n['nulls'],'physical_characters':chars,'seconds':time.monotonic()-t}
 del groups,idx,rrows
out.close();print(json.dumps(summary,sort_keys=True,indent=2))
