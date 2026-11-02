"""Document step866 on the existing K0 map node; no score or new node."""
from common866 import *
p=ROOT/'data/research-map.json';z=read(p)
if '--restore-key-order' in sys.argv:
 base=json.loads(subprocess.run(['git','show','HEAD:data/research-map.json'],capture_output=True,text=True,check=True).stdout)
 def order_like(value,template):
  if isinstance(value,dict) and isinstance(template,dict):return {k:order_like(value[k],template.get(k)) for k in list(template)+[k for k in value if k not in template] if k in value}
  if isinstance(value,list) and isinstance(template,list):return [order_like(v,template[i] if i<len(template) else None) for i,v in enumerate(value)]
  return value
 ordered=order_like(z,base);assert ordered==z
 p.write_text(json.dumps(ordered,ensure_ascii=False,indent=2)+'\n');sys.exit(0)
node=next(n for n in z['nodes'] if n['id']=='k0-source-side-lateness')
assert 'Step866 lawful support:' not in node['observed'], 'already documented'
node['observed']+=' Step866 lawful support: K0P_LATE_ONLY, selected F1L by CMm5 (26 versus FSL25). Five primaries4096 each, own nulls1024 each and report-only K0PC1024 per text complete; zero cap hits. WF14–26/median20, WN13; canonical circular span26–70/median48. K0P F1L CMm5/LATE5=26/54 versus parent28/3; FSL25/95 versus parent43/10; I_ARC195/1192. Selected parent p=.658255/2.14509e-13, own-null p=.25/.00390625; I_ARC remains above both endpoints. All51 new K0P CMm5 corners and16 balanced packets per primary recounted; full table rebuild equal. No readable Eye text or automatic weights.'
node['limits']+=' Step866 is conditional on exposed map/sites being plaintext equalities. Historical14/13 support/text/card choices are post hoc; lawful P construction, two-look selector/p<.002, explicit power alternatives and allocation were fixed before main. K0PC uses a predeclared shortest arc in canonical F-filtered cycle order, not a single physical S-cycle containing multicycle P. Actual seeded acceptance measured separately from797 iid reference. Zero raw Eye reads, fitting, key bits or recovery credit;98% plus proven-equivalence gate unchanged.'
node['next']='Under new direction, derive source-conditioned tied-return predictions for accepted K0P and I_ARC actions, preserving text histories, delayed queues and support geometry; start no follow-up here.'
node['evidence'] += [dict(path='notes/K0_LAWFUL_SUPPORT_PARITY_20261102.md',label='Step866 lawful short-support comparison: LATE_ONLY, no weight move'),dict(path='results/k0_lawful_support_parity_20261102/FINAL_LABEL.json',label='Frozen two-look first-match verdict'),dict(path='results/k0_lawful_support_parity_20261102/MAIN_PAIRED.json',label='Both text variants: exact paired parent, own-null and arc tails'),dict(path='results/k0_lawful_support_parity_20261102/VALIDATION.json',label='All corners, balanced independent recounts and complete provenance checks')]
p.write_text(json.dumps(z,ensure_ascii=False,indent=2)+'\n')
