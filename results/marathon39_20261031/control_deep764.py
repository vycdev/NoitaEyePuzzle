print('764_CONTROL_DEEP',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from controls764 import *
def main():
 t=time.monotonic();clock('stage4_deep_before');seal(load(P/'CONTROL_LEDGER.json'));native();p=next(stream(G/'menu/packets.jsonl'));sq=p['S'];flat=np.concatenate(sq);H=hits(sq);keep=~np.isin(V.KEY,V.mask_keys(H));hit=flat[V.X]==flat[V.Y];correct=V.surface(sq,H);wronglag=V.R[:,7]-np.maximum(np.array(OPEN)[V.R[:,5]],np.array(OPEN)[V.R[:,6]]);li=np.searchsorted(np.array([8,16,32,64]),wronglag,side='left');wrongC=np.bincount((V.R[:,3]*5+li)[keep&hit],minlength=35);wrongOp=np.bincount((V.R[:,3]*5+li)[keep],minlength=35);assert wrongC.tolist()!=correct['M']['C']or wrongOp.tolist()!=correct['M']['Op']
 Hfixture=[dict(i=0,j=2,start=33,other_start=37,length=6)];goodkeep=~np.isin(V.KEY,V.mask_keys(Hfixture));badkeep=~np.isin(V.KEY,V.mask_keys(Hfixture,wrong=True));goodop=np.bincount(V.B[goodkeep],minlength=35);badop=np.bincount(V.B[badkeep],minlength=35);assert goodop.tolist()!=badop.tolist()
 s=state();fake=copy.deepcopy(load(P/'CATALOG.json'));fake['laws'][0]['scoreboard_family']='Unknown';dst=G/'control_rehearsal/late_family.json';save(dst.name,fake,dst.parent);assert rejected(lambda:catalog_guard(s,dst))
 r=fixture_row(next(stream(G/'menu/rows.jsonl')),764090099,'TWIN41_R6C3',True);r['lag'][16]-=15;r['S2']=45;r['bins'][3]-=15;r['E8']=sum(r['lag'][:8])/45;r.update(R.gates(r));validate([r]);bad=copy.deepcopy(r);bad['gates']['S2_band']=45<r['S2']<=95;bad['CM']=all(bad['gates'].values());assert rejected(lambda:validate([bad]))
 z=load(P/'FAULTY_CONSUMERS.json');z['deep_actual_consumers']=dict(wrong_fork_C_and_Op_rejected=True,wrong_offset_mask_Op_rejected=True,exclusive45_full_row_rejected=True,late_family_real_catalog_guard_rejected=True);save('FAULTY_CONSUMERS.json',z)
 save('CONTROL_DEEP.json',dict(status='PASS',wrong_lag_C_sha256=digest(wrongC.tolist()),correct_C_sha256=digest(correct['M']['C']),wrong_mask_Op_sha256=digest(badop.tolist()),correct_mask_Op_sha256=digest(goodop.tolist()),catalog_guard_used_by_finalizer=True,values_changed=False))
 z=load(P/'CONTROLS.json');z['deeper_wrong_consumer_receipt']=sha(P/'CONTROL_DEEP.json');z['wrong_consumers']=sha(P/'FAULTY_CONSUMERS.json');save('CONTROLS.json',z);s=state();seal(s);save('PRE_STAGE5_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),checklist_sha256=sha(P/'CONTROL_CHECKLIST.json'),catalog_sha256=sha(P/'CATALOG.json'),code={p.name:sha(p)for p in P.iterdir()if p.suffix in('.py','.cpp','.cjs')},ledger_sha256=sha(P/'CONTROL_LEDGER.json'),null_adapter_unchanged759=True));checkpoint('stage4_deep',t,status='PASS')
if __name__=='__main__':main()
