"""Reproduce97's post-result matcher check without reading actual inputs."""
import ast
import hashlib
import itertools
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'scripts/tier1_packet_space_mask.py'
raw=source.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='d011271bad6bcf63fc69c2bf66bcbb638871e159568b686c27f625d39c383f15'
node=next(n for n in ast.parse(raw.decode()).body if isinstance(n,ast.FunctionDef) and n.name=='window_space_matches')
env={};exec(compile(ast.Module(body=[node],type_ignores=[]),'97::mask-toys-only','exec'),env)
matcher=env['window_space_matches'];checks=0
for size in range(3,9):
    for bits in itertools.product((False,True),repeat=size):
        text=''.join(' ' if bit else 'A' for bit in bits)
        for width in range(3,min(size,6)+1):
            for target in itertools.product((False,True),repeat=width-2):
                expected=[start for start in range(size-width+1) if tuple(ch==' ' for ch in text[start+2:start+width])==target]
                assert matcher(text,width,[i+2 for i,v in enumerate(target) if v])==(len(expected),expected[:20],size-width+1)
                checks+=1
for text in ('A'*120,' '*120,('AA A'*40),('A'*96+' '+'A'*40)):
    for target in ([],[2],[97],[2,97]):
        expected=[start for start in range(len(text)-97) if [i for i in range(2,98) if text[start+i]==' ']==target]
        assert matcher(text,98,target)==(len(expected),expected[:20],len(text)-97)
        checks+=1
receipt=ROOT/'results/tier1_packet_space_mask_20261016/MASK_TOYS.json'
if receipt.exists():
    record=json.loads(receipt.read_bytes())
    assert record['status']=='PASS' and record['binary_string_mask_cases']==checks
    assert record['source']['sha256']==hashlib.sha256(raw).hexdigest()
print(json.dumps({'status':'PASS','cases':checks,'actual_inputs_opened':0,'existing_receipt_modified':False}))
