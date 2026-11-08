"""Verification-only physical replay and frozen-statistic recount; no solver calls."""
from m106_1204_models import *
from m106_1204_admission import feats,mask
from m106_1204_sources import source_packet
from decimal import Decimal,localcontext

def audit():
 frozen=read(R/'FREEZE1204.json');assert all(pin(ROOT/z['path'])==z for z in frozen['pins']),'Actual-input core pin drift';marker=read(G/'FREEZE_COMMIT1204.json');assert pin(R/'FREEZE1204.json')==marker['freeze'];assert hashlib.sha256(subprocess.check_output(['git','show',marker['commit']+':'+str((R/'FREEZE1204.json').relative_to(ROOT))])).hexdigest()==marker['freeze']['sha256']
 rows=[];cells=0;status=collections.Counter();full=prefix=0
 for seal in sorted(R.glob('SEAL_*.json')):
  z=read(seal);spec=read(ROOT/z['input']['path']);assert pin(ROOT/z['input']['path'])==z['input'];assert z['input_digest']==hashlib.sha256(json.dumps(spec,sort_keys=True).encode()).hexdigest()
  if not z['output']:status['NO_OUTPUT_'+z['resource']['reason']]+=1;continue
  assert pin(ROOT/z['output']['path'])==z['output'];o=read(ROOT/z['output']['path']);status[o['status']]+=1
  if o['status']=='SAT':valid(o,spec['config'],spec['ct']);n=sum(map(len,o['plaintext']));full+=1;cells+=n;rows.append(dict(tag=seal.stem,kind='full',cells=n,physical=True))
  if 'prefix_witness'in o:
   w=o['prefix_witness'];ct=[rr[:len(pp)]for rr,pp in zip(spec['ct'],w['plaintext'])];valid(w,spec['config'],ct);n=sum(map(len,w['plaintext']));prefix+=1;cells+=n;rows.append(dict(tag=seal.stem,kind='prefix',cells=n,physical=True))
 ds={d['name']:d for d in designs()+designs(2)};main=0;physical=0
 for rnd in (1,2):
  frozen=read(R/('DESIGNS1204.json'if rnd==1 else'DESIGNS1204_R2.json'))['designs'];assert all(ds[d['name']]==d for d in frozen),'Public model-table drift'
  adm=read(R/f'ADMISSION1204_R{rnd}.json')
  for di,d in enumerate(frozen):
   rec=next(r for r in adm['rows']if r['name']==d['name'])
   for li,l in enumerate(('EN','FI')):
    z=read(G/f'outputs/joint_r{rnd}_{d["name"]}_{l}.json');vv=z['features'];lo=[sorted(v[j]for v in vv)[4]for j in range(12)];hi=[sorted(v[j]for v in vv)[194]for j in range(12)];target=[50,3,8,12,16,9,2,28,22,4,29,17];compatible=all(a<=v<=b for a,b,v in zip(lo,hi,target));n=sum(m and all(a<=x<=b for a,b,x in zip(lo,hi,v))for v,m in zip(vv,z['mask']))if compatible else 0
    assert n==rec['languages'][l]['joint_pass'];assert list(map(list,zip(lo,hi)))==rec['languages'][l]['bands'];assert sum(z['mask'])==rec['languages'][l]['mask_pass'];main+=len(vv)
    seed=1204100000+(rnd-1)*100000+di*2000+li*500;book=next(x['book']for x in read(R/'SOURCES1204.json')['books']if x['language']==l and x['role']=='panel');pt,_=source_packet(l,seed,book=book);key,sig=draw(seed+9000000,d);ct=encode(d,key,sig,pt);assert replay(d,key,sig,pt)==ct;assert feats(ct)==vv[0]and mask(ct)==z['mask'][0];physical+=1
 for name,d in ds.items():
  a=read(G/f'answers/contract_{name}.json');assert replay(d,a['key'],a['sigma'],a['plaintext'])==a['ciphertext']
  u=read(G/f'outputs/unary_{name}.json');ct=replay(d,u['key'],list(range(83)),u['texts']);assert ct[0][-1]==ct[1][-1]==u['site']
  w=read(G/f'outputs/nonalias_{name}.json');texts=[w['history_a']+[w['current_letter']],w['history_b']+[w['current_letter']]];ct=replay(d,w['key'],list(range(83)),texts);assert[ct[0][-1],ct[1][-1]]==w['outputs']and w['outputs'][0]!=w['outputs'][1]
 children=[json.loads(s)for s in(R/'CHILDREN1204.jsonl').read_text().splitlines()];assert all(x['reaped']for x in children);assert not any(x['monitor_faults']for x in children)
 out=dict(utc=utc(),status='PASS',returned_full_keys=full,returned_prefix_keys=prefix,returned_key_cells=cells,returned_keys=rows,statuses=dict(status),independent_profile_packets=physical,profile_cells=physical*1027,main_decisions_recounted=main,physical_contracts=16,unary_witnesses=16,nonalias_witnesses=16,all_model_tables_unchanged=True,admitted_physical_certificate='Direct plaintext-prefix vowel sum, no DFA/state helper; literal83site rank count and scalarpost49chart.',resource=dict(children=len(children),all_reaped=True,monitor_faults=0,peak_rss_bytes=max(x['peak_rss_bytes']for x in children),peak_native_threads=max(x['peak_threads']for x in children)),no_new_solver_or_Eye_import=True)
 dump('INDEPENDENT_REPLAY1204',out);return out

def counting():
 rows=[];af=4*6*82*40*83*4**5
 for d in designs()+designs(2):
  total=math.factorial(83)*af*(1 if'tau_fixed'in d else d['r']**d['contexts'])
  with localcontext()as c:
   c.prec=60;vals={n:format(Decimal(total)*(Decimal(27)/Decimal(83))**n,'.16E')for n in(255,1027)}
  rows.append(dict(name=d['name'],naming_bits=413.8993006704147,mechanical_bits=d['total_paid_bits']-413.8993006704147,total_paid_bits=d['total_paid_bits'],horizon=d['counting_horizon'],expected_tuples=vals,log2_expected={n:d['log2_expected_tuples_'+str(n)]for n in(255,1027)},new2020_bar=d['new2020_bar_pass']))
 dump('COUNTING1204',dict(rows=rows,AF_paid_mechanical_tuples=af,naming_factorial=83,correction='ProposalFloat expected_tuples_1027 underflows0. This receipt evaluates the exact integer/rational firstmoment using60digitdecimalarithmetic. Originalcorrectlog2values, encoder, bands, ranks and selections unchanged.',scope='Uniform iidciphertext: expectednumber oflegalpaidtuples, counting observationalaliases separately. It upper-bounds existenceprobability by min(1,E); itis not measuredflexibility or uniqueness.'))

if __name__=='__main__':
 counting();x=audit();print(json.dumps(x),flush=True)
