"""Input-only seed replay and independent physical/pull/decoder certificate audit."""
from nh1266_puzzle import *
def main():
 clock('final_input_only_replay');rows=[];keys=0;characters=0
 for path in sorted(R.glob('INPUTS_*.json')):
  x=read(path)
  if 'cases' not in x:continue
  for c in x['cases']:
   if c['type']!='plant':continue
   if c['tag'].startswith('W5_'):
    from nh1266_width import wide_module
    m=wide_module();p,unused=m.plant(c['language'],c['seed'],role='pilot',kind='S3',support=5);p.update(crib=unused['plaintext'],fixed_actions={'0':unused['T'][0]},cap=600,support=5);assert sha((json.dumps(p,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode())==c['input']['sha256'];rows.append(c['tag']);continue
   p,unused=plant(c['language'],c['seed'],c['k'],600,'T',c.get('role','pilot'));assert sha((json.dumps(p,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode())==c['input']['sha256'];rows.append(c['tag'])
 for op in sorted((G/'outputs').glob('*.json')):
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
 for x in read(R/'PINS1266.json')['pins']:assert sha((ROOT/x['path']).read_bytes())==x['sha256']
 for x in read(R/'WIDTH_PINS1266.json')['pins']:assert pin(ROOT/x['path'])=={k:v for k,v in x.items() if k!='commit'}
 for x in read(R/'FREEZE1266.json')['code']:assert pin(ROOT/x['path'])==x
 events=[json.loads(s) for s in (R/'CHILDREN1266.jsonl').read_text().splitlines()];assert sorted((z['tag'],z['pid']) for z in events if z['event']=='launch')==sorted((z['tag'],z['pid']) for z in events if z['event']=='reap')
 dump('REPLAY1266',dict(utc=utc(),status='PASS',input_seeds=rows,certificates=keys,characters=characters,retained_answer_files_read=False,all_launched_children_reaped=True,legacy_and_frozen_pins_preserved=True));print('REPLAY PASS',len(rows),'input seeds',keys,'certificates',characters,'characters',flush=True)
if __name__=='__main__':main()
