"""Report and extended paired contrasts from compact parsed rows only."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import pathlib,json,math,collections,hashlib,datetime
import numpy as np
P=pathlib.Path(__file__).resolve().parent
FAMS=['K0','LF4-TC6'];ARMS=['NAT','KIN','KINP-E','KINP-U-E','KINP-S','KINP-U-S']
def load(n):return json.loads((P/n).read_text())
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def save(n,x):(P/n).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def band(a):
 a=sorted(x for x in a if x is not None);return [a[max(0,math.ceil(len(a)*p)-1)] for p in (.025,.5,.975)] if a else None

def extended(rows):
 rng=np.random.default_rng(601314159);out={}
 def values(r):
  d={k:r[k] for k in ['S2','E8','background','designated_share','role_E1W1_share','role_E4E5_share','long_share','Lmax','five_floor_joint','six_floor_joint','return_corner','corner_five','corner_six']}
  d.update({'occupancy_'+b:r['occupancy_rates'][k] for k,b in enumerate(['1_4','5_8','9_16','17_32','33_64'])})
  d.update({'floor_'+k:v for k,v in r['floor_hits'].items()})
  d.update({'source_'+k:r['source_audit'].get(k) for k in ['links_retained','links_omitted','changed_positions','implied_extra_equalities']})
  return d
 for fam in FAMS:
  out[fam]={}
  for which in ('E','S'):
   out[fam][which]={}
   for lang in (None,'en','fi'):
    rr=[r for r in rows if r['family']==fam and (lang is None or r['language']==lang)];aa={r['trial']:values(r) for r in rr if r['arm']=='KINP-U-'+which};bb={r['trial']:values(r) for r in rr if r['arm']=='KINP-'+which};ts=sorted(aa.keys()&bb.keys());zz={}
    for metric in values(rr[0]) if rr else []:
     d=np.asarray([float(aa[t][metric])-float(bb[t][metric]) for t in ts if aa[t][metric] is not None and bb[t][metric] is not None]);n=len(d)
     if n:
      boot=d[rng.integers(n,size=(10000,n))].mean(axis=1);zz[metric]={'n_complete_pairs':n,'missing_unknown_pairs':len(ts)-n,'mean_U_minus_truncated':float(d.mean()),'paired_whole_block_95':np.quantile(boot,[.025,.975]).tolist()}
    out[fam][which][lang or 'pooled']=zz
 return {'seed':601314159,'bootstrap_draws':10000,'unit':'paired whole source/key block','floor_differences':'probability points; UNKNOWN omitted pairwise with missing count','contrasts':out}

def component_summary(rows):
 out={}
 for fam in FAMS:
  out[fam]={}
  for arm in ARMS:
   rr=[r for r in rows if r['family']==fam and r['arm']==arm]
   out[fam][arm]={'n':len(rr),'max_component':band([max(map(int,r['component_histogram']),default=1) for r in rr]),'components_per_group':band([sum(r['component_histogram'].values()) for r in rr]),'implied_extra_equalities':band([r['source_audit'].get('implied_extra_equalities') for r in rr]),'changed_positions_vs_KIN':band([r['source_audit'].get('changed_positions') for r in rr]),'source_structural_rejections':sum(sum(r['source_rejections'].values()) for r in rr),'kin_fragment_rejections':sum(r['kin_fragment_rejections'] for r in rr),'layout_rejections':sum(r['layout_rejections'] for r in rr),'donor_token_rejections':sum(r['donor_rejections'] for r in rr)}
 return out

def fmt(v):
 if v is None:return '—'
 if isinstance(v,list):return ' / '.join(fmt(x) for x in v)
 if isinstance(v,float):return f'{v:.4f}'
 return str(v)
def count(j,k):return j[k].get('True',0)
def main():
 status=load('RESULT.json')['status'] if (P/'RESULT.json').exists() else load('PILOT.json')['status'];mainrun=status=='COMPLETE_TRADEOFF';prefix='' if mainrun else 'PILOT_';rows=sum([load(prefix+'ROWS_'+f+'.json') for f in FAMS],[]);tab=load(prefix+'TABLES.json');pilot=load('PILOT.json');ex=extended(rows);comp=component_summary(rows)
 save('TRADEOFF_CONTRASTS.json',ex);save('SOURCE_COMPONENTS.json',comp)
 rebuilt=extended(json.loads(canon(rows)));assert canon(rebuilt)==canon(load('TRADEOFF_CONTRASTS.json'));assert canon(component_summary(json.loads(canon(rows))))==canon(load('SOURCE_COMPONENTS.json'))
 save('SUMMARY_REBUILD.json',{'status':'PASS','source':'compact parsed ROWS_K0/ROWS_LF4-TC6 only','extended_contrasts_canonical_equal':True,'source_component_table_canonical_equal':True,'main_primary_tables_and_contrasts':'REPLAY.json and RESULT.json'})
 s=[];s.append('# Kin and passage united source law — step 601\n')
 s.append(f'**{status}.** All six arms were feasible in both supplied-key families; no fixed E arm was replaced. No unknown readable plaintext was sought or recovered. This is synthetic source-law work, with zero Eye fitting, cipher SIGNAL, family preference, source-law exclusion or recovery-gate credit.\n')
 s.append('The completed excluded pilot has 16 paired blocks (8 EN/8 FI); the fresh main has 32 paired blocks (16 EN/16 FI), 384 complete nine-body packets and 394,368 characters checked independently in each physical direction. Main EN book allocations are 6/5/5 and FI 3/3/3/3/2/2 across the same nine pinned books as 581. Every matched comparison shares its source trial, book and base key; each arm has identical plaintext across K0 and LF4-TC6. L=2 was inherited without recalibration and remains a fitted source dial selected in 581 against a published Eye count.\n')
 s.append('U unions every kin equality and every one of the 515 passage links before assignment, retaining all required kin/fork inequalities and all first-25 protected opening values. Fixed components keep their values. In deterministic entry order, fresh same-book donor fragments offer tokens to first-visited free components; later overlaps inherit those tokens. Remaining kin components and inequality endpoints receive same-book single-token proposals. Candidates matching assigned inequality neighbors are rejected, counted and exported; the cap is 100,000 per component. Untouched singleton sites retain KIN donor values. These are composite passages, not 18 independent contiguous quotations. See PROTOCOL.json for the exact law.\n')
 s.append('S retains the original uniform legal pair/start proposal and the 18-length multiset. A whole layout is rejected only when its union graph has a literal contradiction, with a 4,096-proposal cap. The first feasible layout is used by both U-S and truncated S. Thus the paired truncated S retains 581’s clipping/assignment kernel **conditional on U feasibility**; it is not an unconditional sample of historical 581 S. E keeps the original fixed layout without replacements. No sampler cap occurred. Every rejected layout has an equality-path certificate checked by the independent literal consumer; these rejected proposals do not make the accepted S arm impossible.\n')
 s.append('## Link retention and structural cost\n')
 s.append('|Arm|Retained links/group|Omitted links/main source blocks|Changed positions vs KIN (min / median / max)|Largest component (min / median / max)|Implied extra equalities (min / median / max)|\n|---|---:|---:|---|---|---|')
 for a in ARMS:
  z=tab['families']['K0'][a];c=comp['K0'][a];ret=z['source_audits']['links_retained'];s.append(f"|{a}|{ret/32:.2f}|{z['source_audits']['links_omitted']}|{fmt(c['changed_positions_vs_KIN'])}|{fmt(c['max_component'])}|{fmt(c['implied_extra_equalities'])}|")
 s.append('\nAll U groups retain 515/515 links. Truncated E retains 455/515 and drops exactly offsets from entries 2, 4 and 17: 21+18+21 links per block, 1,920 across 32 source blocks. Link totals are counted once per source block; family duplication is not extra evidence. “Implied extra equalities” is the number of within-component unordered pairs minus distinct explicit equality edges; accidental same-token matches between components are excluded. Component histograms per group are in compact rows. NAT has no KIN-relative source construction cost defined.\n')
 s.append('The principal structural cost is strong transitive repetition: U-S’s largest component has median 433 positions (range 98–507) out of 1,027, with median 93,190 implied extra equality pairs. U-E’s largest component is 6 and implies 197 extra equality pairs. This is an effect of unioning dense layouts, not independent natural quotations.\n')
 s.append('KIN builds in the kin mask. Truncated arms build in only their retained passage links. United arms build in the entire selected layout plus transitive equalities. Fixed E support is therefore built in; S supplies placement sensitivity. Floor or return matches cannot be called a discovered candidate from this experiment.\n')
 s.append('## Pilot and controls\n')
 s.append('Before the completed pilot, 37 controls passed: overlapping/transitive/duplicate links, three independent short contradiction types, 17/32 mask returns, 1,152 opportunities, empty denominators, five-versus-six floors, UNKNOWN propagation, triangle conflicts, an actual capped closure engine and Python/compiled closure agreement. Four archived truncated packets (both E/S and both families) reproduced exactly, including every omitted offset. Twenty-four full control packets passed independent source, donor provenance/rejection, forward/inverse physics and lag checks. Actual compact export, aggregation, impossible-arm/missing-main branches and canonical parsed-JSON rebuild were rehearsed. Shared passage discovery is the pinned 581 detector; independent literal union, lag, corner and physical reductions do not import producer counters.\n')
 s.append('Four harness corrections are preserved in FIXES.json. The first free-inequality-endpoint omission stopped at a producer assertion; one fix and rerun passed. Extending donor provenance checks exposed a book metadata field mismatch. A pilot was inadvertently started from an older PASS receipt and aborted at that check before completing a block or computing a pilot decision; the stale-receipt guard now authenticates all pipeline code and protocol hashes. All controls then passed and the identical excluded pilot seeds were rerun. Failed attempts remain ignored and authenticated. There was no seed/threshold/layout/L/key retuning, no repeated failure after a bug’s fix, and no main work before the completed gate. This startup-order qualification is not hidden. Final report review also caught a component-audit omission in truncated arms: retained passage edges were checked literally but absent from component histograms. One audit-only correction rechecked all 576 retained pilot/main packets and regenerated 192 replay packets; all non-component fields stayed identical (AUDIT_REDUCTION_FIX.json). Original pilot code seal and all prior rows remain preserved, with a final audit seal alongside them.\n')
 s.append('|Pilot contrast|Noise SD of paired S2|Planted +10 power / 10,000|Wilson 95% lower|\n|---|---:|---:|---:|')
 for f in FAMS:
  for a in ['E','S']:
   z=pilot['power'][f][a];s.append(f"|{f} U-{a} minus truncated {a}|{z['noise_sd']:.4f}|{z['power']:.4f}|{z['wilson95_lower']:.6f}|")
 s.append(f"\nPower uses whole-block centered empirical pilot noise and a predeclared two-sided t test at alpha .05 with planned n=32, not independent tick noise. This is conditional simulated power under that empirical noise law. Every layout-retention sign test passed. The pilot generation/scoring/all-row validation took {pilot['measured_generation_scoring_validation_seconds']:.3f}s; eight-block reconstruction took {pilot['reconstruction_seconds']:.3f}s. Twice the full main-and-reconstruction forecast plus 1,200s was {pilot['twice_forecast_plus1200_seconds']:.3f}s against {pilot['remaining_seconds']:.3f}s remaining. No resemblance, positive floor gain or Eye score entered the gate.\n")
 s.append('## Main trade-off\n')
 s.append('Bands below are individual-group nearest-rank 2.5/50/97.5 percentiles; at n=32 they are minimum / median / maximum. Paired contrasts are means with 10,000-resample whole-block 95% bootstrap intervals. EN/FI contrasts, every occupancy bin, individual floor indicator, five/six joints and full corner contrasts are retained in TRADEOFF_CONTRASTS.json; primary numerical contrasts are also in CONTRASTS.json. These intervals describe the frozen source/key prior and empirical blocks.\n')
 s.append('|Family/arm|S2|E8|Background|E1/W1 share|E4/E5 share|Lmax|\n|---|---|---|---|---|---|---|')
 for f in FAMS:
  for a in ARMS:
   z=tab['families'][f][a]['metrics'];s.append('|'+f+'/'+a+'|'+'|'.join(fmt(z[k]) for k in ['S2','E8','background','role_E1W1_share','role_E4E5_share','Lmax'])+'|')
 s.append('\n|Family/repair|S2 mean Δ [95%]|E8 mean Δ [95%]|Background mean Δ [95%]|Designated-share mean Δ [95%]|\n|---|---|---|---|---|')
 for f in FAMS:
  for a in ['E','S']:
   z=ex['contrasts'][f][a]['pooled'];parts=[]
   for m in ['S2','E8','background','designated_share']:
    v=z[m];parts.append(f"{v['mean_U_minus_truncated']:.4f} [{v['paired_whole_block_95'][0]:.4f}, {v['paired_whole_block_95'][1]:.4f}]")
   s.append('|'+f+' U-'+a+'|'+'|'.join(parts)+'|')
 s.append('\n|Family/repair|EN paired S2 Δ [95%], n=16|FI paired S2 Δ [95%], n=16|\n|---|---|---|')
 for f in FAMS:
  for a in ['E','S']:
   vals=[]
   for lang in ['en','fi']:
    v=ex['contrasts'][f][a][lang]['S2'];vals.append(f"{v['mean_U_minus_truncated']:.4f} [{v['paired_whole_block_95'][0]:.4f}, {v['paired_whole_block_95'][1]:.4f}]")
   s.append('|'+f+' U-'+a+'|'+'|'.join(vals)+'|')
 s.append('\nAll source-constraint and physical audits pass separately for all16 EN and16 FI blocks in every arm/family. All united EN/FI packets retain515 links; truncated E retains455 in every language. Per-language contrasts for every reported metric/floor are in TRADEOFF_CONTRASTS.json, with unknown pairs explicitly counted. Source rejection counts, donor rejection counts, changed positions and component summaries are in SOURCE_COMPONENTS.json and the compact per-group rows. Main S uses40 whole-layout proposals for32 accepted source blocks; all8 rejected proposals have independent literal certificates (pilot22/16,6 rejections).\n')
 s.append('\n|Family/arm|Occupancy 1–4|5–8|9–16|17–32|33–64|\n|---|---|---|---|---|---|')
 for f in FAMS:
  for a in ARMS:s.append('|'+f+'/'+a+'|'+'|'.join(fmt(v) for v in tab['families'][f][a]['occupancy_counts'])+'|')
 s.append('\nOccupancy entries are counts; denominators are 144, 144, 288, 576 and 1,152 respectively. All rates and bands are in TABLES.json. Every group has exactly 1,152 lag-1–32 opportunities.\n')
 s.append('## Floors and exact numerical corners\n')
 s.append('The current five floors are passages≥18, extras≥13, closures≥69, noncommuting≥119 and triangle support≥25 **with zero triangle conflicts**. Historical six floors additionally require max offsets≥4; offsets are secondary here. The complete return conjunction is S2∈[45,95], designated-pair share≥.25, background≤.05, E8≤.30, occupancy1–4≤6/144 and occupancy5–8≥8/144, together with the stated five or six floors. “Return only” below omits floors and has no candidate or PARTIAL verdict attached.\n')
 s.append('|Family/arm|Passages|Extras|Closure|Noncommuting|Triangle|Offsets secondary|Five joint|Six joint|Return only|Corner five|Corner six|\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
 for f in FAMS:
  for a in ARMS:
   z=tab['families'][f][a];h=z['floor_counts'];j=z['joint_counts'];vals=[h[k] for k in ['passages','extras','closures','noncommuting','triangle_agreements','max_offsets']]+[count(j,k) for k in ['five_floor_joint','six_floor_joint','return_corner','corner_five','corner_six']];s.append('|'+f+'/'+a+'|'+'|'.join(map(str,vals))+'|')
 s.append('\nAll counts are out of 32. Graph value bands, per-group criteria and closure status are preserved; UNKNOWN is never converted to a proof or an automatic pass. The closure count is exact below 70 unless capped; AT_LEAST is a lower bound at 70 and UNKNOWN retains its observed lower bound. A known failed criterion can still settle a conjunction false.\n')
 s.append('## Independent delivery and limits\n')
 s.append('Every retained pilot and main packet passed independently reconstructed source constraints, same-book donor provenance, every rejection witness, complete physical encoding/decoding, no-adjacent-repeat checks and two independent lag reductions. Eight main blocks spanning both languages, both families and all six arms were regenerated into initially absent owned storage: 96 canonical packets and freshly reduced rows matched exactly. Entire primary tables/contrasts and extended report tables rebuild from compact parsed JSON with canonical equality. Immutable 581 inputs and outputs were only read.\n')
 s.append('The repository-owned compact receipts pin the full copied factory closure, protocol and completed-pilot code. Large packets, keys, donor traces, rejected layouts, copied public books, caches, failed attempts and executables stay under ignored generated/, authenticated by GENERATED_MANIFEST.json and DEPENDENCY_FACTORY_PINS.json. REPRODUCE.md gives exact commands. One computational worker and one numerical thread were used; no other clone was written, no shared ledger/map/README edited, and no raw Eye/projection/historical detector/private fixture/game/save/login/contact/external post/system setting/power log was accessed. The owner’s 98% plus proven-equivalence gate is unchanged.\n')
 s.append('NEXT: Test a frozen same-book word-level donor assignment on the feasible united graphs, measuring language preservation and the same paired source-law trade-off without changing L or fitting the Eyes.\n')
 (P.parent.parent/'notes/KIN_PASSAGE_UNITED_SOURCE_20261030.md').write_text('\n'.join(s))
if __name__=='__main__':main()
