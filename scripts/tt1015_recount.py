"""Separate packet, physical key, correction, certificate and seal recount."""
from tt1015_common import *
from tq1011_packet import parse_input,pcost,witnesses
from tq1011_certificate import certificate,passes
from tol1001_physical import encrypt,decode

def main():
 clock('stage6_recount_before');rows=[json.loads(x)for x in(G/'calls1015.jsonl').read_text().splitlines()];keys=characters=keyword_records=0;names=set()
 eye_rows={r['name']:r for r in map(json.loads,(G/'eye_rows.jsonl').read_text().splitlines())};null_jobs={r['name']:r for r in read(G/'EYE_NULL_JOBS1015.json')};menus={a['id']:read(ROOT/a['path'])for a in read(R/'MENU1015.json')['arms']};parent=read(ROOT/'results/tolerant_gate98_1011_20261104/generated/EYE_INPUT1011.json')['ciphertext']
 oldindex=read(ROOT/'results/marathon68_980_20261103/MENU_INDEX980.json');oldmenus={}
 for kind in ['real','decoy']:
  spec=oldindex['A30_'+kind];p=ROOT/spec['path'];assert sha(p)==spec['sha256'];oldmenus[kind]=[json.loads(x)for x in p.read_text().splitlines()]
 remainder={r['name']:r for r in map(json.loads,(G/'remainder_rows.jsonl').read_text().splitlines())}
 def known(entry,A):return [[ABC[A].index(c)for c in text[:n]]for text,n in zip(entry['prefixes'],SHAPES[188])]
 for s in rows:
  name=s['name'];assert name not in names;names.add(name);ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');assert sha(ip)==s['input_sha256']and sha(op)==s['output_sha256'];d=parse_input(ip);raw=[json.loads(x)for x in op.read_text().splitlines()];hs=[x for x in raw if 'q'in x];summary=raw[-1];assert summary['hits']==len(hs)==s['hits']and summary['status']==s['status']and summary['exhaustive']==s['exhaustive'];keyword_records+=sum(bool(x.get('keyword_stats'))for x in raw)
  assert d['A']==s['A']and d['e']==s['e']and bool(d['orth'])==s['orth']and d['cap']==s['cap_seconds']
  assert d['N']==83 and d['B']==9 and list(map(len,d['ct']))==L and list(map(len,d['crib']))==SHAPES[188]
  assert d['domains']==[list(range(d['A'])),list(range(d['A'])),[0],[0]]and d['fixed']==[-1]*83 and d['mode']==0 and d['fault']==0 and d['skip']==-1
  if name in eye_rows:
   er=eye_rows[name]
   if er['kind']=='null':assert d['ct']==null_jobs[name]['ct']and d['crib']==null_jobs[name]['crib']
   else:
    m=menus[er['arm']];entry=m[er['kind']][er['index']];offset=0 if er['kind']=='real'else len(m['real'])if er['kind']=='D1'else len(m['real'])+len(m['D1']);assert er['rank']==offset+er['index']+1 and er['entry_id']==entry['id'];assert d['ct']==parent and d['crib']==known(entry,d['A'])
  if name in remainder:
   rr=remainder[name];assert d['ct']==parent and d['crib']==known(oldmenus[rr['kind']][rr['index']],30)
  for h in hs:
   assert sorted(h['q'])==list(range(83))and all(h['w'][j]in d['domains'][j]for j in range(4));assert encrypt('M61_A4',h['w'],h['q'],h['text'],d['A'])==d['ct'];assert decode('M61_A4',h['w'],h['q'],d['ct'],d['A'])==h['text']
   cc=[[b,t,a,h['text'][b][t],pcost(a,h['text'][b][t],d['A'],d['orth'])]for b,row in enumerate(d['crib'])for t,a in enumerate(row)if a!=h['text'][b][t]];errs=[sum(x[4]for x in cc if x[0]==b)for b in range(9)]
   assert cc==h['corrections']and errs==h['errors']and max(errs)<=d['e'];keys+=1;characters+=sum(map(len,h['text']))
 seals=[];sealed=set()
 for p in sorted(R.glob('*OUTPUT_SEAL1015*.json')):
  obj=read(p)
  if 'outputs'not in obj:continue
  for x in obj['outputs']:
   assert sha(G/'outputs'/(x['name']+'.jsonl'))==x['sha256'];sealed.add(x['name'])
  seals.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),outputs=len(obj['outputs'])))
 assert names-sealed<={'S0_GATE_A30_p0_m1448','S0_EYE_A30_real_m0000'},names-sealed
 pinned={p['path']:p for name in ['PINS1015.json','PINS_SUPPLEMENT1015.json']for p in read(R/name)['pins']};pins=list(pinned.values())
 for p in pins:assert sha(p['path'])==p['sha256'],p['path']
 for frozen in ['GATE1015.json','EYE_RUN1015.json']:
  f=read(R/frozen)
  for path,h in f['scripts'].items():assert sha(ROOT/path)==h,path
  assert sha(G/'engine')==f['binary_sha256']
 assert sha(R/'RESERVATIONS1015.json')==read(R/'GATE1015.json')['books_sha256']
 replays=0
 if(R/'GATE_RESULT1015.json').exists():
  for a in read(R/'GATE_RESULT1015.json')['arms']:
   for g in a['grades']:
    if not g.get('selected_call'):continue
    hs=witnesses(G/'outputs'/(g['selected_call']+'.jsonl'));d=parse_input(G/'inputs'/(g['selected_call']+'.in'));ans=read(G/'answers'/f'GATE1015_A{a["A"]}_{g["plant"]}.json');c=certificate(min(hs,key=lambda h:(h['w'],h['q'])),ans,d['ct'],a['A']);assert c==g['certificate']and passes(c)==g['passed'];replays+=1
 native=[]
 for line in(G/'counter_calls.jsonl').read_text().splitlines():
  x=json.loads(line);ip=G/'counter_inputs'/(x['name']+'.in');op=G/'counter_outputs'/(x['name']+'.json');assert sha(ip)==x['input_sha256']and sha(op)==x['output_sha256']
  if x['status']=='COMPLETE':assert x['total']==x['A']+x['B']+x['C']and x['distinct']<=x['total']
  native.append(x)
 if(R/'MENU1015.json').exists():
  for a in read(R/'MENU1015.json')['arms']:assert sha(ROOT/a['path'])==a['sha256']
 from tq1011_nulls import null904
 nulls=0
 for p in R.glob('GATE_NULL_CERTIFICATES1015_*.json'):
  A=int(p.stem.rsplit('_',1)[1])
  for saved in read(p):
   ans=read(G/'answers'/f'GATE1015_A{A}_{saved["plant"]}.json');parent=encrypt('M61_A4',ans['w'],ans['q'],ans['text'],A);nul,cert=null904(parent,saved['seed'])
   assert cert=={k:v for k,v in saved.items()if k not in ['plant','null']};nulls+=1
 if(R/'EYE_NULL_CERTIFICATES1015.json').exists():
  old=ROOT/'results/tolerant_gate98_1011_20261104';parent=read(old/'generated/EYE_INPUT1011.json')['ciphertext']
  for certs in read(R/'EYE_NULL_CERTIFICATES1015.json').values():
   for saved in certs:
    nul,cert=null904(parent,saved['seed']);assert cert==saved;nulls+=1
 result=dict(engine_calls=len(rows),physical_witnesses=keys,physical_characters=characters,keyword_stat_records=keyword_records,seals=seals,all_call_hashes_checked=True,all_witness_keys_and_full_nine_bodies_independently_replayed=True,all_correction_costs_checked=True,fresh_selected_certificates_rechecked=replays,null_seed_certificates_rebuilt=nulls,historical_pins_unchanged=len(pins),counter_calls=len(native),counter_complete=sum(x['status']=='COMPLETE'for x in native),counter_caps=sum(x['status']!='COMPLETE'for x in native))
 write(R/'RECOUNT1015.json',result);clock('stage6_recount_checkpoint',**{k:v for k,v in result.items()if k!='seals'})
if __name__=='__main__':main()
