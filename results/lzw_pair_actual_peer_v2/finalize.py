import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
out = Path('results/lzw_pair_actual_peer_v2')
started = json.loads((out/'STARTED.json').read_text(encoding='utf-8'))
execution = json.loads((out/'EXECUTION.json').read_text(encoding='utf-8'))
result_bytes = (out/'ACTUAL_RESULT.json').read_bytes()
comparison_bytes = (out/'PEER_COMPARISON.json').read_bytes()
result = json.loads(result_bytes)
comparison = json.loads(comparison_bytes)
summary = {
  'protocol': 'lzw_pair_actual_peer_v2',
  'status': 'EXECUTED',
  'source_sha256': started['source_sha256'],
  'menu_sha256': started['menu_sha256'],
  'expected_input_sha256': started['expected_input_sha256'],
  'actual_input_sha256': result['input_sha256'],
  'actual_result_sha256': hashlib.sha256(result_bytes).hexdigest(),
  'forward_repeated_pair_witnesses': sum(len(v) for v in result['directions']['forward'].values()),
  'reverse_repeated_pair_witnesses': sum(len(v) for v in result['directions']['reverse'].values()),
  'execution_record_created_before_input_access': True,
  'created_utc': datetime.now(timezone.utc).isoformat()
}
with (out/'EXECUTION_RESULT.json').open('x',encoding='utf-8',newline='\n') as f:
  json.dump(summary,f,indent=2,sort_keys=True); f.write('\n')
completion = {
  'protocol':'lzw_pair_actual_peer_v2',
  'status':'COMPLETE',
  'claim_tested':'Canonical greedy LZW with fixed injective labels, contiguous per-body streams, mandatory append after every nonterminal phrase output, and no freeze/suppression, clear, reset, deletion, code reuse, or within-body relabeling cannot emit a repeated ordered adjacent code pair within a body.',
  'scope':'Both forward and reverse readings of exactly the eight named first-eight bodies; repeated ordered pairs and all zero-based start positions recorded.',
  'input_reused':True,
  'statistical_holdout':False,
  'expected_and_actual_input_sha256_match':result['input_sha256']==started['expected_input_sha256'],
  'forward_repeated_pair_witnesses':summary['forward_repeated_pair_witnesses'],
  'reverse_repeated_pair_witnesses':summary['reverse_repeated_pair_witnesses'],
  'root_peer_comparison_match':comparison['match'],
  'root_peer_comparisons':comparison['comparisons'],
  'root_peer_difference_count':len(comparison['differences']),
  'result_sha256':summary['actual_result_sha256'],
  'peer_comparison_sha256':hashlib.sha256(comparison_bytes).hexdigest(),
  'limitations':'A repeated pair contradicts only the fully stated append-only canonical-greedy model. This reused first-eight screen is not a statistical holdout and does not identify an alternative encoder or plaintext.',
  'created_utc':datetime.now(timezone.utc).isoformat()
}
with (out/'COMPLETION.json').open('x',encoding='utf-8',newline='\n') as f:
  json.dump(completion,f,indent=2,sort_keys=True); f.write('\n')
print(json.dumps({'completion':'saved','forward':completion['forward_repeated_pair_witnesses'],'reverse':completion['reverse_repeated_pair_witnesses'],'peer_match':comparison['match'],'result_sha256':summary['actual_result_sha256']},sort_keys=True))
