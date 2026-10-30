from common745 import *
from study745 import run as produce,jobs,allocation,audit,resamples,rebuild

def seal(name):
 files=[p for p in P.iterdir() if p.suffix in ('.py','.cjs') or p.name in ('SETTINGS.json','PROTOCOL.json','CONTROL_LEDGER.json','CONTROL_CHECKLIST.json','CONTROLS.json','REPAIRS.json')]
 save(name,dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=[pin(p) for p in sorted(files)]))
def checkseal(name):
 for r in load(P/name)['files']:assert pin(ROOT/r['path'])==r,r['path']
def ledger_update(**kw):x=load(P/'CONTROL_LEDGER.json');x.update(kw);save('CONTROL_LEDGER.json',x);seal_control_state()
def frontier_run():
 clock('stage4_before');start=time.monotonic();assert load(P/'CONTROL_CHECKLIST.json')['status']=='PASS';seal('PRE_FRONTIER_SEAL.json');cells=[x+'__K0' for x in load(P/'SOURCE_AUDIT.json')['legal_settings']];js=jobs('frontier_final',64,cells,0,745062000,True)
 save('REDRAW_STUDY_CIPHER_BLOCK.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),seal=pin(P/'PRE_FRONTIER_SEAL.json'),namespace=745062000,controls='All VERDICT entries DONE, real serialized/faulty consumers complete; no source changes after this point'))
 rows,meta=produce('frontier_final',js,1200);fr=frontier(rows,cells);save('FRONTIER.json',fr);ledger_update(no_eligible=not fr['selected']);z=report(rows,cells,name='FRONTIER_TABLES',allocation=allocation(js),frontier_mode=True);resamples(rows,cells,frontier_mode=True);save('FRONTIER_VALIDATION.json',audit('frontier_final',[q['trial'] for q in js[:16]]));save('FRONTIER_REBUILD.json',rebuild(rows,cells,allocation(js),G/'frontier_final_empty_rebuild',True,'FRONTIER_TABLES'))
 # Rebuild the curve and eligibility table too, from serialized scored rows.
 assert frontier(list(stream(G/'frontier_final/rows.jsonl')),cells)==fr
 save('STAGE4.json',dict(status='COMPLETE',seconds=time.monotonic()-start,curve_label=fr['curve_label'],selected=fr['selected'],next='pilot' if fr['selected'] else 'Outputs: NO_ELIGIBLE_ARM'))
 if not fr['selected']:
  save('RESULT_STATE.json',dict(verdict='NO_ELIGIBLE_ARM',curve_label=fr['curve_label'],no_eligible=True,killed=False,pilot='NOT_APPLICABLE: no legal setting passed the frozen frontier',main='NOT_APPLICABLE: no frontier arm'))
 else:
  # Freeze the measured planning point before pilot; no guessed event rates.
  frows=[r for r in rows if r['id'] in fr['selected']];b=[r for r in rows if r['id']==BASES[0]];old=list(stream(ROOT/'results/marathon37_20261030/generated/pilot/rows.jsonl'));priornull=[r for r in old if r['id']=='RECORD_SLOTS__K0_NULL'];rates={a:dict(corner=sum(r['banded_C5'] for r in rows if r['id']==a)/64,E=sum(r['banded_E'] for r in rows if r['id']==a)/64) for a in fr['selected']};save('POWER_PLANNING.json',dict(status='FROZEN_BEFORE_PILOT',rates=rates,K0=dict(corner=sum(r['banded_C5'] for r in b)/64,E=sum(r['banded_E'] for r in b)/64),null=dict(corner=sum(r['C5'] for r in priornull)/len(priornull),E=sum(r['E'] for r in priornull)/len(priornull)),source='frontier64 per selected setting and K0; closest parent RECORD_SLOTS/K0 own-null64 from743; all exposed rates, conditional planning not estimated true law',couplings=['independent','maximally_nested','disjoint descriptive']))
 clock('stage4_checkpoint');assert time.monotonic()-start<=1500
if __name__=='__main__':frontier_run()

def pilot_run():
 from power745 import power
 clock('stage5_before');start=time.monotonic();fr=load(P/'FRONTIER.json');laws=[a.split('__')[0] for a in fr['selected']];cells=[a+'__'+m for a in laws for m in ('K0','IRREG_R6_3')];seal('PRE_PILOT_SEAL.json');js=jobs('pilot',256,cells,64,745100000);rows,meta=produce('pilot',js,1500);base=[r for r in rows if r['id']==BASES[0]];stats={a:kills([r for r in rows if r['id']==a],base) for a in cells};surv=[a for a in cells if not stats[a]['fires']];surv.sort(key=lambda a:(-sum(r['banded_C5'] for r in rows if r['id']==a),-C.quant([r['J'] for r in rows if r['id']==a],.05),cells.index(a)));ins=Prev.instrument(rows);chosen=surv[:2];sel=dict(kills=stats,survivors=surv,selected=chosen,instrument=ins);save('PILOT_SELECTION.json',sel);ledger_update(killed=not surv,instrument_pass=ins['pass']);z=report(rows,cells,allocation=allocation(js));t=time.monotonic();resamples(rows,cells);bs=time.monotonic()-t;t=time.monotonic();save('PILOT_VALIDATION.json',audit('pilot',[q['trial'] for q in js[:16]]));aud=time.monotonic()-t;save('PILOT_REBUILD.json',rebuild(rows,cells,allocation(js),G/'pilot_empty_rebuild'));save('PILOT_TABLES.json',z);(P/'PILOT_TABLES.md').write_text(markdown(z))
 if not surv or not ins['pass']:
  verdict='KILLED' if not surv else 'FAILED_CONTROL';save('RESULT_STATE.json',dict(verdict=verdict,pilot_selection=sel,main='NOT_APPLICABLE: all cells killed or instrument gate failed'));save('STAGE5.json',dict(status='COMPLETE',seconds=time.monotonic()-start,verdict=verdict));clock('stage5_checkpoint');return
 # Doubled measured forecast, respecting50-minute main and global delivery reserve.
 node=meta['node_components'];comp=meta['components'];oldroles=len(BASES)+len(cells);newroles=len(BASES)+len(chosen)
 def forecast(n):
  originals=n*newroles;nulls=512*newroles
  return 2*(node['base']/256*n+sum(node['cells'][a]/256*n for a in list(BASES)+chosen)+sum(node['nulls'][a]/64*512 for a in list(BASES)+chosen)+comp['physical_source']*originals/(256*oldroles)+comp['null_checks']*nulls/(64*oldroles)+comp['scoring']*(originals+nulls)/(320*oldroles)+bs*n/256*2+aud+30)
 available=min(3000,clock('allocation_before')-180);f2=forecast(2048);f1=forecast(1024);n=2048 if f2<=available else 1024 if f1<=available else 0
 al=dict(n=n,null_n=512,cells=chosen,forecast2048=f2,forecast1024=f1,available=available,status='PASS' if n else 'TIME_LIMIT')
 if n:
  al['powers']={a:power(a,n) for a in chosen};al['power_lower']={a:al['powers'][a]['qualification_lower'] for a in chosen}
 save('ALLOCATION.json',al);save('STAGE5.json',dict(status='COMPLETE',seconds=time.monotonic()-start,selection=sel,allocation=al));clock('stage5_checkpoint');assert time.monotonic()-start<=2100

def main_run():
 clock('stage6_before');start=time.monotonic();al=load(P/'ALLOCATION.json')
 if not al['n']:
  save('RESULT_STATE.json',dict(verdict='TIME_LIMIT',blocker='Neither doubled measured2048 nor1024 main forecast fits50minutes/global25minute reserve.'));return
 cells=al['cells'];seal('PRE_MAIN_SEAL.json');js=jobs('main',al['n'],cells,512,745200000);rows,meta=produce('main',js,2700);ledger_update(killed=False,no_eligible=False,power_lower=min(al['power_lower'].values()));z=report(rows,cells,allocation=allocation(js));resamples(rows,cells);save('MAIN_VALIDATION.json',audit('main',[q['trial'] for q in js[:16]]));save('MAIN_REBUILD.json',rebuild(rows,cells,allocation(js),G/'main_empty_rebuild'));save('RESULT_STATE.json',dict(verdicts={a:d['all']['verdict'] for a,d in z['cells'].items()},readable=False));save('STAGE6.json',dict(status='COMPLETE',seconds=time.monotonic()-start));clock('stage6_checkpoint');assert time.monotonic()-start<=3000
