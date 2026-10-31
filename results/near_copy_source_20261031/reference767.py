print('767_REFERENCE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common767 import *
class Reference(Node):
 def spawn(self):
  self.log=(G/'reference_node.log').open('a');self.p=subprocess.Popen(['node','--single-threaded','--v8-pool-size=1',str(P/'reference767.cjs')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.log,text=True,bufsize=1);self.started=time.monotonic();self.ready=False
def run():
 clock('reference_import_before',delivery=True);legal=set(load(P/'SOURCE_AUDIT.json')['legal_settings']);targets={}
 for s in stream(G/'source_audit/sources.jsonl'):
  if s['law']in legal and s['law']not in targets:targets[s['law']]=s
 checks=[]
 with Reference()as node:
  for law,s in targets.items():
   q=node.call(dict(source=s));assert q['source_sha256']==sha(ROOT/'results/whole_window_source_20261031/source757.cjs')and q['pack_sha256']==sha(ROOT/'results/whole_window_source_20261031/laws757.cjs')and q['whole_final_text_check'];checks.append(dict(law=law,**q))
 save('PRIOR_PACK_REFERENCE_IMPORT.json',dict(status='LATE_DESCRIPTIVE',no_verdict_credit=True,source_module_imported_before_cohorts=True,original_pack_module_byte_pinned_before_cohorts=True,explicit_original_pack_import_and_check_timing='delivery reference audit; not retroactive Stage0 control credit',unchanged_original_modules=True,checks=checks,clock=clock('reference_import_checkpoint',delivery=True)))
