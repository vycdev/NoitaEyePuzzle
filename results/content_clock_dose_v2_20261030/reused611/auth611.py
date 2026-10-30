from common599 import *
def main():
 clock('stage2_authentication_before');rows=json.loads((D/'INPUTS.json').read_text())['copies'];checked=[]
 # Reused scientific code that is intentionally adapted is authenticated from its preserved599 source;
 # all unmodified vendor/source copies must also still match. Adaptations are pinned in the final freeze.
 adapted={'common599.py','study599.py','controls599.py','finalizer599.py','worker599.cjs','constructions599.cjs','control599.cjs'}
 for r in rows:
  src=ROOT/r['source'];assert src.stat().st_size==r['bytes'] and hashlib.sha256(src.read_bytes()).hexdigest()==r['sha256']
  dst=ROOT/r['copied']
  if dst.name not in adapted or dst.parent!=D:assert dst.stat().st_size==r['bytes'] and hashlib.sha256(dst.read_bytes()).hexdigest()==r['sha256']
  if 'original'in r:assert pin(ROOT/r['original']['path'])==r['original']
  checked.append(dict(source=r['source'],sha256=r['sha256'],copy_adapted=dst.name in adapted and dst.parent==D))
 save('AUTHENTICATION.json',dict(status='PASS',checked=checked,before_pilot_groups=True,before_any_group_receipt='INPUT_AUTH_BEFORE_CONTROLS.json',pre_control_UTC=json.loads((D/'INPUT_AUTH_BEFORE_CONTROLS.json').read_text())['utc']))
 clock('stage2_checkpoint');seal('FREEZE.json')
if __name__=='__main__':main()
