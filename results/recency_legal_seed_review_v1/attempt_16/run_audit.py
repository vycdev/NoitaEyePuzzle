import hashlib,importlib.util,json,pathlib
ROOT=pathlib.Path.cwd();AUD=pathlib.Path(__file__).resolve().parent
start=json.loads((AUD/'STARTED.json').read_text(encoding='utf-8-sig'))
with (AUD/'EXECUTION.json').open('x',encoding='utf-8',newline='\n') as f:json.dump({'status':'EXECUTION_STARTED_AFTER_EXCLUSIVE_START_RECORD','source_freeze_sha256':start['source_freeze_sha256'],'menu_sha256':start['menu_sha256']},f,indent=2);f.write('\n')
for row in start['pins']:
 p=ROOT/row['path'];assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'],row['path']
prod=ROOT/'results/recency_legal_seed_design_v1/attempt_06'
spec=importlib.util.spec_from_file_location('attempt06_evaluator',prod/'evaluate.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
alphabet='ABÄ';keychars=[alphabet[i%3] for i in range(83)]
bodies=[[0]*50+list(range(1,24)),list(range(24,47))]
gold=[''.join(keychars[q] for q in b) for b in bodies]
case={'alphabet':alphabet,'ciphertext_bodies':bodies};truth={'key_label_to_plain_character':keychars,'plain_bodies':gold}
def choice(mapping):return {'map':mapping,'joint_score':-12.5}
correct=[i%3 for i in range(83)];one=correct.copy();one[0]=(one[0]+1)%3;wrong=[(x+1)%3 for x in correct]
rows={}
for name,mapping in [('exact',correct),('one_wrong',one),('all_wrong',wrong)]:
 r=mod.evaluate_selected(case,choice(mapping),truth)
 # Scalar independent oracle from explicit supplied truth/mapping.
 chars=[alphabet[q] for q in mapping]
 decoded=[''.join(chars[q] for q in b) for b in bodies]
 keys=sum(chars[i]==keychars[i] for i in range(83))
 char_matches=sum(a==b for x,y in zip(decoded,gold) for a,b in zip(x,y))
 exact_bodies=sum(a==b for a,b in zip(decoded,gold))
 assert r['exact_key_entries']==keys and r['key_entry_count']==83
 assert r['exact_characters']==char_matches and r['character_count']==96
 assert r['decoded_bodies']==decoded and r['exact_body_count']==exact_bodies and r['body_count']==2
 assert r['decoded_text_exact']==(decoded==gold)
 rows[name]={'key_matches':keys,'key_count':83,'character_matches':char_matches,'character_count':96,'exact_bodies':exact_bodies,'decoded_text_exact':r['decoded_text_exact']}
assert rows['exact']=={'key_matches':83,'key_count':83,'character_matches':96,'character_count':96,'exact_bodies':2,'decoded_text_exact':True}
assert rows['one_wrong']=={'key_matches':82,'key_count':83,'character_matches':46,'character_count':96,'exact_bodies':1,'decoded_text_exact':False}
assert rows['all_wrong']=={'key_matches':0,'key_count':83,'character_matches':0,'character_count':96,'exact_bodies':0,'decoded_text_exact':False}
assert mod.evaluate_selected(case,None,truth)=={'status':'UNKNOWN_NO_SELECTION'}
invalid=[correct[:-1],[3]*83,[True]*83]
for m in invalid:
 try:mod.evaluate_selected(case,choice(m),truth)
 except ValueError:continue
 raise AssertionError('invalid mapping accepted')
result={'status':'PASS','cases':rows,'null':'UNKNOWN_NO_SELECTION','invalid_rejected':len(invalid),'source_freeze_sha256':start['source_freeze_sha256'],'menu_sha256':start['menu_sha256'],'scope':'Pure evaluator function on invented fixtures only; no targets/truth files opened.'}
with (AUD/'COMPLETION.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(result,f,indent=2);f.write('\n')
(AUD/'EXECUTION.json').write_text(json.dumps({'status':'EXECUTION_COMPLETE','result':result},indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,indent=2,ensure_ascii=False))
