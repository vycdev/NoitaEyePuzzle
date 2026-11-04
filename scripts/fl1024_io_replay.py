"""Verify S is unchanged when its unused language-model file is not loaded."""
from fl1024_common import *
from fl1024_controls import verify
from fl1024_oracle import sig

def main():
 clock('io_replay_start');rows=[]
 for n in [f'EN{i}'for i in range(4)]+[f'FI_NEG{i:02}'for i in range(20)]:
  A=27 if n.startswith('EN')else 30;ip=G/'inputs'/f'C_{n}.in';s,hs=execute(f'IO_S_{n}',ip,variant='S',A=A);verify(hs,ip,A);old=records(G/'outputs'/f'C_S_{n}.jsonl');assert s['exhaustive']and{sig(h)for h in hs}=={sig(h)for h in old if'q'in h};a={k:v for k,v in old[-1].items()if not k.endswith('seconds')};b={k:v for k,v in s.items()if k in old[-1]and not k.endswith('seconds')};assert a==b
  rows.append(dict(case=n,identical_witness_set=True,identical_nonclock_native_summary=True,wall_seconds=s['wall_seconds']))
 write(R/'IO_REPLAY1024.json',dict(passed=True,rows=rows,source_binary_unchanged=True,meaning='S compiledLANG_L=0 neverconsultsmodelvalues. Passing - instead of parsing theunused100MBmodel changes loadingoverhead only; all4Englishtruth and20Finnishnegative completeoutputs/counters match. J/suffix/naming/keywordorder/cap/seed unchanged. Freeze this IOboundary before freshplants.',native_source_sha256=sha(ROOT/'scripts/fl1024_relation.cpp'),binary_sha256=sha(G/'engine_S')));clock('io_replay_done')
if __name__=='__main__':main()
