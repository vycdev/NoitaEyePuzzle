"""Owner-gated Stage4 only. Import is guarded and never happens at import time."""
from m102_1181_models import *
from m102_1181_readability import score
from m102_1181_physical import physical as independent_physical
SHA=PACKET_SHA
defs(ROOT/'scripts/m101_1175_eye.py',{'import_once'},globals())

def run(name,ct,h,cap,tag):
 ip=G/f'inputs/eye_{name}_{tag}_{h}.json';op=G/f'outputs/eye_{name}_{tag}_{h}.json';write(ip,dict(name=name,ct=prefix(ct,h),seconds=cap,first_death=True));m=child('scripts/m102_1181_decode.py',[ip,op],cap+10,f'eye_{name}_{tag}_{h}');rr=read(op) if op.exists() else dict(status='CAPPED',reason=m['reason']);out={k:v for k,v in rr.items() if k not in ('key','plaintext','boundary_witness')};out.update(horizon=h,input=pin(ip),output=pin(op) if op.exists() else None)
 if rr['status']=='SAT':
  replay=independent_physical(name,rr['key'],rr['plaintext']);assert replay==prefix(ct,h);out['independent_reencryption']=True
  if h==1027:out['A27_v3']=score(rr['plaintext']);out['readable']=out['A27_v3']['accepted_v3'];print('FULL_STAGE4_TEXT',tag,name,json.dumps([''.join(ABC[a] for a in row) for row in rr['plaintext']]),flush=True)
 return out

def main():
 clock('stage4_start');g=read(R/'OWNER_GATE1181.json');names=g.get('gated',[])
 if not names:
  write(R/'STAGE4_1181.json',dict(status='NOT_RELEASED_NO_GATE',Eye_imports=0,Eye_decodes=0,Eye_legality_calls=0,labels={},ranks={},reason='No powered Lstar and no passed owner gate. The owner rule forbids an actual-input fit; the requested conditional Stage4 route is not authorized.'))
  clock('stage4_complete',Eye_imports=0);checkpoint('stage4 no actual-input release after unpowered ladders');return
 gates={x['name']:x for x in g['rows'] if x['status']=='PASS'}
 protocol=dict(designs=names,rungs={n:gates[n]['rung'] for n in names},packet_sha256=PACKET_SHA,framing='933/959 nine reset bodies c0dropped,1027cells',known='All-nine public lengths/openings/mask,83symbols,noadjacentdoubles and copied cores were known; no ninth-message holdout.',routes='R: one full Eye call with exact first-death bisection. Crib-only: free-naming98/255/512/1027 legality, no crib menu.',controls='4iid+4opening-conditioned+4strictparent nulls per design; exact ranks or explicit cap/censor brackets',iid=list(range(1181690000,1181690004)),opening=list(range(1181690100,1181690104)),parents=list(range(1181300000,1181300004)),caps=dict(R=900,crib_legality=600),labels='SURVIVAL_EXCESS iffEyeoutlives everycontrol by>=25cells; EARLY_DEATH_EXCESS iffEyearlier than everycontrol by>=25; elseNO_EXCESS. Caps are UNKNOWN, never an exact rank.',extra_controls='If time permits before3h15, up to8iid+8opening-conditioned per gated design, fresh1181691000+ seeds, same caps; no extra Eye call.',files=[pin(p) for p in sorted((ROOT/'scripts').glob('m102_1181_*.py'))])
 write(R/'FREEZE1181.json',protocol);checkpoint('FREEZE1181 passed-gate Eye routes and fixed12control ranks')
 commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();subprocess.run(['git','fetch','origin','main'],check=True);assert subprocess.run(['git','merge-base','--is-ancestor',commit,'origin/main']).returncode==0
 assert not (R/'EYE_IMPORT1181.json').exists();ct,receipt=import_once();write(G/'inputs/eye_once.json',dict(ciphertext=ct));write(R/'EYE_IMPORT1181.json',receipt|dict(freeze_commit=commit,freeze_pushed=True,Eye_imports=1))
 parents=[]
 for i,seed in enumerate(protocol['parents']):
  ip=G/f'inputs/eye_parentbuild_{i}.json';op=G/f'outputs/eye_parentbuild_{i}.json';write(ip,dict(parent=ct,seed=seed));m=child('scripts/m102_1181_parent_null.py',[ip,op],120,'eye_parentbuild_'+str(i));rr=read(op) if op.exists() else dict(status='CAPPED');parents.append(rr)
 rows=[]
 for name in names:
  rung=gates[name]['rung'];horizons=[1027] if rung=='R' else [98,255,512,1027];cap=900 if rung=='R' else 600;eye=[run(name,ct,h,cap,'actual') for h in horizons];controls=[]
  for kind,seeds in [('iid',protocol['iid']),('opening',protocol['opening'])]:
   for seed in seeds:packet=random_packet(seed,kind=='opening');controls.append(dict(kind=kind,seed=seed,results=[run(name,packet,h,cap,f'{kind}_{seed}') for h in horizons]))
  for i,p in enumerate(parents):controls.append(dict(kind='parent',seed=protocol['parents'][i],results=[run(name,p['ciphertext'],h,cap,f'parent_{i}') for h in horizons] if p['status']=='PASS' else [dict(status='CAPPED',reason='parent-null construction cap')]))
  def d(x):return x.get('first_death_cell') or x.get('first_death_lower_bound') if x['status'] in ('SAT','UNSAT') else None
  de=d(eye[-1]);dc=[d(x['results'][-1]) for x in controls];known=de is not None and all(v is not None for v in dc);label=('SURVIVAL_EXCESS' if de>=max(dc)+25 else 'EARLY_DEATH_EXCESS' if de<=min(dc)-25 else 'NO_EXCESS') if known else None;rank=dict(less=sum(v<de for v in dc),equal=sum(v==de for v in dc),greater=sum(v>de for v in dc),total=12) if known else None
  rows.append(dict(name=name,rung=rung,eye=eye,controls=controls,label=label,rank=rank,censor_note='Full SAT has no death in the1027-cell packet;1028is a right-censored sentinel, not a future-cell claim.',status='COMPLETE' if known else 'UNKNOWN_CAPPED'));write(R/'STAGE4_1181.json',dict(rows=rows,Eye_imports=1))
 payload=[pin(p) for folder in ('inputs','outputs') for p in sorted((G/folder).glob('eye*'))];write(R/'EYE_PAYLOAD_PINS1181.json',dict(files=payload,all_SAT_keys_replayed_inside_Stage4=True,scope_closed=True));clock('stage4_complete',Eye_imports=1);checkpoint('stage4 frozen Eye results and12matched controls per gated design')
if __name__=='__main__':main()
