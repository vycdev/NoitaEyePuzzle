"""Replay all own synthetic returned keys; Eye artifacts stay closed afterStage4."""
from m102_1181_physical import *

def main():
 clock('stage5_replay_start');rows=[]
 for p in sorted((G/'answers').glob('*.json')):
  obj=read(p)
  if not all(k in obj for k in ('name','key','plaintext','ciphertext')):continue
  actual=physical(obj['name'],obj['key'],obj['plaintext'],obj.get('commuting_forward',False));assert actual==obj['ciphertext'],str(p);rows.append(dict(kind='planted_source',artifact=pin(p),name=obj['name'],characters=sum(map(len,obj['plaintext'])),pass_replay=True))
 for p in sorted((G/'outputs').glob('*.json')):
  if p.name.startswith('eye'):continue
  obj=read(p)
  if obj.get('status')!='SAT' or not all(k in obj for k in ('key','plaintext')):continue
  ip=G/'inputs'/p.name;spec=read(ip) if ip.exists() else obj;name=spec['name'];ct=spec.get('ct',obj.get('ct'));assert ct is not None,str(p);assert physical(name,obj['key'],obj['plaintext'])==ct,str(p);rows.append(dict(kind='returned_key',artifact=pin(p),name=name,characters=sum(map(len,obj['plaintext'])),pass_replay=True))
  boundary=obj.get('boundary_witness')
  if boundary:
   assert physical(name,boundary['key'],boundary['plaintext'])==boundary['ct'];rows.append(dict(kind='boundary_key',parent=pin(p),name=name,characters=sum(map(len,boundary['plaintext'])),pass_replay=True))
 # UNSAT full outputs can still contain a retained SAT boundary witness.
 for p in sorted((G/'outputs').glob('flex_*.json')):
  obj=read(p);boundary=obj.get('boundary_witness')
  if obj.get('status')=='SAT' or not boundary:continue
  spec=read(G/'inputs'/p.name);assert physical(spec['name'],boundary['key'],boundary['plaintext'])==boundary['ct'];rows.append(dict(kind='boundary_key',parent=pin(p),name=spec['name'],characters=sum(map(len,boundary['plaintext'])),pass_replay=True))
 frozen=read(R/'DECODER_FREEZE1181.json');checks=[]
 for q in frozen['files']:
  if Path(q['path']).name in {'m102_1181_models.py','m102_1181_decode.py','m102_1181_ports.py','m102_1181_measure.py','m102_1181_common.py','m102_1181_limit.py','m102_1181_admission_v3.py','m102_1181_port_source.py'}:
   assert pin(q['path'])['sha256']==q['sha256'];checks.append(q)
 inherited=[]
 for q in read(R/'PINS1181.json')['files']:
  if q['path'].startswith('scripts/') or q['path'].endswith('COPYCORE_PROTOCOL1169.json') or q['path'].endswith('COPYCORE_PILOT1169.json'):
   assert pin(q['path'])['sha256']==q['sha256'];inherited.append(q)
 for q in read(R/'DEPENDENCIES1181.json')['files']:
  assert pin(q['path'])['sha256']==q['sha256']
 controls=read(R/'CONTROLS1181.json');assert controls['status']=='PASS'
 write(R/'REPLAY1181.json',dict(status='PASS',rows=rows,returned_keys=sum(x['kind']=='returned_key' for x in rows),planted_packets=sum(x['kind']=='planted_source' for x in rows),boundary_keys=sum(x['kind']=='boundary_key' for x in rows),characters=sum(x['characters'] for x in rows),frozen_core_pins=checks,inherited_scientific_pins=inherited,Eye_replay='Performed and sealed only insideStage4 if authorized; no Eye files opened here',independence='Literal table definitions shared; chronological state/reset/chart/naming replay separately implemented. PORT banks completed explicitly or fixture rows rederived without production bank/encode calls.'))
 clock('stage5_replay_complete')
if __name__=='__main__':main()
