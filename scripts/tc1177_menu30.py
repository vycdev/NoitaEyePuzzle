"""A30 literal-menu port, only after its own fresh C12 owner gate passes."""
from tc1177_common import *
from tc1177_prefilter30 import Prefilter,numeric,tables
from tc1177_menu import parent
from tc1177_run import call
from tc1177_checkpoint import checkpoint
from tc1177_decoder import independent_encrypt
ABC30='abcdefghijklmnopqrstuvwxyzåäö '

def main():
 clock('stageF_A30_menu_before');gate=read(R/'OWNER_GATE30_1177.json');assert gate['status']=='PASS'and gate['successes']>=3 and all(r.get('unreadable_certified')for r in gate['rows'][4:])
 boundary=DEADLINE-dt.timedelta(minutes=15);freeze=dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),gate=pin(R/'OWNER_GATE30_1177.json'),model='Exact TOFFOLI19/A30,abcdefghijklmnopqrstuvwxyzåäö(space); English literal1172menu, unknown83label naming,19independent phases, same public charts/body resets',rung='C12opening-menu only; NOT ciphertext-only recovery',menu=pin(G/'menu/MENU4096.json'),decoy=pin(G/'menu/DECOYS4096.json'),null512=pin(G/'menu/NULL_MENU512.json'),order=pin(G/'menu/INTERLEAVE.json'),parent_seeds=[1177320000,1177320001],child_seconds=600,solver_seconds=590,absolute_call_boundary=boundary.isoformat(),admission='Every full600second cap must fit before boundary; all entries prefiltered, uncalled survivors UNRUN. Same interleave followed by512entries on each fresh strict parent.',readability='Every SAT plaintext sealed then read in full in A30; no language-score selection',code=[pin(ROOT/p)for p in ['scripts/tc1177_menu30.py','scripts/tc1177_named30.py','scripts/tc1177_prefilter30.py','scripts/tc1177_decoder.py','scripts/tc1177_run.py','scripts/tc1177_nulls.py','scripts/tc1177_reference.py']],packet=pin(G/'inputs/eye_once.json'),source_prior='Gate and menu are conditional on fresh English public-source priors in A30, with no Finnish-prior validation.',original_source_reads=0)
 write(R/'FREEZE30_1177.json',freeze);checkpoint('passed A30 gate literal menu freeze before cached Eye access')
 ct=read(G/'inputs/eye_once.json')['ciphertext'];nulls=[parent(ct,s)['ciphertext']for s in freeze['parent_seeds']];targets=dict(menu=ct,decoy=ct,parent0=nulls[0],parent1=nulls[1]);banks={k:read(ROOT/freeze[field]['path'])for k,field in [('menu','menu'),('decoy','decoy'),('parent0','null512'),('parent1','null512')]};order=read(G/'menu/INTERLEAVE.json')+[(k,i)for k in ('parent0','parent1')for i in range(512)];pfs={k:Prefilter(v)for k,v in targets.items()};tables();rows=[];views=[];elapsed=0
 for pos,(kind,i)in enumerate(order):
  entry=banks[kind][i];pre=pfs[kind].run(numeric(entry['prefixes']));tag=f'menu30_{kind}_{i:04d}';row=dict(kind=kind,index=i,entry_id=entry['id'],entry_sha256=digest(entry),prefilter=pre)
  if pre['status']=='UNSAT':row['status']='UNSAT'
  elif(boundary-dt.datetime.now(dt.timezone.utc)).total_seconds()<620:row.update(status='UNRUN',reason='Full frozen600second cap does not fit before closeout boundary')
  else:
   tick=time.monotonic();z=call(dict(name='TOFFOLI19',ct=targets[kind],crib=numeric(entry['prefixes']),seconds=590,horizons=True),tag,600,engine='named30');elapsed+=time.monotonic()-tick;row.update(status=z['status'],output=pin(G/f'outputs/{tag}.json'));write(G/f'outputs/SEAL_{tag}.json',dict(input=pin(G/f'inputs/{tag}.json'),output=row['output'],utc=dt.datetime.now(dt.timezone.utc).isoformat()))
   if z['status']=='SAT':
    assert independent_encrypt(z['plaintext'],z['key'],z['sigma'],30)==targets[kind];view=dict(tag=tag,kind=kind,output=row['output'],text=[''.join(ABC30[a]for a in body)for body in z['plaintext']],full_text_review='PENDING');views.append(view);write(R/'A30_SAT_REVIEWS1177.json',dict(rows=views));print('A30_SEALED_SAT_TEXT',canon(view),flush=True)
  rows.append(row)
  if pos%256==255:summary(rows,elapsed);print('A30_MENU_PROGRESS',pos+1,flush=True)
 summary(rows,elapsed);write(R/'REQUEST_DRAFT_1177_A30_MENU_READY.json',dict(unsubmitted=True,status='READY'if any(r['status']=='UNRUN'for r in rows)else'EMPTY_COMPLETE',freeze=pin(R/'FREEZE30_1177.json'),remaining=[dict(kind=r['kind'],index=r['index'],entry_sha256=r['entry_sha256'])for r in rows if r['status']=='UNRUN']))
 clock('stageF_A30_menu_complete',counts=read(R/'MENU30_1177.json')['counts']);checkpoint('A30 literal menu disposition')
def summary(rows,seconds):
 write(G/'MENU30_ROWS1177.json',rows);write(R/'MENU30_1177.json',dict(completed=len(rows),total=9216,counts={k:dict(collections.Counter(r['status']for r in rows if r['kind']==k))for k in('menu','decoy','parent0','parent1')},full_seconds=seconds,prefilter_unsat=sum(r['prefilter']['status']=='UNSAT'for r in rows),rows=pin(G/'MENU30_ROWS1177.json')))
if __name__=='__main__':main()
