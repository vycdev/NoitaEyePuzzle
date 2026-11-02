"""Full-six-symbol null completion audit, capped at ten minutes, one worker."""
from nulls904 import *
def run():
 assert read(R/'PILOT.json')['pass_pilot'],'Pilot must pass first'
 checkpoint('stage3_full_null_before');t=time.monotonic();A=read(R/'HELDOUT.json')['passing_alphabets'][0];q=none(A,904510000);case='full_null_NONE';inp=dict(case=case,A=A,kind='NONE',ciphertext=q['ciphertext'],fixed=[-1]*6)
 write(G/'full_null_input.json',inp);write(G/'full_null_sealed_answer.json',q);write(R/'FULL_NULL_COMMITMENT.json',dict(input_sha256=sha(G/'full_null_input.json'),answer_sha256=sha(G/'full_null_sealed_answer.json'),unknown_symbols=6,record_budget_seconds=600,search_budget_seconds=599.0,seed=904510000,rule_sha256=sha(R/'READABILITY.md'),utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 # Solver call uses only public input. No truth is opened before output seal.
 native=Native();ls,lr=native.labels(inp['ciphertext'],A);nfull=countwords(A,ls,[-1]*6);s=native.search(inp['ciphertext'],A,[-1]*6,cap=599.,labelset=ls);s.update(case=case,A=A,kind='NONE',label_filter=lr,full_word_checks=nfull,input_sha256=sha(G/'full_null_input.json'))
 write(G/'full_null_output.json',s);write(R/'FULL_NULL_SEAL.json',dict(output_sha256=sha(G/'full_null_output.json'),sealed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),answers_opened=False))
 checker=load('fullnull_physical904',R/'checker898_reused904.py');reencrypt=None
 if s['best_key']:
  reencrypt=checker.physical(s['plaintext'],s['best_key'])==inp['ciphertext'];assert reencrypt,'REENCRYPTION_MISMATCH'
 row={k:v for k,v in s.items() if k!='plaintext'};row.update(reencrypt=reencrypt,completion_fraction=s['tested_words']/nfull if nfull else 1.,seconds_total=time.monotonic()-t,label='NULL_UNRESOLVED' if s['capped'] else 'GATE_FAILED' if s['best_key'] else 'NULL_COMPLETE',one_worker=True)
 write(R/'FULL_NULL.json',row);charge('stage3_full_six_symbol_null',time.monotonic()-t);checkpoint('stage3_full_null_complete',label=row['label'],checks=s['tested_words'],total_checks=nfull,completion_fraction=row['completion_fraction'])
if __name__=='__main__':run()
