"""Compact post-seal anatomy, bulk manifest, report and side-lane handoff."""
from wd1259_puzzle import *
import numpy as np

def main():
 clock('closeout_begin',True);controls=read(R/'CONTROLS1259.json')if(R/'CONTROLS1259.json').exists()else{};stop=read(R/'STOP1259.json')if(R/'STOP1259.json').exists()else None;stop=stop if stop and stop['status']=='CORRECTNESS_FAILURE' else None;final=read(R/'FINAL1259.json')if(R/'FINAL1259.json').exists()else{};ladder=read(R/'LADDER1259.json')if(R/'LADDER1259.json').exists()else{'rows':[]};anatomy=[]
 for gp in sorted(R.glob('GRADE_width*.json')):
  if '_INITIAL'in gp.stem:continue
  grade=read(gp)
  for row in grade['rows']:
   if row['type']!='plant':continue
   name=gp.stem.removeprefix('GRADE_');case=next(c for c in read(R/('INPUTS_'+name+'.json'))['cases']if c['tag']==row['tag']);a=read(ROOT/case['answer']['path']);ip=read(ROOT/case['input']['path']);op=G/'outputs'/(row['tag']+'.json');prob=np.load(str(op)+'.marginals.npy');rd=read(str(op)+'.round.json');ranks=[];selected=0;total=0;letters=[]
   for j in range(1,27):
    moved=[r for r in range(83)if a['T'][j][r]!=r];pool=set(rd['letters'][j-1]['pool']);selected+=len(set(moved)&pool);total+=len(moved)
    rr=[int(np.flatnonzero(np.argsort(-prob[j,r],kind='stable')==a['T'][j][r])[0])+1 for r in moved];ranks+=rr;letters.append(dict(letter=j,moved_top1=sum(x==1 for x in rr),moved=len(moved),true_moved_rows_in_pool=len(set(moved)&pool),true_original_move_rank=next((i+1 for i,z in enumerate(rd['top_choices'][str(j)])if z['row']==a['T'][j]),None)))
   anatomy.append(dict(tag=row['tag'],support=case['support'],all_moved_rows=len(ranks),all_moved_top1=sum(x==1 for x in ranks)/len(ranks),all_moved_top5=sum(x<=5 for x in ranks)/len(ranks),rank_median=float(np.median(ranks)),rank_max=max(ranks),true_support_rows_selected=selected,true_support_rows=total,query_equivalent_moves_in_top8=sum(z.get('equivalent_on_queries_in_top_r')is not None for z in row['anatomy']['per_letter']),original_moves_in_top8=sum(z['true_original_move_rank']is not None for z in letters),per_letter=letters,certified=row['certified'],query_accuracy=row['accuracy']['counts'],beam_checks=row['anatomy']['beam_checks'],SAT_assumptions=row['anatomy']['assumptions']))
 dump('ANATOMY_FINAL1259',dict(utc=utc(),post_seal_only=True,rows=anatomy))
 d0,d1=1,0;count=[]
 for s in range(2,33):
  d0,d1=d1,(s-1)*(d0+d1)
  if s in ({4,8,12,16,24,32}|{x['support'] for x in ladder['rows']}):count.append(dict(support=s,bits_per_move=math.log2(math.comb(83,s)*d1),key_bits=26*math.log2(math.comb(83,s)*d1),text_bits=6550))
 dump('COUNTING1259',dict(rows=count,scope='C(83,s)*!s for each of 26 independent moves; q supplied, reader exclusions reduce counts; not an identifiability proof.'))
 records=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and not any(x in p.relative_to(G).parts for x in ('cache','tmp'))];dump('BULK_MANIFEST1259',dict(utc=utc(),files=records,total_bytes=sum(p['bytes']for p in records),regenerate=[PY+' -B scripts/wd1259_regenerate.py',PY+' -B scripts/wd1259_regenerate.py --refit',PY+' -B scripts/wd1259_replay.py',PY+' -B scripts/wd1259_finish.py'],regeneration_scope='Exact scientific input hashes; public bodies restored and checked against pins. Frozen timed refits may differ across loads and hardware. Original snapshots and accounting artifacts are preserved by manifest.',python=PY,dependencies=['numpy','scipy','python-sat'],seeds='Explicit in owned scripts and compact INPUTS/check receipts',historical_answers_read=False))
 start=START.isoformat();elapsed=clock('closeout_report',True);highest=final.get('largest_passing',ladder.get('highest_passing'));lines=['# TCWIDE — step 1259','']
 if stop:
  answer='No width frontier was established: Stage 1 stopped at the required correctness check '+str(stop['error'])+'. No fresh width-ladder or cohort plants were made.'
 else:
  failed=[x for x in ladder['rows']if not x['passed']];answer=f'Largest passing tested width: s={highest} (26 independent unknown moves, whole text and names supplied). '
  if failed:answer+='The lowest failing tested width was s='+str(min(x['support'] for x in failed))+'. '
  answer+='s=5 was not tested. At s=6 the soft tables already rank correct moved rows poorly (4.58% top 1), before legal conversion. Exact replay certifies legal moves; unqueried entries need not equal the original key.'
 lines+=[answer,'',f'Start {start}; hard limit 3.5 hours, deadline {DEADLINE.isoformat()}. This report checkpoint is {elapsed:.1f} measured awake seconds on the nonsleeping Mac. Synthetic puzzles only; no Eye read, hash or fit. The recovery gate is unchanged.','', '**Law and frozen method.** W(s) emits, cyclically advances, then applies an independent uniform derangement of a uniform s-card subset. T0 is identity; all other planted moves have exact support s. Inherited reader exclusions condition the draw. Copies of the soft pass, converter, physical replay and exact backend are pinned at ccc8810b5. The smoother changes only its initial expected width; conversion selects s rows by offdiagonal mass at threshold .01, restricted Hungarian/Murty top 8, beam 64, then up to 128 retractable moved-row SAT assumptions. Exact support-s cardinality replaces radius-two restrictions; the fold propagates sound bijection facts. No shared-base model is used. The lower-bracket bisection was recorded before its fresh plants.','', '**Correctness.** Ten full-size known-key round trips (10,270 characters, s=4/8/16/24/32) passed; two injected reset/timing faults were rejected. Three tiny brute-force/converter/SAT exact solution sets agree (domains 4/14/99, one compatible key each). Fitted-table end-to-end checks at s=4 and s=8 on 12 cards recovered both original keys by rounding in 39.785/40.366 seconds, 240 iterations each.']
 if controls.get('status')=='PASS':
  legacy=read(R/'LEGACY1259.json');lines +=[f'The pushed 1256 EN k26 fixture also re-encrypts under the restricted 1249 law in {legacy["seconds"]:.3f} seconds; no retained historical answer was opened.']
 elif stop:
  op=G/'outputs/legacy1256_pilot26_EN.json';o=read(op)if op.exists()else{};sp=Path(str(op)+'.soft.json');soft=read(sp)if sp.exists()else{};rp=Path(str(op)+'.round.json');rounding=read(rp)if rp.exists()else{};lines +=[f'The restricted1256 EN check ended {o.get("status","incomplete")} ({o.get("reason","unknown")}); its soft loss was {soft.get("best_surrogate_loss")}, initial legal replay={rounding.get("initial_replay")}, beam checks={rounding.get("beam_replay_checks")}. This is a solver check failure, not evidence against W(s).']
 lines+=['','| s | Plant moved-row top 1 | Shuffle top 1 | Certified plants | Key-bit estimate / 6,550 |','|---|---:|---:|---:|---:|']
 for d in sorted(ladder['rows'],key=lambda x:x['support']):lines.append(f'|{d["support"]}|{100*d["plant_moved_top1"]:.2f}%|{100*d["shuffle_moved_top1"]:.2f}%|{d["certified"]}/2|{d["counting"]["key_bits"]:.1f}|')
 if not ladder['rows']:lines.append('|not run|—|—|—|see COUNTING1259|')
 times=[]
 for d in sorted(ladder['rows'],key=lambda x:x['support']):
  gg=read(R/('GRADE_width'+str(d['support'])+'.json'));pp=[x['seconds'] for x in gg['rows'] if x['type']=='plant'];cc=[x['seconds'] for x in gg['rows'] if x['type']=='shuffle'];times.append('s='+str(d['support'])+' plants '+ '/'.join(f'{x:.1f}'for x in pp)+'s, controls '+'/'.join(f'{x:.1f}'for x in cc)+'s')
 lines+=['','Accuracy uses queried moved rows on the planted paths; controls use the same masks. Bit estimates are 26 log2(C(83,s) × !s), before reader-exclusion reductions.']
 if times:lines+=['','Call times: '+'; '.join(times)+'.']
 if anatomy:
  lines+=['','**Break anatomy (post-seal).**']
  focus=min([x['support']for x in ladder['rows']if not x['passed']],default=highest or 4)
  for a in [x for x in anatomy if x['support']==focus]:
   lines.append(f'{a["tag"]}: all moved-row top1/top5={100*a["all_moved_top1"]:.2f}/{100*a["all_moved_top5"]:.2f}%; true support selected {a["true_support_rows_selected"]}/{a["true_support_rows"]}, query-equivalent/original moves in top 8 {a["query_equivalent_moves_in_top8"]}/{a["original_moves_in_top8"]} of 26, beam replay checks {a["beam_checks"]}.')
 if anatomy:
  failed=[x for x in ladder['rows']if not x['passed']]
  if failed:
   f=min(failed,key=lambda x:x['support'])
   lines+=['The first binding failure is '+('the predeclared soft-table 90% criterion. Lower ranks and restricted candidate coverage diagnose additional conversion losses; this is not proof that the tables carry no useful information.'if f['plant_moved_top1']<.90 else 'legal conversion/completion: soft moved-row accuracy passes but the assignment/beam/SAT pipeline does not certify both plants.')+' This bounds the frozen solver, not the puzzle family or information-theoretic identifiability.']
 if final.get('cohort'):lines+=['',f'Largest-width sealed cohort: {final["cohort"]["certified"]}/4 certified; null legal keys {final["cohort"]["null_legal"]}/2.']
 else:lines+=['','The cohort and mixed-width pilot were not eligible because no s≥8 passed. Higher widths were not reached. All production calls, if any, have a 600 s inclusive cap; capped searches remain UNKNOWN for family exclusion.']
 lines+=['','**Accounting corrections.** A duplicate-keyword receipt error followed a successful legacy solve. A terminal process-monitor race then mislabelled the successful 124.34 s Finnish s4 output; unchanged original output and exit 0 support its restored certificate. Initial receipts and amendments are preserved, with no plant rerun or solver tuning.\n\nInitial discovery also listed results filenames beyond the exact-path rule; no private or historical-answer contents were opened.\n\n**Sources and receipts.** Eight fresh exact-ID works were pushed before any plant (116b5e53f); the 1,494-file source/reservation audit passes. Three initial flags were only rejected fetch attempts; both receipts are preserved. Outputs are sealed before grading (procedural separation, not OS isolation). [Compact receipts](../results/tcwide_1259_20261110/) include freezes, calls, seals, ranks, exact input replay and bulk hashes. Shared ledgers and historical artifacts are preserved. No readable Eye text appeared; supplied plaintext is synthetic practice material.','']
 report='\n'.join(lines);(ROOT/'notes/TCWIDE_20261110.md').write_text(report)
 next_task='Restore the pinned narrow-law fold for the legacy1256 reproduction, then rerun only the required correctness check before any W(s) ladder.'if stop else ('Separate support-set selection errors from target-assignment errors on fresh W('+str(min([x['support'] for x in ladder['rows'] if not x['passed']],default=highest or 4))+') synthetic plants using supplied support as a diagnostic.')
 summary='We tested how widely each independent letter move can rearrange cards when the complete practice text and card names are supplied. '+('The required correctness replay stopped the width ladder before fresh production tests; no readable Eye text appeared.'if stop else f'The largest passing tested width was {highest}; exact re-encryption and matched controls define this result, and no readable Eye text appeared.')
 pending=summary+'\n\n| Step | Hypothesis | Test | Result |\n|---|---|---|---|\n|1259|Independent W(s) moves remain recoverable as support grows beyond four.|Whole text and names; k26; frozen600s/call;2plants+2whole-text shuffles per width, conditional4+2cohort.|'+('UNCLEAR: required Stage1 check stopped production.'if stop else f'UNCLEAR: largest passing tested s={highest}; '+str([(r['support'],r['certified'],round(100*r['plant_moved_top1'],2),round(100*r['shuffle_moved_top1'],2))for r in ladder['rows']]))+' [Report](../TCWIDE_20261110.md).|\n\nTracked-number row: family=W(s); known letters=whole text and card names; unknown moves=26; budget=600 s inclusive; trials='+str(len(ladder['rows'])*4)+'; certified='+str(sum(x['certified']for x in ladder['rows']))+'; synthetic only; no recovery-gate or Eye credit.\n\nNEXT: '+next_task+'\n'
 tracked=[]
 for d in ladder['rows']:
  g=read(R/('GRADE_width'+str(d['support'])+'.json'));pa=g['aggregate']['plant'];co=g['aggregate']['shuffle'];tracked.append(f"|W({d['support']})|whole text and names|26|600 s|{d['certified']}/2|{pa['moved_top1']}/{pa['moved_rows']}|{co['moved_top1']}/{co['moved_rows']}|")
 if tracked:pending+='\n| Family version | Known letters | Unknown moves | Call budget | Certified | Plant moved top1 | Shuffle moved top1 |\n|---|---|---:|---:|---:|---:|---:|\n'+'\n'.join(tracked)+'\n'
 (ROOT/'notes/pending').mkdir(parents=True,exist_ok=True);(ROOT/'notes/pending/step1259_IDEAS_ROWS.md').write_text(pending);dump('CLOSEOUT1259',dict(utc=utc(),elapsed=clock('closeout_complete',True),largest_passing=highest,stop=stop,readable_eye=False,next=next_task));checkpoint('Final width frontier anatomy report replay and pending rows')
 print(report,flush=True)
if __name__=='__main__':main()
