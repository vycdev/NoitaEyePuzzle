"""Fresh controls after an overbroad null-verifier assertion; no pilot grading."""
from m60_common import *
from m60_models import *
from m60_frame import map_packet
from m60_nulls import null904
from m60_screen import passage_details

def strongset(x):return {(z['length'],z['within_passage_start'],z['strength'],z['literal_fraction']) for z in x['matches'] if z['strong']}
def preserves(parent,child,pairs):return all(strongset(a)<=strongset(b) for a,b in zip(passage_details(parent,pairs),passage_details(child,pairs)))
def main():
 checkpoint('pilot_before_fresh_repair_controls');start=time.monotonic();rows=[]
 for mi,m in enumerate(['E1','E5','E3']):
  for i in range(2):
   src=map_packet(120,934090000+mi*100+i);key=draw_key(m,random.Random(934091000+mi*100+i));ct=encode(m,key,src['plaintext'])
   assert inverse(m,key,ct)==src['plaintext']
   nn,cert=null904(ct,934092000+mi*100+i);assert nn is not None and preserves(ct,nn,src['pairs'])
   # Physical fault: replace a cell used by an actual strong witness. At least
   # one old equality/isomorph or its literal/strength certificate must fail.
   details=passage_details(ct,src['pairs']);fault=False
   for pair,d in zip(src['pairs'],details):
    strong=[v for v in d['matches'] if v['strong']]
    if not strong:continue
    b,s,c,t,n=pair;hit=strong[0];loc=s+hit['within_passage_start'];bad=[v.copy() for v in nn];bad[b][loc]=(bad[b][loc]+1)%83
    if not preserves(ct,bad,src['pairs']):fault=True;break
   assert fault
   rows.append(dict(model=m,index=i,known_key_exact=True,null_strong_map_certified=True,physical_null_fault_detected=True,certificate=cert))
 result=dict(pass_controls=True,rows=rows,seconds=time.monotonic()-start)
 write(R/'REPAIR_CONTROLS.json',result);charge('fresh_repair_controls',result['seconds']);checkpoint('pilot_fresh_repair_controls_complete',controls=6)
 write(R/'REPAIRS.json',dict(early_shell_path='python was absent from the shell PATH; use explicit /Users/vycdev/eyeloop/venv/bin/python. No simulation launched in that failed shell.',pilot_build1='Caught assertion before any solver call: verifier wrongly required preservation of every weak equality-pattern window, whereas unchanged904 detector protects repeat-rich spans. Six-case development diagnosis found605 lost weak windows,0 lost strong windows, all in E1 case1. No false result or answer grade produced.',repair='Restrict the extra explicit-passage assertion to the pinned strong criterion. Native904 kernel/wrapper and all ciphers/search/ranking unchanged. Original pilot freeze and partial generated files preserved; fresh R2 source/key/null namespaces and fresh six-case controls before all pilot searches.',fresh_controls_pass=True,failed_attempt_searches=0,old_freeze_sha256=sha(R/'PILOT_BUILD1_FREEZE.json')))
if __name__=='__main__':main()
