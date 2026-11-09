"""Summarize sealed necessary certificates; never open Eye input packets."""
from ic1219_common import *
def main():
 clock('certificate_postprocessing');rows=[]
 for p in sorted(R.glob('SEAL_*.json')):
  seal=read(p);op=ROOT/seal['output']['path']
  # Output metadata and tiny certificates only; no input source contents.
  if not any(p.stem.startswith(s) for s in ('SEAL_Eye_','SEAL_parent_','SEAL_tail_Eye_','SEAL_tail_parent_')):continue
  assert pin(op)==seal['output'];o=read(op)
  if o['status']!='UNSAT' or 'certificate' not in o:continue
  c=o['certificate'];a,b=c['left_glyphs'];x,y=c['right_glyphs'];assert (a==b)!=(x==y)
  rows.append(dict(tag=p.stem.removeprefix('SEAL_'),seconds=o['seconds'],certificate=c,input_pin=seal['input'],output_pin=seal['output'],all16orientations=True,all83factorial_namings=True))
 dump('COPY_CERTIFICATES1219',dict(utc=utc(),rows=rows,proof='In a deterministic shared atlas/memory/reset model, equal copied plaintext gives one common physical-site sequence z_t. Any fixed public body entrance bijections and legal shared naming give outputs sigma(T_b(z_t)). Thus equality between any two offsets is identical in both bodies. A certificate has (a==b)!=(x==y), an immediate contradiction independent of key. Exact only for the frozen lengths/alignments/S2whole-copy assumptions; this does not deny other partial copied spans, different offsets or time-varying rules.',no_input_packet_read=True,no_solver_call=True))
 print('CERTIFICATES',len(rows),flush=True)
if __name__=='__main__':main()
