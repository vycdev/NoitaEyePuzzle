"""Read-only984 gate audit and exact consumer replay; no new recovery credit."""
from m74g_1014_common import *
from m74g_1014_recount import parse
from m74g_1014_physical import replay

def main():
 clock('stage3_cl_gate_reuse_before');old=ROOT/'results/leading_free_naming_menu_984_20261103';gate=read(old/'GATE984_RESULT.json');freeze=read(old/'FREEZE984.json');ours=read(R/'CL_MENU_FREEZE1014.json');reuse=read(R/'CL_GATE_REUSE1014.json')
 assert gate['passed']and gate['recoveries']==4 and gate['control_keys']==gate['caps']==0
 assert freeze['shape']==ours['shape']and freeze['cap_seconds']==60
 assert reuse['comparison']['cap_rule'] in freeze['gate_rule']
 assert sha(G/'CL_engine')==reuse['comparison']['consumer_binary_sha256']
 rows=[]
 for g in gate['rows']:
  name=f'gate_p{g["plant"]}_m{g["hidden_index"]:04}';ip=old/'generated/inputs'/(name+'.in');op=old/'generated/outputs'/(name+'.jsonl');p=parse(ip)
  assert [p['A'],p['N'],p['B'],p['cap'],p['domain']]==[27,83,9,60,27**4];assert list(map(len,p['crib']))==ours['shape']
  hs=[json.loads(s)for s in op.read_text().splitlines()][:-1];assert len(hs)==1
  for h in hs:assert replay('CL',h['w'],h['q'],h['text'],p['ct'],27)==1027
  rows.append(dict(name=name,input_sha256=sha(ip),historical_output_sha256=sha(op),physical_characters=1027,parameters_match=True))
 # One true call and one empty historical null call replay byte-identically.
 idx=read(old/'GATE_CALL_INDEX984.json');null=next(x['name']for x in idx if x['tag'].startswith('gate_n'))
 names=[rows[0]['name'],null];replays=[]
 for name in names:
  ip=old/'generated/inputs'/(name+'.in');ref=old/'generated/outputs'/(name+'.jsonl');dest=G/'outputs'/f'CL_REUSE_{name}.jsonl'
  with ip.open()as fi,dest.open('w')as fo:subprocess.run([str(G/'CL_engine')],stdin=fi,stdout=fo,check=True,timeout=90)
  a=[json.loads(s)for s in ref.read_text().splitlines()];b=[json.loads(s)for s in dest.read_text().splitlines()];assert a[:-1]==b[:-1]
  for k in a[-1]:
   if k!='seconds':assert a[-1][k]==b[-1][k],k
  replays.append(dict(name=name,input_sha256=sha(ip),output_sha256=sha(dest),hits=b[-1]['hits'],status=b[-1]['status'],exact_witness_and_counters=True))
 write(R/'CL_GATE_REUSE_AUDIT1014.json',dict(passed=True,gate_reused=984,fresh_gate_attempted=False,recoveries=4,characters=[1027]*4,historical_null_wrong_keys=0,historical_caps=0,full_gate_calls=4008,records=rows,replays=replays,criteria_match=True,consumer=sha(G/'CL_engine'),rule_sha256=sha(old/'GATE984.md')))
 clock('stage3_cl_gate_reused',recoveries=4)
if __name__=='__main__':main()
