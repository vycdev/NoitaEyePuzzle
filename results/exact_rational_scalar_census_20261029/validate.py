import collections,json,math,sys
from fractions import Fraction as F
from pathlib import Path
from census import R,G,REF,FLOAT,rank,rank_alt,pack,packets,direct,compute,stamp,pins,digest,export_tables,verify_table

def physical(q):
 # Independent label-to-position replay of manifest-named marathon13/independent.py codec.
 k=q['key'];typ=k.get('id',q['id']);out=[]
 for seq in q['S']:
  pos={v:i for i,v in enumerate(k['deck'])};history=[];recent=[];pending=[-1]*4;plain=[]
  for face in seq:
   sites=k['read'][:]
   if typ=='TS4':
    for a in history:sites=[k['fast'][a][p] for p in sites]
   banned=recent[:] if typ=='HG4' else recent[-1:]
   for x in banned:
    p=pos[x]
    if p in sites:
     t=next(t for t in range(83) if t not in sites and all(pos[v]!=t for v in banned));y=next(y for y in pos if pos[y]==t);pos[x],pos[y]=t,p
   a=sites.index(pos[face]);plain.append(a);pull=k['S'] if typ=='D4' else k['actions'][a];inverse={old:new for new,old in enumerate(pull)};pos={x:inverse[p] for x,p in pos.items()}
   if typ=='D4':
    old=pending.pop(0);pending.append(a)
    if old>=0:
     for x,y in k['pairs'][old]:pos={v:y if p==x else x if p==y else p for v,p in pos.items()}
   history=(history+[a])[-4:];recent=(recent+[face])[-4:]
  out.append(plain)
 return out

def verify_export(path,expected):
 try:
  data=json.loads(Path(path).read_text())
  return 'PASS' if data==expected else 'DISCREPANCY'
 except (OSError,ValueError):return 'INCOMPLETE'
def writer_tests():
 p=G/'fixture.json'; base={'uid':'synthetic','rank':rank([F(0),F(1),F(2)],F(1)),'reference':[1,1]};p.write_text(json.dumps(base));assert verify_export(p,base)=='PASS'
 for name,change in [('identity',{'uid':'bad'}),('count',{'rank':{**base['rank'],'lower':4}}),('numerator',{'rank':{**base['rank'],'lower_add_one':[2,4]}}),('reference',{'reference':[2,1]})]:
  bad={**base,**change};p.write_text(json.dumps(bad));assert verify_export(p,base)=='DISCREPANCY',name
 p.unlink();assert verify_export(p,base)=='INCOMPLETE'
 rows={'synthetic':[{'flatness':F(1),'b':F(1),'C6':F(1),'S2':F(1)},{'flatness':F(2),'b':F(2),'C6':F(2),'S2':F(2)}]}
 table=export_tables(rows,p);assert verify_table(p,rows)=='PASS'
 for name in ('lower','equal','upper','lower_add_one','upper_add_one','reference','n'):
  bad=json.loads(json.dumps(table));cell=bad['synthetic']['mathematical']['b'];cell[name]=[99,1] if isinstance(cell[name],list) else 99;p.write_text(json.dumps(bad));assert verify_table(p,rows)=='DISCREPANCY',name
 bad={'wrong_identity':table['synthetic']};p.write_text(json.dumps(bad));assert verify_table(p,rows)=='DISCREPANCY'
 p.unlink();assert verify_table(p,rows)=='INCOMPLETE'
 (R/'WRITER_TESTS.json').write_text(json.dumps({'PASS':'PASS','missing':'INCOMPLETE','identity':'DISCREPANCY','count':'DISCREPANCY','numerator':'DISCREPANCY','reference':'DISCREPANCY'},indent=2)+'\n')

