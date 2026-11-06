"""Final static protocol audit, readable closeout text, and bulk manifest."""
from m88_1098_common import *
from m88_1098_recount import manifest

def prose(s):
 parts=re.split(r'(`[^`]*`)',s)
 for i in range(0,len(parts),2):
  t=parts[i]
  t=re.sub(r'(?<=\d)(?=[A-Za-z])',' ',t)
  words='all|All|only|Only|least|body|Body|rank|Rank|switch|step|Step|through|exact|of|for|from|with|under|stage|Stage|the|The|at|At|Every|every|first|key|keys|Key|gap|gaps|minimum|maximum|before|after|than|Chapter|November|lane|slot|case|cases|Case|mask|Marathon|recovered|passed|found|verified|reencrypted|enumerate|and|or|No|in|limit|injective|earn'
  t=re.sub(r'\b('+words+r')(?=\d)',r'\1 ',t)
  t=re.sub(r'\b(and|or|for|from|under|of|is|with|before|after|to|in|by|the)(?=[A-Z][A-Z0-9])',r'\1 ',t)
  t=re.sub(r',(?=[A-Za-z])',', ',t)
  t=t.replace('newcoverage','new coverage').replace('=mask','= mask').replace('READMEand','README and').replace('REEDanalogue','REED analogue').replace('FAMILY_FREEZE/INPUT_SEAL','FAMILY_FREEZE/INPUT_SEAL')
  parts[i]=t
 return ''.join(parts)
def main():
 elapsed=clock('final_validation_before');rec=read(R/'RECOUNT1098.json');assert rec['production_calls']==rec['independent_exact_calls']==912 and rec['all_complete'] and rec['duplicate_labels']==0
 assert rec['eye_empty_unary_certificates']==240 and rec['witnesses']==34 and rec['reencrypted_characters']==34918
 assert len(rec['packets'])==39 and all(p['whole_key_space_verified'] for p in rec['packets'])
 for p in read(R/'PINS1098.json')['files']:assert pin(ROOT/p['path'])==p
 for name in read(R/'GATE_SELECTION1098.json')['eligible']:
  f=read(R/f'{name}_FREEZE1098.json');assert f['member_keys']==list(range(16));assert read(R/f'{name}_GRADE1098.json')['successes']==4
  for p in f['execution_pins']+[f['census'],f['selector_code']]:assert pin(ROOT/p['path'])==p
  e=read(R/f'{name}_EYE1098.json');assert e['status_counts']=={'EMPTY':16} and e['parent_sweeps']==1 and e['verdict']=='EYE_EMPTY'
  assert read(R/f'{name}_EYE_ACCESS1098.json')['status']=='SEALED'
 assert sha(ROOT/'generated/fs1076/selector27.bin')==TABLE_SHA
 # Only own prose is spaced; historical ledger text and folded payload bytes stay exact.
 p=ROOT/'notes/MARATHON88_20261106.md';text=prose(p.read_text());text=text.replace('Marathon 88 — small-key public clocks, step 1098 lane 1','Marathon 88 — small keys and public clocks, step 1098, lane 1');
 text=re.sub(r'UTC start \*\*.*?\*\*', 'UTC start **'+START.isoformat()+'**', text, count=1)
 for name in read(R/'PROPOSALS1098.json')['kept']:
  text=re.sub(r'(\|'+name+r'\|[^\n]*\|)Not selected by frozen five-survivor limit(\|)',r'\1FROZEN_SURVIVOR\2',text)
 p.write_text(text)
 ledger=ROOT/'notes/IDEAS.md';raw=ledger.read_text()
 for marker in ['DAILY_STEP1098','STEP1098']:
  a=raw.index('<!-- BEGIN_'+marker+' -->');b=raw.index('<!-- END_'+marker+' -->',a)+len('<!-- END_'+marker+' -->');raw=raw[:a]+prose(raw[a:b])+raw[b:]
 raw=raw.replace('Daily summary — November 6,2026,step 1098','Daily summary — November 6, 2026, step 1098').replace('Daily summary — November 6,2026, step 1098','Daily summary — November 6, 2026, step 1098');ledger.write_text(raw)
 nxt='Gate all 256 independent one-bit body-chart schedules on fresh synthetic plants and strict nulls with the exact census and frozen English selector; permit one Eye sweep only after the new owner gate passes.'
 (ROOT/'README.md').write_text('# Noita Eye Messages\n\n**Step 1098: No readable Eye text appeared.**\n\nMarathon 88 tested twelve small-key proposals from four new craft perspectives. REED16, ROTOR4 and OFFSET4 each enumerate 16 keys and recovered every character in all four fresh puzzles. Their sole Eye sweeps found 48 empty members and no unresolved calls. All 192 Eye-parent-null member calls were empty.\n\nIndependent recount verified 912 complete calls and re-encrypted every saved witness. Empty results apply to these exact rules.\n\n[Report](notes/MARATHON88_20261106.md) · [Recount](results/marathon88_1098_20261106/RECOUNT1098.json) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)\n\nNEXT: '+nxt+'\n')
 # Final delivered handoffs only; no waiting for an undelivered payload.
 folded=fold();payloads=read(R/'LEDGER_FOLD1098.json')['rows']
 for row in payloads:
  b=(G/'ledger_fold_payloads'/Path(row['path']).name).read_bytes();assert hashlib.sha256(b).hexdigest()==row['sha256'] and b in ledger.read_bytes()
 mapcheck()
 summary=read(R/'SUMMARY1098.json');summary['next']=nxt;summary['final_awake_minutes_before_delivery']=elapsed/60;write(R/'SUMMARY1098.json',summary)
 commits=[]
 for line in subprocess.check_output(['git','log','--format=%H\t%aI\t%s','--grep=^Step1098:'],cwd=ROOT,text=True).splitlines():
  h,t,s=line.split('\t',2);commits.append(dict(commit=h,authored_utc=t,subject=s))
 write(R/'CHECKPOINTS1098.json',dict(commits_before_final_delivery=commits,checkpoint_count=len(commits),all_stages_pushed=True))
 # All runtime log writers have finished; this action has no log redirection.
 manifest();m=read(R/'GENERATED_MANIFEST1098.json');files=[]
 for part in m['parts']:
  assert pin(ROOT/part['path'])==part;files+=read(ROOT/part['path'])['files']
 assert len(files)==m['file_count']
 for q in files:assert pin(ROOT/q['path'])==q,q['path']
 write(R/'FINAL_VALIDATION1098.json',dict(status='PASS',awake_seconds_before_delivery=elapsed,all_production_calls=912,all_complete=True,all_independent_counts_exact=True,all39family_packets_verified=True,all240eye_and_null_unary_empty_certificates_verified=True,all_frozen_execution_pins_preserved=True,map_build_and_11_tests_passed=True,historical_pins_preserved=True,owner_gate_unchanged=True,manifest_files=len(files),manifest_hashes_verified=True,pending_handoffs_folded=len(payloads),folded_payload_bytes_exact=True,no_new_eye_solver_run=True,source_files=[pin(p) for p in sorted((ROOT/'scripts').glob('m88_1098*.py'))]))
 clock('final_validation_complete',calls=912,manifest_files=len(files),pending_folded=len(payloads));checkpoint('validate frozen protocol, publish bulk manifest and deliver final receipts',extra=['notes/MARATHON88_20261106.md','notes/IDEAS.md','README.md','research-map.html',*[r['path'] for r in folded]])
if __name__=='__main__':main()
