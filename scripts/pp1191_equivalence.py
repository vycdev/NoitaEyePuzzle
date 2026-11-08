"""Explicit physical certificates for the fresh gate's plaintext alternatives."""
from pp1191_common import *
from pp1191_audit import physical
if __name__=='__main__':
 gate=read(R/'OWNER_GATE1191.json');packets=read(R/'GATE_INPUT_SEAL1191.json')['rows'];rows=[]
 for v in gate['rows']:
  if v['kind']!='plant' or v['result']['status']!='SAT':continue
  p=packets[v['case']];a=read(ROOT/p['packet']['answer']['path']);o=read(ROOT/v['result']['output']['path'])
  physical(a['model'],a['ciphertext'],a['sigma'],a['h'],a['plaintext']);physical(a['model'],a['ciphertext'],o['sigma'],o['h'],o['plaintext'])
  differences=[dict(body=b,cell=t,planted=z,recovered=w) for b,(rr,ss) in enumerate(zip(a['plaintext'],o['plaintext'])) for t,(z,w) in enumerate(zip(rr,ss)) if z!=w]
  assert len(differences)==1027-v['grade']['correct']
  rows.append(dict(case=v['case'],correct=v['grade']['correct'],differences=differences,planted=p['packet']['answer'],recovered=v['result']['output'],both_keys_legal=True,independent_physical_ciphertext_equal=True,equivalence='Both complete physical decodes under legal keys emit exactly the same full packet; every listed plaintext difference therefore lies in the model ciphertext-equivalence class.'))
 write(R/'EQUIVALENCE1191.json',dict(status='PASS',rows=rows,output_seal=pin(R/'GATE_OUTPUT_SEAL1191.json'),graded_after_all8_sealed=True))
