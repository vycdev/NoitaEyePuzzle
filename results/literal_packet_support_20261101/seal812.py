"""Prospective source/recipe seal, invoked before any member/numerical outcome."""
import json,hashlib,signal,faulthandler
from pathlib import Path
from datetime import datetime,timezone
signal.alarm(0);faulthandler.enable();print('ENTRY812 seal',flush=True)
D=Path(__file__).resolve().parent
names=['CONTRACT.md','PACKETS.json','FIXTURES.json','DOMAIN.json','CONTROLS_PLAN.json',
       'schema812.py','observer812.py','member812.py','validator812.py','recipes812.py','domain812.py',
       'report812.py','controls812.py','study812.py','rebuild812.py','launch812.py','runtime_probe812.py',
       'reader812.py','SELECTED_GENERATOR.txt','READ_RECEIPT.json','boot754.py','START.json','seal812.py']
assert not (D/'PREFLIGHT.json').exists() and not (D/'PILOT.json').exists() and not (D/'RESULT.json').exists()
prior=(D/'attempt1/INDEPENDENT_SEAL.json').exists()
seal={'utc':datetime.now(timezone.utc).isoformat(),'phase':'PROSPECTIVE_BEFORE_REPEATED_STUDY' if prior else 'PROSPECTIVE_BEFORE_MEMBERSHIP',
      'historical_provenance':'UNVERIFIED','comparative_proof_implementation_access':False,
      'prior_observed_attempts':int(prior),'first_freeze_before_outcomes':True,
      'numerical_membership_outcomes_before_this_seal':prior,'unchanged_domain':True,
      'sha256':{n:hashlib.sha256((D/n).read_bytes()).hexdigest() for n in names}}
(D/'INDEPENDENT_SEAL.json').write_text(json.dumps(seal,indent=2)+'\n')
print('Sealed contract, recipes, controls and independent implementations.',flush=True)
