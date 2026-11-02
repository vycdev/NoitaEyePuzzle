from pathlib import Path
D=Path(__file__).resolve().parent
s=(D/'PIN.cpp').read_text().replace('bool failvalid=false;','bool failvalid=false,jump_inflight=false;')
s=s.replace('void explain_conflict(){\n  Reason r=decisions;','void explain_conflict(){\n  jump_inflight=false;Reason r=decisions;')
s=s.replace('backjumps++;backjump_lengths[int(decisions.size())-target]++;','if(!jump_inflight){backjumps++;backjump_lengths[int(decisions.size())-target]++;jump_inflight=true;}')
s=s.replace('decisions.pop_back();reason_snapshot.reset();cutreasons.resize(rm);','if(!jump)jump_inflight=false;decisions.pop_back();reason_snapshot.reset();cutreasons.resize(rm);')
(D/'PIN.cpp').write_text(s)
with (D/'ENGINEERING_LOG.md').open('a') as f:f.write('\n4. Before timed conflict-bearing pilot PIN runs, corrected the backjump statistics to count one initiating jump, rather than each recursive frame unwound. This changes counters only; propagation, learning, tree, key and plaintext are unchanged. Initial tiny learning statistics are preserved in generated/pre_jump_statistics/.\n')
(D/'generated/pre_jump_statistics').mkdir(exist_ok=True)
for p in (D/'generated/outputs').glob('tiny*_PIN*.learning.json'):(D/'generated/pre_jump_statistics'/p.name).write_bytes(p.read_bytes())
