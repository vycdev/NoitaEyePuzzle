"""Synthetic ladder input construction and explicit source-blocked rung ledger."""
from af1161_decode import *
clock('stage2_start');res=read(R/'RESERVATIONS1161.json');rows=[]
# Reuse the unchanged1158native detector binary read-only, in an owned copy.
old=ROOT/'generated/m98_1158/metrics.dylib';dst=G/'metrics.dylib'
if old.exists():dst.write_bytes(old.read_bytes());write(R/'METRIC_REUSE1161.json',dict(source=pin(old),owned_copy=pin(dst),algorithm='Unchanged1158/SOURCESAT1151metrics; no source or native rebuild modified.'))
for name in DESIGNS:
 seed=1161100000;book=res['roles']['pilot'][0];key=key_draw(name,seed);N=naming_draw(seed)
 held=G/f'answers/{name}_plant0_held.json';write(held,dict(seed=seed,book=book,key=key,naming=N))
 inp=G/f'inputs/{name}_plant0_source.json';out=G/f'outputs/{name}_plant0_source.json';answer=G/f'answers/{name}_plant0.json'
 write(inp,dict(name=name,grammar='G_NAT',book=book,key=key,seed=seed,seconds=415,output=str(answer)))
 run=child('scripts/af1161_sourcesat.py',[inp,out],420,f'{name}_plant0_source')
 if run['returncode']==0 and out.exists():raise RuntimeError('Monitor unexpectedly available: full ladder orchestration must be used; do not mark source blocked')
 source=dict(status='CAPPED',reason='Required ps RSS monitor denied before source child starts',child=run,plant_generated=False,held_key=pin(held),source_input=pin(inp))
 rungs=[]
 for rung,letters,cap in [('N0','naming supplied',600),('C24',24,600),('C12',12,600),('R',0,900)]:
  rungs.append(dict(rung=rung,crib_letters=letters,plant0_cap=cap,plant1_cap=600,status='UNRUN',plants=[dict(case=i,status='UNRUN',correct=None,total=1027,reason='No held-key source packet: required monitor denied; no source replacement or key redraw') for i in range(2)],nulls=[dict(case=i,status='UNRUN',reason='No planted parent for unchanged strict null law') for i in range(2)],FULL_POWERED=False,first_plant_WALL='Source construction CAPPED; each next declared rung explicitly reached and recorded UNRUN due missing common packet. No decoder timing or rejection claimed.'))
 rows.append(dict(design=name+'-FN',source=source,rungs=rungs,AFFCOORD_plants=[dict(case=i,status='UNRUN',reason='No synthetic packet/detected windows; same source-monitor blocker') for i in range(2)]))
write(R/'LADDER1161.json',dict(rows=rows,L_star=None,source_calls=2,source_cap_seconds=420,decoder_calls=0,correct_counts='UNRUN, never0/2',rung_selection='Most ciphertext-only FULL_POWEREDrung, requiring both plants>=98%certified and both nulls unreadable. None reached.'))
clock('stage2_complete',source_calls='2CAPPED',L_star=None);checkpoint('stage2 source monitor caps and explicit unrun ladder rungs')
