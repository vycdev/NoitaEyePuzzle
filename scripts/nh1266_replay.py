"""Input-only seed replay and independent physical/pull/decoder certificate audit."""
from nh1266_puzzle import *
def main():
 if '--write-receipt' in sys.argv:clock('final_input_only_replay')
 rows=[];keys=0;characters=0;prefix_models=0;prefix_characters=0;inputs_only='--inputs-only' in sys.argv
 for i in range(10):
  p,unused=plant('EN' if i<5 else 'FI',1266000001000+i,0,30,'K');ip=G/'inputs'/('roundtrip'+str(i)+'.json');assert sha((json.dumps(p,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode())==pin(ip)['sha256'];rows.append('roundtrip'+str(i))
 for i,(n,a) in enumerate(((6,2),(7,2),(8,2))):
  rng=random.Random(1266000002000+i);key=model.uniform_key(1266000002100+i,n,a);text=[[rng.randrange(a) for _ in range(14+i)],[rng.randrange(a) for _ in range(16+i)]];p=dict(n=n,a=a,crib=text,ciphertext=model.physical(text,key['T'],key['q'],n,a),fixed_actions={'0':key['T'][0]},cap=180,copies=[]);ip=G/'inputs'/('tiny'+str(n)+'.json');assert sha((json.dumps(p,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode())==pin(ip)['sha256'];rows.append('tiny'+str(n))
 for path in sorted(R.glob('SEAL_*.json')):
  for row in read(path)['rows']:
   for label,v in row.items():
    if inputs_only and label!='input':continue
    if isinstance(v,dict) and 'sha256' in v and 'path' in v:assert pin(ROOT/v['path'])==v
    elif isinstance(v,list):
     for x in v:
      if isinstance(x,dict) and 'sha256' in x and 'path' in x:assert pin(ROOT/x['path'])==x
 for path in sorted(R.glob('INPUTS_*.json')):
  x=read(path)
  if 'cases' not in x:continue
  for c in x['cases']:
   if c['type']!='plant':continue
   if c['tag'].startswith('W5_'):
    from nh1266_width import wide_module
    m=wide_module();p,unused=m.plant(c['language'],c['seed'],role='pilot',kind='S3',support=5);p.update(crib=unused['plaintext'],fixed_actions={'0':unused['T'][0]},cap=600,support=5);assert sha((json.dumps(p,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode())==c['input']['sha256'];rows.append(c['tag']);continue
   p,unused=plant(c['language'],c['seed'],c['k'],600,'T',c.get('role','pilot'));assert sha((json.dumps(p,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode())==c['input']['sha256'];rows.append(c['tag'])
 for op in ([] if inputs_only else sorted((G/'outputs').glob('*.json'))):
  ip=G/'inputs'/op.name
  if not ip.exists():continue
  p=read(ip);o=read(op)
  if not isinstance(o,dict):continue
  for key in o.get('keys',[]):
   if p.get('support')==5:
    from nh1266_width import wide_module
    wide_module().verify(p,key)
   else:model.verify(p,key)
   for glyph,v in p.get('fixed_names',{}).items():assert key['q'][int(glyph)]==v
   keys+=1;characters+=sum(map(len,key['plaintext']))
  lp=Path(str(op)+'.layers.json')
  if lp.exists():
   for entry in read(lp).get('layers',[]):
    if not entry.get('complete'):continue
    d=entry['depth'];prefix=dict(p,crib=[r[:d] for r in p['crib']],ciphertext=[r[:d] for r in p['ciphertext']],copies=[]);key=dict(entry['model'],plaintext=prefix['crib'])
    if p.get('support')==5:
     from nh1266_width import wide_module
     wide_module().verify(prefix,key)
    else:model.verify(prefix,key)
    prefix_models+=1;prefix_characters+=sum(map(len,key['plaintext']))
 for x in read(R/'PINS1266.json')['pins']:assert sha((ROOT/x['path']).read_bytes())==x['sha256']
 for x in read(R/'WIDTH_PINS1266.json')['pins']:assert pin(ROOT/x['path'])=={k:v for k,v in x.items() if k!='commit'}
 for x in read(R/'FREEZE1266.json')['code']:assert pin(ROOT/x['path'])==x
 events=[json.loads(s) for s in (R/'CHILDREN1266.jsonl').read_text().splitlines()];assert sorted((z['tag'],z['pid']) for z in events if z['event']=='launch')==sorted((z['tag'],z['pid']) for z in events if z['event']=='reap')
 result=dict(utc=utc(),status='PASS_INPUTS_ONLY' if inputs_only else 'PASS',input_seeds=rows,certificates=keys,characters=characters,prefix_models=prefix_models,prefix_characters=prefix_characters,retained_answer_files_read=False,all_launched_children_reaped=True,legacy_and_frozen_pins_preserved=True,output_seals_checked=not inputs_only);ap=G/'replay'/('AUDIT_'+dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S_%f')+'.json');write(ap,result)
 if '--write-receipt' in sys.argv:dump('REPLAY1266',result)
 print('REPLAY',result['status'],len(rows),'input seeds',keys,'certificates',characters,'characters',str(ap),flush=True)
if __name__=='__main__':main()
