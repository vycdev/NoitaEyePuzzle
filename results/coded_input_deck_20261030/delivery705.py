"""Delivery only after mandatory second-fault stop; no new scientific tests."""
from common705 import *
clock('delivery_before',delivery=True)
fault=load(D/'CONTROL_FAILURE.json');save('VERDICT.json',dict(verdict='FAILED_CONTROL',preliminary_pooled='NULL_REACHES',preliminary_EN='NULL_REACHES',preliminary_FI='NONE',weights={},recovery_gate_credit=0,reason=fault['second_fault'],research_stopped=True,readable_unknown_text=False))
files=[]
for p in sorted(G.rglob('*')):
    if p.is_file() and '__pycache__' not in str(p):files.append(pin(p))
save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(p['bytes'] for p in files),reproduction='REPRODUCE.md',dependencies='INPUTS.json',seed_namespace=705000000))
seal('RESEARCH_SEAL.json')
save('DELIVERY_STATUS.json',dict(status='CLOSING_AFTER_FAILED_CONTROL',shared_ledger_edited=False,raw_Eye_reads=0,raw_Eye_hashes=0,private_inputs=False,external_research_posts=False,helpers_remaining=0,artifact_budget='Run on own staged changes before commit',commit_push='Pending authorized delivery'))
clock('delivery_checkpoint',delivery=True)
