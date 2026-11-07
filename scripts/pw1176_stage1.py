from pw1176_packets import *
SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
NAMES=['COSTAS19','STERN17','PROUHET13']
def import_eye():
 p=ROOT/'generated/m101_1175/inputs/eye_once.json';raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA;ct=json.loads(raw)['ciphertext'];assert list(map(len,ct))==L;write(G/'inputs/eye1176.json',dict(ciphertext=ct));return ct
def main():
 clock('stage1_start');write(R/'BASE_GATE_FREEZE1176.json',dict(designs=NAMES,decoder=pin(ROOT/'results/marathon101_1175_20261107/DECODER_FREEZE1175.json'),rung='R',cap=900,gate_rule='At least3/4 >=1007/1027, residuals legal ciphertext-equivalence, exact reencryption; all4 matched strict parent nulls UNSAT. Seal all24 outputs before any grading.',source='Unchanged1151 finite public 4..7 character window grammar; eleven fresh books, held uniform16schedule and uniformS83 naming, exact opening/copy geometry and no-double/all83/flat conditioning, no decoder selection.',seeds=pin(R/'RESERVATIONS1176.json')));checkpoint('stage1 base gate freeze before fresh plants')
 books=[b['book'] for b in read(R/'SOURCES1176.json')['books']];packets={};rows=[]
 for j,name in enumerate(NAMES):
  packets[name]=[produce(name,1176400000+4*j+i,1176450000+4*j+i,books[i],f'base_gate_{name}_{i}') for i in range(4)]
 write(R/'BASE_GATE_INPUT_SEAL1176.json',dict(packets=packets,before_decode=True))
 for name in NAMES:
  for isnull in (False,True):
   for i,p in enumerate(packets[name]):rows.append(dict(name=name,case=i,null=isnull,result=rung_call(name,'R',p,f'base_gate_{name}_{i}'+('_null' if isnull else ''),isnull)))
 write(R/'BASE_GATE_OUTPUT_SEAL1176.json',dict(rows=rows,before_any_grade=True));gates=[]
 for name in NAMES:
  pp=[r for r in rows if r['name']==name and not r['null']];nn=[r for r in rows if r['name']==name and r['null']]
  for r in pp:r['grade']=grade_row(r['result'],packets[name][r['case']])
  successes=sum(r['grade']['success'] for r in pp);passed=successes>=3 and all(r['result']['status']=='UNSAT' for r in nn);gates.append(dict(name=name,status='PASS' if passed else 'FAIL',successes=successes,correct=[r['grade']['correct'] for r in pp],plants=pp,nulls=nn,all_outputs_sealed_first=True))
 write(R/'BASE_GATES1176.json',dict(rows=gates));clock('stage1_gates_complete');checkpoint('stage1 three base gates completed')
 write(R/'FREEZE1176A.json',dict(packet_sha256=SHA,designs=NAMES,BEATTY17='Reuse recordedUNSAT first death167; no new Eye call.',gate=pin(R/'BASE_GATES1176.json'),eye_calls='One full call per passed design, first-death bisection within same900s cap.',comparisons='Same8 iid+8 opening conditioned+8 strict Eye-parent null packets for all4 designs. Exact full-firstdeath120s per call.',label='SURVIVAL_EXCESS iff Eye outlives every24control by>=20cells; otherwise NO_EXCESS.',selection='SURVIVAL_EXCESS first in COSTAS19/STERN17/PROUHET13/BEATTY17 order, otherwise latest pooled control median; tie COSTAS19.',random_seeds=list(range(1176600000,1176600008)),conditioned_seeds=list(range(1176600100,1176600108)),parent_seeds=list(range(1176300000,1176300008)),code=[pin(p) for p in (ROOT/'scripts').glob('pw1176_*.py')]))
 checkpoint('FREEZE1176A before three new gated Eye calls and fixed controls');ct=import_eye();eyes={}
 for name in NAMES:
  gate=next(g for g in gates if g['name']==name)
  eyes[name]=call(dict(name=name,ct=ct,first_death=True),900,'base_eye_'+name) if gate['status']=='PASS' else dict(status='UNRUN_GATE_FAILED')
 eyes['BEATTY17']=dict(status='UNSAT',first_death_cell=167,reused=True,source=pin(ROOT/'results/marathon101_1175_20261107/EYE_VERDICTS1175.json'))
 write(R/'BASE_EYES1176.json',eyes);nulls=[]
 for i in range(8):
  ip=G/f'inputs/eye_parent_build_{i}.json';op=G/f'outputs/eye_parent_{i}.json';write(ip,dict(parent=ct,seed=1176300000+i));m=child('scripts/pw1176_packets.py',['null',ip,op],120,f'eye_parent_build_{i}');assert m['reason']=='EXIT';nulls.append(pin(op))
 write(R/'PARENT_NULLS1176.json',dict(rows=nulls));allrows=[]
 for name in ['BEATTY17']+NAMES:
  controlrows=[]
  for kind,base in [('iid',1176600000),('opening_conditioned',1176600100),('parent',1176300000)]:
   for i in range(8):
    c=read(ROOT/nulls[i]['path'])['ciphertext'] if kind=='parent' else random_packet(base+i,kind=='opening_conditioned');r=call(dict(name=name,ct=c,first_death=True),120,f'base_control_{name}_{kind}_{i}');controlrows.append(dict(kind=kind,seed=base+i,result=r))
  vals=[r['result']['first_death_cell'] for r in controlrows];assert all(v is not None for v in vals);e=eyes[name].get('first_death_cell');ordered=sorted(vals);median=(ordered[11]+ordered[12])/2;label='SURVIVAL_EXCESS' if e is not None and e>=max(vals)+20 else 'NO_EXCESS';stats={}
  for kind in ('iid','opening_conditioned','parent'):
   v=sorted(r['result']['first_death_cell'] for r in controlrows if r['kind']==kind);stats[kind]=dict(min=v[0],median=(v[3]+v[4])/2,max=v[-1])
  allrows.append(dict(name=name,eye=eyes[name],controls=controlrows,stats=stats,pooled=dict(min=min(vals),median=median,max=max(vals)),eye_rank=dict(less=sum(v<e for v in vals),equal=sum(v==e for v in vals),greater=sum(v>e for v in vals),total=24) if e is not None else None,label=label));write(R/'BASE_SURVIVAL1176.json',dict(rows=allrows))
 excess=[r for r in allrows if r['label']=='SURVIVAL_EXCESS'];rank=['COSTAS19','STERN17','PROUHET13','BEATTY17'];best=min(excess,key=lambda r:rank.index(r['name'])) if excess else max(allrows,key=lambda r:(r['pooled']['median'],-rank.index(r['name'])))
 write(R/'BASE_SELECTION1176.json',dict(selected=best['name'],rule='excess else latest control median, tie COSTAS19',row=best));clock('stage1_complete',selected=best['name']);checkpoint('stage1 exact Eye first deaths and96 control horizons')
if __name__=='__main__':main()
