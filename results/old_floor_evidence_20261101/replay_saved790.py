print('790_SAVED_REPRODUCTION_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common790 import *
import common790 as C790
import observe790 as O
import census790 as Z
import pilot790 as T
import attribute790 as A
import null790 as N
import conditional790 as Q
import protocol790 as P
import protocol_controls790 as PC
import production_control790 as FC
import validate790 as V
import rebuild790 as E

def main():
 import argparse
 ap=argparse.ArgumentParser(description='Regenerate all ignored reductions from the exact saved synthetic studies, never their source/key schedulers. No original output is overwritten.')
 ap.add_argument('--out',required=True);ap.add_argument('--execution-start-utc',default='now');args=ap.parse_args()
 originalD,originalG=D,G;out=pathlib.Path(args.out).resolve();assert out.is_relative_to(originalG)and not out.exists();out.mkdir(parents=True);newG=out/'generated';(newG/'tmp').mkdir(parents=True);(newG/'cache').mkdir()
 start=datetime.datetime.now(datetime.timezone.utc)if args.execution_start_utc=='now'else datetime.datetime.fromisoformat(args.execution_start_utc)
 # Storage/clock-only adapter. Scientific source/key/row laws, original order,
 # detector, graph observer, predicates, thresholds and selections are unchanged.
 def local_save(n,x,base=None):
  p=(out if base is None else pathlib.Path(base))/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
 mods=[C790,O,Z,T,A,N,Q,P,PC,FC,V,E]
 for m in mods:m.D=out;m.G=newG;m.START=start;m.save=local_save
 os.environ.update(TMPDIR=str(newG/'tmp'),XDG_CACHE_HOME=str(newG/'cache'))
 for n in ['INPUT_PINS.json','ROW_INDEX.json']:local_save(n,read(originalD/n))
 local_save('EXECUTION_ADAPTER.json',dict(execution_start_utc=start.isoformat(),storage=str(out),native_libraries_loaded_read_only=str(originalG),science_changed=False,new_keys_or_ciphertexts=0,source_scheduler_imports=0))
 C790.clock('saved_regeneration_before')
 T.main();Z.main();A.main();N.main();Q.main();FC.main();P.main();PC.main()
 # Validation's own-child collection receipt is a bound original runtime
 # control, not a regenerated source or cipher. Reuse that exact receipt.
 local_save('collect_control_0.watch.json',read(originalG/'collect_control_0.watch.json'),newG)
 V.main()
 sys.argv=['rebuild790.py','--out',str(newG/'all_tables_empty')];E.main()
 for name in ['CENSUS_ALL.json','CENSUS.md','CENSUS_782.json','CENSUS_787.json','NULLS.json']:
  assert(newG/'census'/name).read_bytes()==(originalG/'census'/name).read_bytes(),name
 assert canon(read(newG/'ATTRIBUTION_ALL.json')['groups'])==canon(read(originalG/'ATTRIBUTION_ALL.json')['groups'])
 assert canon(read(newG/'CONDITIONAL_ALL.json'))==canon(read(originalG/'CONDITIONAL_ALL.json'))
 assert canon(read(out/'POWER.json'))==canon(read(originalD/'POWER.json'))
 assert canon(read(out/'PROSPECTIVE_PROTOCOL.json'))==canon(read(originalD/'PROSPECTIVE_PROTOCOL.json'))
 receipt=dict(status='PASS',storage=str(out.relative_to(ROOT)),original_scientific_outputs_identical=True,ignored_bulk_regenerated_from_saved_studies=True,source_key_ciphertext_draws=0,clock=C790.clock('saved_regeneration_checkpoint'))
 local_save('REPRODUCTION_VALIDATION.json',receipt);local_save('SAVED_REPRODUCTION.json',receipt,originalD)
 print(canon(receipt),flush=True)
if __name__=='__main__':main()
