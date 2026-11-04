"""Pins and frozen synthetic replay; no actual-input access."""
from fw1009_common import *
def main():
 clock('stage0_before')
 files={}
 for p in sorted(list((ROOT/'scripts').glob('fn1004_*.py'))+list((ROOT/'scripts').glob('m72_1002_*.py'))):files[str(p.relative_to(ROOT))]=dict(sha256=sha(p),bytes=p.stat().st_size)
 historical=read(OLD/'PINS1004.json')
 for p,v in historical['files'].items():assert sha(ROOT/p)==v['sha256'];files[p]=v
 receipts=['MENU1004.json','GATE1004.json','EYE_RUN1004.json','CAPS1004.json','REQUEST_DRAFT_1004.json','FREEZE1004.json','GATE_INPUT_SEAL1004.json','GATE_OUTPUT_SEAL1004.json']
 receipts += [p.name for p in OLD.glob('EYE_NULL_CERTS_*_1004.json')]+[p.name for p in OLD.glob('*OUTPUT_SEAL1004.json')]
 for n in receipts:files[str((OLD/n).relative_to(ROOT))]=dict(sha256=sha(OLD/n),bytes=(OLD/n).stat().st_size)
 for p,h in read(OLD/'BUILD1004.json').items():
  assert sha(ROOT/p)==h;dest=G/Path(p).relative_to(OG.relative_to(ROOT));dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/p,dest);files[p]=dict(sha256=h,bytes=(ROOT/p).stat().st_size)
 shutil.copy2(G/'null1004.dylib',G/'null1009.dylib')
 pin=dict(start_utc=START.isoformat(),head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),files=files,packet_metadata_only=historical['packet_metadata_only'],packet_read=False,packet_hash=False,workers=1)
 write(R/'PINS1009.json',pin)
 # Execute the historical reproduction helper with only its output scope relocated.
 # All cached inputs remain historical/read-only; scientific generation is unchanged.
 source=(ROOT/'scripts/fn1004_reproduce.py').read_text();old="scope=MAIN_G/('reproduction_'";new="scope=(ROOT/'results/finnish_wordstart_1009_20261104/generated')/('reproduction_'";assert source.count(old)==1
 source=source.replace(old,new);sys.argv=['scripts/fn1004_reproduce.py'];ns={'__name__':'__main__','__file__':str(ROOT/'scripts/fn1004_reproduce.py')};exec(compile(source,ns['__file__'],'exec'),ns)
 reps=sorted(G.glob('reproduction_*/REPRODUCTION1004.json'));rep=read(reps[-1]);write(R/'REPLAY1009.json',dict(generator_replay=rep,helper='scripts/fn1004_reproduce.py',only_adaptation='outputscope relocated to step1009; all input snapshots read-only',eye_access=False))
 # One complete unknown-key truth search for each A27 arm, using the original gate input.
 from fw1009_search import call,hits
 from fw1009_physical import encrypt
 rr=[]
 f=read(OLD/'FREEZE1004.json')
 for arm in ['KAL_FI_R2_A27','KAL_FI_R1_A27']:
  a=next(a for a in f['arms']if a['arm']==arm);ans=read(OG/'answers'/f'GATE_{arm}_0.json');ct=read(OG/'inputs'/f'GATE_{arm}_0.json')['ct'];crib=[b[:n]for b,n in zip(ans['text'],a['shape'])]
  s=call('REPLAY_'+arm,a['model'],ct,crib,A=27,cap=60);hh=hits(s['name']);assert hh and all(h['text']==ans['text']and encrypt(a['model'],h['w'],h['q'],h['text'],27)==ct for h in hh);rr.append(dict(arm=arm,correct=1027,keys=len(hh),physical=s))
 replay=read(R/'REPLAY1009.json');replay['gate_truth_replays']=rr;write(R/'REPLAY1009.json',replay);clock('stage0_checkpoint',positive_seals=24,exact_gate_replays=len(rr))
if __name__=='__main__':main()