def main():
 stamp('before_validation');pins(); seal=json.loads((R/'SEAL.json').read_text());assert all(digest(p)==h for p,h in seal.items())
 records={x['uid']:x for x in map(json.loads,(G/'ROWS.jsonl').open())};assert len(records)==3200
 oldpath=next(x['path'] for x in json.loads((R/'ALLOWLIST.json').read_text()) if x['path'].endswith('/RESCORED.jsonl'));old={x['uid']:x for x in map(json.loads,open(oldpath))};p201=next(x['path'] for x in json.loads((R/'ALLOWLIST.json').read_text()) if x['path'].endswith('/canonical_census_fold_redteam_20261029/generated/ROWS.jsonl'));other={x['uid']:x['score'] for x in map(json.loads,open(p201))};assert set(records)==set(old)==set(other)
 rows=collections.defaultdict(list);maxerr=collections.defaultdict(float);changes=[];unexpected=[]
 for u,x in records.items():
  co=x['cohort'];vals={k:F(*v) for k,v in x['scalars'].items() if k!='opportunities'};rows[co].append(vals)
  if x['language']!=old[u]['language'] or (x['book']['id'] if isinstance(x['book'],dict) else x['book'])!=old[u]['book']:unexpected.append([u,'identity'])
  for field,v in vals.items():
   for source,saved in [('172',old[u]),('201',other[u])]:
    delta=abs(float(v)-saved[field]);maxerr[field]=max(maxerr[field],delta)
    if delta>1e-9:unexpected.append([u,source,field,delta])
    if field in REF['mathematical']:
     ref=REF['mathematical'][field];actual=(v<ref,v==ref,v>ref); legacy=(saved[field]<FLOAT[field],saved[field]==FLOAT[field],saved[field]>FLOAT[field])
     if actual!=legacy:changes.append({'uid':u,'source':source,'field':field,'fraction':pack(v),'exact_relation':actual,'float_relation':legacy,'reason':'exact mathematical tie or rounded published reference' if v==ref else 'binary float comparison against rounded reference'})
 tables=json.loads((G/'TABLES.json').read_text()); assert verify_table(G/'TABLES.json',rows)=='PASS'; rank_changes=[]
 for co,rr in rows.items():
  for mode,refs in REF.items():
   for field,ref in refs.items():
    v=[x[field] for x in rr]; assert tables[co][mode][field]==rank_alt(v,ref)
  for field,ref in REF['mathematical'].items():
   exact=tables[co]['mathematical'][field]
   for src,data in [('172',old),('201',other)]:
    v=[data[u][field] for u,x in records.items() if x['cohort']==co];legacy={'lower':sum(x<FLOAT[field] for x in v),'equal':sum(x==FLOAT[field] for x in v),'upper':sum(x>FLOAT[field] for x in v)}
    if any(exact[k]!=legacy[k] for k in legacy):rank_changes.append({'cohort':co,'field':field,'source':src,'exact':{k:exact[k] for k in legacy},'legacy':legacy})
 witnesses={x['uid'] for x in json.loads(Path('results/canonical_census_fold_redteam_20261029/RANK_WITNESS_201.json').read_text())['witnesses']}
 done=set();wcheck=set()
 for u,q in packets():
  co=u.rsplit('|',1)[0]
  if co not in done or u in witnesses:
   if physical(q)!=q['pt'] or direct(q)!=compute(q):unexpected.append([u,'codec or independent arithmetic'])
   done.add(co)
   if u in witnesses:wcheck.add(u)
 assert len(done)==19 and len(wcheck)==5
 result={'status':'DISCREPANCY' if unexpected else 'PASS','rows':len(records),'cohorts':len(rows),'max_abs_error':dict(maxerr),'independent_rank_tables':len(rows),'physical_cohorts':len(done),'physical_witnesses':len(wcheck),'unexpected':unexpected,'relation_changes':changes,'rank_changes':rank_changes}
 (R/'VALIDATION.json').write_text(json.dumps(result,indent=2)+'\n');stamp('validation_checkpoint',status=result['status']);print(json.dumps({k:v for k,v in result.items() if k not in ('relation_changes','rank_changes')},indent=2));print('relation changes',len(changes),'rank changes',len(rank_changes))
if __name__=='__main__':
 {'writer_tests':writer_tests,'validation':main}[sys.argv[1]]()
