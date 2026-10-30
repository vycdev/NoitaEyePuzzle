import json,hashlib,datetime
from pathlib import Path
P=Path(__file__).resolve().parent
files=['census.cpp','controls.py','controls543.py','menu543.py','phase543.cpp','phase_driver543.py','run.py','CONTROLS.json','freeze.py']
source=P.parent/'marathon29_rising_onset_20261030/SOURCE_LAWS.json'
files_hash={x:hashlib.sha256((P/x).read_bytes()).hexdigest() for x in files};files_hash['../marathon29_rising_onset_20261030/SOURCE_LAWS.json']=hashlib.sha256(source.read_bytes()).hexdigest()
v={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'model':'synthetic isolated 0,1 fork then all-0 suffix; universal no doubles U_a(r_b) != r_a for all a,b and ordered distinct readers','conveyor':'full graph all readers and binary common words: no fixed-site visit at path lengths 0..3, at least one at 4..7; separately report all-0 suffix pattern first four zero and positive late','rising':'late bit count exceeds early bit count','S2':'36 times return count across lags 1 through 32, hypothetical identical pattern for 36 pairs','phase':'exact fractions per arm and paired book, K mixture and explicit contributions k=1..8 and k>=9; equal book within language, equal languages','bound':'late >= late common L and hence actual ratio >= L/early for positive early','inputs_and_code_sha256':files_hash}
(P/'FREEZE.json').write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
