"""Separate-code audit of full domains, supplied positions and reused packets."""
from nfn994_common import *
from nfn994_recount import parse

def main():
 clock('stage5_input_audit_before');start=time.monotonic();rows=[]
 for raw in(G/'calls.jsonl').read_text().splitlines():
  rec=json.loads(raw);name=rec['name'];parts=name.split('_');stage=parts[0]
  if stage not in ['pilot','ladder','fallback','gate']:continue
  data=parse(G/'inputs'/(name+'.in'));n=data['n'];model=rec['model'];j=int(parts[1]);i=int(parts[-2]);ansstage='ladder'if stage=='fallback'else stage;ans=read(G/'answers'/f'{ansstage}_{j}_{i}.json');assert n==rec['n']==len(ALPH[ans['alpha']])
  expected=[[0],[0],[0],[0]]if model=='M63_G1'else[list(range(n))for _ in range(4)]if model=='CL'else[list(range(n if model=='M61_A4'else 42-n)),list(range(n)),[0],[0]]
  assert data['dom']==expected and data['q']==[-1]*83 and data['mode']==data['fault']==0 and data['skip']==-1;validate_framing(data['ct'])
  if stage=='pilot':expected_crib=ans['text'];expected_cap=60
  elif stage=='ladder':
   rung=[0,.5,1][int(parts[2][1:])];expected_crib=[text[:math.floor(length*rung)]for text,length in zip(ans['text'],OPEN)];expected_cap=60
  else:expected_crib=[[]for _ in range(9)];expected_cap=300 if stage=='fallback'else 1800
  assert data['crib']==expected_crib and data['cap']==expected_cap
  if stage=='fallback':
   oldname=f'ladder_{j}_r0_{i}_{parts[-1]}';old=(G/'inputs'/(oldname+'.in')).read_text().split();new=(G/'inputs'/(name+'.in')).read_text().split();assert old[:4]+old[5:]==new[:4]+new[5:]and float(old[4])==60 and float(new[4])==300
  rows.append(dict(name=name,model=model,alphabet=ans['alpha'],paid_keys=math.prod(map(len,expected)),supplied_positions=sum(map(len,expected_crib)),cap=expected_cap,all_naming_entries_free=True))
 write(R/'INPUT_RECOUNT994.json',dict(status='PASS',calls=len(rows),rows=rows,full_keyword_domains_checked=True,crib_free_calls=sum(x['supplied_positions']==0 for x in rows),fallback_packets_identical_except_cap=True))
 charge('separate_input_audit',time.monotonic()-start);clock('stage5_input_audit_checkpoint',calls=len(rows))
if __name__=='__main__':main()
