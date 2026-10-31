from run751 import *

def main():
 clock('stage1_pre_pipeline_start');path=ROOT/'results/sticky_class_dose_20261030/generated/main/packets.jsonl';selected=[];languages=collections.defaultdict(set)
 for q in map(json.loads,open(path)):
  if q['control']:continue
  lang=q['language'];t=q['trial']
  if t in languages[lang] or len(languages[lang])<4:
   languages[lang].add(t);selected.append(q)
  if len(selected)==24:break
 assert len(selected)==24 and len(languages['en'])==len(languages['fi'])==4
 parentfile=G/'precontrol_parents.jsonl';parentfile.write_text(''.join(canon(q)+'\n' for q in selected));nullfile=G/'precontrol_nulls.jsonl';env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(ROOT/'results/sticky_class_dose_20261030/generated/public'),UV_THREADPOOL_SIZE='1',TMPDIR=str(G/'tmp'))
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'null751.cjs'),str(parentfile),str(nullfile)],env=env,check=True)
 by={(q['trial'],q['id']):q for q in selected};rs=[];expected={};chars=0
 for q in selected:
  chars+=physical_parent(q);r,H=score(q);assert graph(H)==graph(H,True);r['role_seal']=digest([r['trial'],r['id'],r['key_hash'],r['source_hash']]);rs.append(r);expected[r['trial'],r['id']]=(r['key_hash'],r['source_hash'])
 for q in map(json.loads,open(nullfile)):
  physical_null(q,by[q['trial'],q['parent_id']]);r,H=score(q);r['role_seal']=digest([r['trial'],r['id'],r['key_hash'],r['source_hash']]);rs.append(r);expected[r['trial'],r['id']]=(r['key_hash'],r['source_hash'])
 validate_identity(rs,expected)
 bad=copy.deepcopy(rs);bad[0]['id'],bad[1]['id']=bad[1]['id'],bad[0]['id']
 try:validate_identity(bad,expected);raise RuntimeError('actual adapter missed arm swap')
 except AssertionError:pass
 z=complete_tables(rs);b=bootstrap(rs);from deliver751 import stat_table;assert stat_table(z,b)==stat_table(json.loads(canon(z)),json.loads(canon(b)));tmp=G/'precontrol_empty';tmp.mkdir(exist_ok=False);(tmp/'rows.jsonl').write_text(''.join(canon(r)+'\n' for r in rs));reload=[json.loads(l) for l in open(tmp/'rows.jsonl')];assert canon(z)==canon(complete_tables(reload)) and canon(b)==canon(bootstrap(reload));save('PRE_STAGE2_PIPELINE.json',dict(status='DONE',original_blocks=8,original_rows=24,null_rows=24,original_characters=chars,null_composite_characters=24*1027,BFS=24,whole_cohort_validator=True,real_mutated_arm_rejected=True,tables_hash=digest(z),bootstrap2000_hash=digest(b),empty_serialized_rebuild=True));clock('stage1_pre_pipeline_complete')
if __name__=='__main__':main()
