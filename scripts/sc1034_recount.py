"""Independent closeout accounting and physical witness/null replay."""
from sc1034_common import *
from sc1034_physical import encrypt,decode
from sc1034_null959 import certificate
ctx=dict(globals());definitions(ROOT/'scripts/sf1028_menu.py',['accepts','parse'],ctx);accepts=ctx['accepts'];parse=ctx['parse'];ctx['G']=OG
definitions(ROOT/'scripts/sf1028_controls.py',['actions','red_encrypt','enumerate_physical','filterset','equal'],ctx)

def main():
 clock('stage6_recount_start');calls=records(G/'CALLS1034.jsonl');native_words=0;classes=collections.Counter();zero_keys=0;largest=0
 for r in calls:
  assert sha(r['input']['path'])==r['input']['sha256']and sha(r['output']['path'])==r['output']['sha256'];raw=records(r['output']['path']);assert len(raw)==1 and raw[0]==r['summary'];s=raw[0];p=parse(r['input']['path']);expected={w[0]*p['A']+w[1]for w in itertools.product(*p['domains'])};live=s['survivor_ids'];dead=[x[0]for x in s['first_contradictions']];assert len(live)==len(set(live))and len(dead)==len(set(dead));assert set(live).isdisjoint(dead);assert s['exhaustive']and set(live)|set(dead)==expected and s['words']==len(expected)
  assert s['hits']==s['nodes']==s['branches']==s['evaluations']==s['joint_checks']==s['reader_checks']==s['suffix_checks']==s['language_evaluations']==0
  native_words+=s['words'];zero_keys+=not s['hits'];classes['census'if r['name'].startswith('census_')else'pricing'if r['name'].startswith('price_')else'controls']+=1
 assert len(calls)==len({r['name']for r in calls})==len(list((G/'inputs').glob('*.in')))==len(list((G/'outputs').glob('*.jsonl')))
 c=read(R/'CENSUS1034.json');allrows=[];byname={r['name']:r for r in calls};recount_arms=[]
 for a in c['arms']:
  assert sha(a['rows']['path'])==a['rows']['sha256'];rows=records(a['rows']['path']);allrows+=rows
  for row in rows:
   r=byname[row['call_name']];s=r['summary'];assert row['input_sha256']==r['input']['sha256']and row['output_sha256']==r['output']['sha256']and row['survivor_ids']==s['survivor_ids'];assert row['first_contradiction']==(s['first_contradictions'][0]if s['first_contradictions']else None)
   hist=collections.Counter((d[1],d[2],d[3])for d in s['first_contradictions']);assert row['contradiction_histogram']==[[*k,v]for k,v in sorted(hist.items())]
  eyes=[r for r in rows if r['kind']=='Eye'];nulls=[r for r in rows if r['kind']=='null'];assert len(eyes)==len(nulls)==a['entries'];assert sum(bool(r['survivor_ids'])for r in eyes)==a['Eye_entries_with_survivors'];assert sum(bool(r['survivor_ids'])for r in nulls)==a['null_entries_with_survivors'];recount_arms.append(dict(A=a['A'],rung=a['rung'],entries=a['entries'],Eye_alive=a['Eye_entries_with_survivors'],null_alive=a['null_entries_with_survivors']))
 assert len(allrows)==c['calls']==classes['census'];journal=records(G/'CENSUS_JOURNAL1034.jsonl');assert len(journal)==len(allrows)and journal[:len(journal)//2]==[r for r in journal if r['kind']=='null'];assert journal[len(journal)//2:]==[r for r in journal if r['kind']=='Eye']
 ind=read(R/'INDEPENDENT1034.json');indroots=0
 for r in ind['checks']:
  assert sha(r['output']['path'])==r['output']['sha256'];z=read(r['output']['path']);assert z['live']==r['survivor_ids'];assert len(z['live'])+len(z['dead'])==r['checked_roots'];assert sorted(z['live']+[v[0]for v in z['dead']])==list(range(r['A']*r['A']));indroots+=r['checked_roots']
 assert indroots==ind['roots'];witnesses=0;chars=0
 # Every available synthetic truth used by root controls independently re-encrypts.
 checked=set()
 for r in read(R/'ROOTMODE_CONTROLS1034.json')['exposed']:
  tag=r['tag']
  if tag in checked:continue
  checked.add(tag);parts=tag.split('_');A=int(parts[1][1:]);i=int(parts[2]);ap=OG/'answers'/(f'P_A{A}_{i}.json'if parts[0]=='pilot'else f'GATE_A{A}_{i}.json');ans=read(ap);p=parse(r['call']['input']['path']);assert encrypt('M61_A4',ans['w'],ans['q'],ans['text'],A)==p['ct'];assert decode('M61_A4',ans['w'],ans['q'],p['ct'],A)==ans['text'];witnesses+=1;chars+=sum(map(len,ans['text']))
 # Reconstruct each finite complete answer set with the physical oracle and replay
 # each member, even though this task's consumer never emits a puzzle witness.
 finite_keys=0;finite_chars=0;acts=ctx['actions']()
 for case in read(OLD/'CONTROL_SUITE1028.json')['cases']:
  truth=ctx['filterset'](ctx['enumerate_physical'](case['ct'],acts),case['entry']);assert len(truth)==case['oracle_keys']and digest(sorted(truth))==case['set_sha256']
  for w,q,text in truth:assert ctx['red_encrypt'](w,q,text,acts)==case['ct'];finite_keys+=1;finite_chars+=sum(map(len,text))
 # Verify every saved Eye-parent and pricing-null certificate from ciphertexts.
 nullcount=0;parent=read(G/'EYE_INPUT1034.json')['ciphertext'];jobs=read(OG/'PILOT_JOBS1028.json')
 for p in sorted(G.glob('eye_null_*.json')):
  z=read(p);cc=certificate(parent,z['ciphertext'],z['production']['permutation']);assert all(cc['checks'].values())and cc['checks']==z['independent']['checks'];assert z['ciphertext'][0]==parent[0]and z['ciphertext'][1]==parent[1];nullcount+=1
 for p in sorted(G.glob('price_null_*.json')):
  z=read(p);A=int(p.name.split('_')[2][1:]);source=next(j['ct']for j in jobs if j['A']==A and j['plant']==0 and j['rung']=='F3'and j['kind']=='positive');cc=certificate(source,z['ciphertext'],z['production']['permutation']);assert all(v for k,v in cc['checks'].items()if k not in['labels','nontrivial_change']);assert cc['checks']==z['independent']['checks'];nullcount+=1
 write(R/'RECOUNT1034.json',dict(status='PASS',native_calls=len(calls),call_classes=dict(classes),keyword_roots=native_words,all_calls_complete=True,all_calls_zero_naming_nodes_branches_language_evaluations=True,all_input_output_hashes_match=True,per_keyword_root_partition_recounted=True,all_first_contradictions_recounted=True,independent_entries=ind['entries'],independent_roots=indroots,synthetic_full_witness_replays=witnesses,synthetic_full_witness_characters=chars,finite_complete_answer_replays=finite_keys,finite_characters=finite_chars,null_certificates_replayed=nullcount,arms=recount_arms,emitted_witnesses=0,Eye_naming_calls=0,readable_Eye_text=False,helpers='All serial child calls joined; no persistent helper launched or other-process inspection used.'))
 clock('stage6_recount_complete',native_calls=len(calls),keyword_roots=native_words,witness_replays=witnesses,finite_keys=finite_keys,null_certificates=nullcount)
if __name__=='__main__':main()
