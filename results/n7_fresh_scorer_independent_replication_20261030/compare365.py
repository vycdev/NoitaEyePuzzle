import sys,types,importlib.util,json
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D/'dependencies'))
import model
shim=types.ModuleType('common'); shim.load=lambda path,name:model
sys.modules['common']=shim
from source_probability import probability
from fractions import Fraction
p=model.params(7);p['lengths']=[x*4 for x in p['lengths']]
packet,answer=model.plant(p,365000000)
sealed=json.loads((D/'INDEPENDENT_FIXTURE_SEAL.json').read_text())
assert model.sha([p,packet['ciphertext']])==sealed['input_sha256']
actual=probability(p,answer['plaintext']); independent=Fraction(sealed['source_exact'])
print(json.dumps({'exact_agreement':actual==independent,'ratio':str(independent/actual) if actual else None}))
