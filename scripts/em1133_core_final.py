"""Close prescreen validation and independently check finite naming certificates."""
from em1133_core import *
def forward_check(model):
 obj=read(G/f'{model}_relations.json');facts=read(ROOT/'results/derive_1125_20261106/CORE_INPUTS1125.json')['union_facts'];found=[];certs=[]
 for k in range(4):
  mats={tuple(ast.literal_eval(ctx)):set(flat) for ctx,flat in obj[str(k)].items()}
  for u in range(1,83):
   possible=set(range(83));trace=[]
   for fi,f in enumerate(facts):
    g,h,c,d=f['edge'];diff=pow(u,-1,83)*(h-g)%83
    # Forward rule: choose a first site x. Its paired site must differ by
    # inv(u)*(h-g); this determines v=g-u*x, rather than undoing v on glyphs.
    vs={(g-u*x)%83 for x in range(83) if x*83+(x+diff)%83 in mats.get((c,d),set())};possible&=vs
    if not possible:trace.append(fi);break
   found.extend([[k,u,v] for v in sorted(possible)]);certs.append(dict(k=k,u=u,empty_at=trace[0] if trace else None))
 upper=read(R/'CORESCREEN_TIGHT1133.json');row=next(r for r in upper['rows'] if r['model']==model);assert len(found)==row['survivors'],(model,len(found),row['survivors'])
 return dict(model=model,forward_survivors=len(found),affine_multiplier_checks=len(certs),checks=certs)
def main():
 clock('corescreen_final_validation_before');assert (R/'GENERIC_ADAPTER_CONTROLS1133.json').exists();assert (R/'PINS1133.json').exists();validate();r=read(R/'CORESCREEN_TIGHT1133.json');edge=read(R/'EDGE_EXACT_CERT1133.json');checks=[forward_check(m) for m in ALL];write(R/'CORE_FORWARD_CERT1133.json',dict(method='Independent forward affine difference and naming-set intersections over the certified relation envelopes.',rows=checks,passed=True))
 for row in r['rows']:
  if row['model']=='EDGE_ROTORS':row['upper_survivors']=row['survivors'];row['survivors']=edge['exact_survivors'];row['exact_quotient']=pin(R/'EDGE_EXACT_CERT1133.json');row['survivor_file']=pin(G/'EDGE_ROTORS_core_keys.json')
  row['exact_per_edge_inventory_decision']=True;row['status']='CORE_EXCLUDED' if row['survivors']==0 else 'CORE_OPEN'
 # For a zero upper set, exact membership is necessarily empty. For EDGE,
 # every surviving tuple has241literal witnesses and every newly rejected
 # tuple has an independently exhausted finite quotient contradiction.
 write(R/'CORE_FINAL1133.json',dict(rows=r['rows'],facts=241,certificates=26,exact_per_edge_counts=True,whole_packet_feasibility=False,forward_certificate=pin(R/'CORE_FORWARD_CERT1133.json'),original_singleton_clock_reproduced=True,Eye_reads=0))
 write(R/'PROTOCOL_CORRECTIONS1133.json',dict(slips=[dict(stage='early development screen',issue='The first conservative application/checkpoint completed while Stage0reservation audit was still running. It was not used to authorize any later stage.',repair='Tightened controls/application and the complete final revalidation ran after PINS1133 existed, before Stage1final checkpoint. Original early receipts and clock preserved.'),dict(stage='EDGE literal witness development',issue='A random fixed-clock word search did not witness every conservative edge survivor. No negative inference was made.',repair='Replaced by exact closed two-rotor/previous-letter reachability over every eligible clock, with independent Python set replay of each negative and literal full-path checks of positives.'),dict(stage='native quotient development',issue='The initial native two-rotor application preceded its dedicated reduced exhaustive adapter audit.',repair='Twelve independent native-vs-literal checks and twelve generic forward-semantic exact-table checks completed, then all12upper candidates were restored and the exact application was repeated before any mask or prose application.')],Eye_reads=0))
 (R/'CORESCREEN_SOUNDNESS1133.md').write_text('''# CORESCREEN1133 soundness

A committed fact (g,h,c,d) requires two consecutive physical emissions under the indicated chart contexts. Their exact clocks and source history are existential. Different facts may use different witnesses; this screen cannot establish a joint packet plaintext. The generic kernel enumerates all4mechanical times82multipliers times83offsets. A tuple is forbidden as soon as one fact has no allowed pair after its affine naming. Context0is the identity chart (including body0tail), and a mixed context occurs only across local48/49.

Static models enumerate all possible source ranks at each consecutive clock. Dynamic envelopes forget only state information: WORD/VOWELcounters range over all nonnegative counts with word+vowel<=t; CHANGEcounts range0..t-1and its possible next increment; PAIRandCONTEXTremember the previous letter. TCenvelopes allow every vertex/sheet, but consecutive emissions still follow a public graph exit. WORD_ERASEnever emits any nonzero space-rotor phase, because its only update is immediately erased; after space every rotor is zero. Repeated nonspace rotor emissions advance by a nonzero amount. Singleton word/vowel phases use the exact one-step counter increments. Every legal full path belongs to these envelopes, so an empty envelope key set is a literal recurrence exclusion. No old ring UNSAT equation is transferred.

EDGE_ROTORSfirst uses free two-rotor phases as an upper relation. Its remaining tuples are decided by an exact quotient tracking the two emitting rotor phases and previous source letter. Their next values depend only on this state and the next source letter. Every quotient path lifts to a complete27rotor path by using its source word. Every negative is separately replayed with Python state sets; every positive is independently re-encrypted by the literal implementation. This closes the inventory-specific decision exactly. Seventeen empty envelopes and the EDGEquotient together give exact per-edge survivor counts for all18designs.

The independent naming certificate enumerates a first physical site x, derives the second from the glyph difference under multiplier u, and solves v=g-u*x. Its intersection agrees with the primary inverse naming computation. Supplied-key plants use their own complete physical edges and retain their true keys; they do not need to contain the241specific committed facts. Reduced exact forward tables compare the generic kernel against exhaustive literal words and every naming. Two zero-diagonal faults are proved by disjoint blocks of size>=2 advancing1, before their screen calls.
''')
 clock('stage1_final_complete',survivors={row['model']:row['survivors'] for row in r['rows']});checkpoint('stage1 exact inventory decisions independent certificates and ordering repair')
if __name__=='__main__':main()
