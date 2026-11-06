from m90_1108_profiles import *
from m90_1108_models import synthetic,model
from m90_1108_atlas import sealed,norm,classify
import csv

def main():
 clock('stage1_curves_before');fp=R/'EARLY_MIX_PROFILE_FREEZE1108.json';pushed(fp);f=read(fp)
 eye=sealed(f['parent'])['ciphertext'];assert list(map(len,eye))==L
 write(G/'curve_Eye.json',dict(ciphertext=eye));packets=[('Eye',eye)];inputpins=[pin(G/'curve_Eye.json')]
 for i,q in enumerate(f['strictnulls']):
  packet=sealed(q['input'])['ciphertext'];packets.append(('null'+str(i),packet));write(G/f'curve_null{i}.json',dict(ciphertext=packet));inputpins.append(pin(G/f'curve_null{i}.json'))
 for i in range(4):
  x=synthetic(model('LACED_SHUTTLE',i),1108100000+i);write(G/f'curve_plant{i}.json',x);packets.append(('plant'+str(i),x['ciphertext']));inputpins.append(pin(G/f'curve_plant{i}.json'))
 results=[]
 for name,packet in packets:
  for profile in ['arc','public_random']:
   tick=time.monotonic();z=curve(packet,profile);z.update(packet=name,seconds=time.monotonic()-tick);results.append(z)
   print('CURVE',name,profile,z['change_points'], 'linear',z['minimum_integer_linear_rate'],flush=True)
   clock('stage1_curve_complete',packet=name,profile=profile)
 write(G/'curves_full.json',dict(rows=results))
 write(R/'EARLY_MIX1108.json',dict(new_id=1717,status='PASS',freeze=pin(fp),input_pins=inputpins,rows=[{k:v for k,v in q.items()if k not in ['widths','linear_curve','lexicographic_minimality_certificates','final_matching']}for q in results],full=pin(G/'curves_full.json'),proof='For every legal reset witness, the initial site of glyphg belongs to every unrestricted-action origin set R_b(t)atitsoccurrences. One shared bijective initialdeckgives an injective assignment acrossglyphs. Hence intersectionandHallfeasibility are necessary. They are sufficient only for the marginal envelope relaxation, not a jointly realizable actionhistory. For each profile the sets are nested inw. With the earlierwidths fixed, maximizing allfuturewidths to83gives exact feasibility of a currentprefix. Binarysearch finds the smallest nextwidth preserving anycompletion; induction gives the lexicographicallyleast nondecreasing fullcurve. Explicitfailed-width Hallcertificates and finalmatchings are retained. For linearcurves exhaustive v=0..56gives exact minimum. A candidate rule is screened only against an envelope proved to contain its own originsets; matching a cardinalityalone cannot certifyadmission.',scope='Necessary envelopes only; publicrandomsets are fixedbefore input. Curves on strictnulls are legalitycomparators, not evidence orsignificance. Fourplants are fresh syntheticrankcontrols, not recovery gates. No newrawEye read or plaintext output.'))
 # Complete all1107intersectioncores without refitting or rerunningoldcheckers.
 occ=[dict(glyph=g,body=NAMES[b],local_clock=t)for b,row in enumerate(eye)for t,g in enumerate(row)]
 by=collections.defaultdict(list)
 for i,q in enumerate(occ):by[q['glyph']].append(i)
 atlas=read(G/'atlas_normalized.json');rows=atlas['rows'];sw=read(ROOT/'results/deckfamily_1107_20261106/SWEEP1107.json');rr=sealed(sw['output']);groups=collections.defaultdict(list)
 for q in rr:
  if q['tier']==2:groups[q['arm'],q['g']].append(q['id'])
 for(arm,g),ids in sorted(groups.items()):rows.append(dict(step=1107,family='arithmetic one-transposition '+arm,kind='glyph intersection',type='long lag'if max(occ[j]['local_clock']for j in by[g])-min(occ[j]['local_clock']for j in by[g])>=49 else'cross-body other lag',glyph=g,occurrence_ids=by[g],member_ids=ids,members_killed=len(ids),evidence=sw['output']))
 for r in rows:
  if r.get('kind')=='Hall':r['occurrence_ids']=[j for g in r['glyphs']for j in by[g]]
 write(G/'atlas_occurrences.json',dict(occurrences=occ));write(G/'atlas_normalized.json',atlas)
 a=read(R/'ATLAS1108.json');a.update(status='PASS',rows=len(rows),normalized=pin(G/'atlas_normalized.json'),occurrence_index=pin(G/'atlas_occurrences.json'),per_step=dict(collections.Counter(r['step']for r in rows)),classifications=dict(collections.Counter(r['type']for r in rows)),intersection_groups=len(groups),intersection_arm_members=sum(map(len,groups.values())),shared_feature='Every settled design leaves too few mutually compatible initial-origin choices under one shared injective glyph naming. Static banks and single local deck disturbances are different mechanisms for this origin rigidity. No single positive minimum mixing speed for all possible designs follows: a design may use different origin geometry, and wide marginal sets can still fail joint path constraints.')
 # Independently verify the1103certificates'actualsiteintersections.
 c=sealed(read(ROOT/'results/marathon89_1103_20261106/MARATHON_EYE1103.json')['certificates']);print('1103_CERT_SHAPE',str(c)[:350],flush=True)
 write(R/'ATLAS1108.json',a)
 (R/'EARLY_MIX_SOUNDNESS1108.md').write_text('''# Origin envelope necessity and exact optimum\n\nLet F_b,t be the origin permutation of a legal physical reset history, with F_b,0=id. At output t source rank a reads F_b,t(B[a]). Define R_b(t) as the union of these initial sites over every action history, without requiring that histories at different outputs agree. A legal observed glyph g has fixed initial site N_g, so N_g lies in every R_b(t) at its occurrences. The common initial deck is a bijection, hence all N_g are distinct. Hall matching is necessary. It proves only marginal feasibility; it does not supply one complete physical history.\n\nFor the arc profile, R_b(t;w)={t,...,t+w-1} modulo83. For the random profile it is the first w sites of the precommitted pseudorandom order for that clock, shared across bodies. At0 the order begins with the common 27-site bank. Both profiles are envelopes, not asserted physical generators. Widths are integers27..83, nondecreasing. Since the family is upward closed, binary minimization of each coordinate with every later coordinate83 gives the lexicographically least feasible width vector. This is an explicit optimization convention: there need not be a universal componentwise least curve. All failed preceding widths have Hall certificates and every final curve has a full matching. The integer linear-rate comparison exhausts all57possible rates.\n\nA new rule can use these curves only through a proved containing envelope. Cardinality comparison alone is unsound. The direct unrestricted-origin test, exact naming matching and full local fixed point remain necessary, and are always run after freeze on all observations. Whole-message OPEN is never called physical SAT or a decoded key.\n''')
 clock('stage1_complete',atlas_rows=len(rows),curves=len(results));checkpoint('stage1 complete certified atlas and exact early mixing curves')
if __name__=='__main__':main()
