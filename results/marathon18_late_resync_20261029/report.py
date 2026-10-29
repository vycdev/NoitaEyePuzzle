"""One report renderer used in saved-data rehearsal and final delivery."""
from common import *
import csv,io

def fmt(x):
 if x is None:return 'missing'
 if isinstance(x,str):return x
 if isinstance(x,bool):return 'P' if x else 'F'
 return f'{x:.6g}' if isinstance(x,float) else str(x)
def interval(z):return fmt(z.get('median'))+' ['+', '.join(fmt(x) for x in z.get('central95',[]))+']'
def table(rows,head):return '| '+' | '.join(head)+' |\n| '+' | '.join(['---']*len(head))+' |\n'+'\n'.join('| '+' | '.join(map(str,r))+' |' for r in rows)+'\n'
def scientific_text(screen,pilot,cap):
 rows=[]
 for a in ARMS:
  c=screen['cells'][a];f=screen['flags'][a]
  rows.append([a,'/'.join('P' if f[k] else 'F' for k in THRESHOLDS),fmt(f['zero_doubles']),fmt(f['b']),fmt(f['C6']),fmt(f['S2']),fmt(f['E8']),interval(c['E8']),interval(c['S2']),'YES' if a in screen['advanced'] else 'NO'])
 s='## Independent 16-packet screens\n\nEach six-floor cell is passages/extras/offsets/closures/noncommuting/triangles, in that order. Each needs2/16 hits; triangles also require no triangle failure. At n16 the central95 endpoints are the sample minimum and maximum, not confidence intervals. P/F means pass/fail. b and C6 require the published reference to be inside the arm’s empirical central95; S2 must contain66. E8 requires a lower arm median than its paired TB3 median.\n\n'
 s+=table(rows,['Arm','Six floors','No doubles','b','C6','S2','E8↓','E8 median [95]','S2 median [95]','Advance'])
 ref=screen['cells']['TB3'];s+='\nPaired TB3: E8 '+interval(ref['E8'])+'; S2 '+interval(ref['S2'])+'; b '+interval(ref['card']['scalars']['b'])+'; C6 '+interval(ref['C6'])+'.\n\n'
 rows=[]
 for a in ['TB3',*ARMS]:
  c=screen['cells'][a]
  rows.append([a,'/'.join(str(c['card']['structure'][k]['hits'][0]) for k in THRESHOLDS),interval(c['card']['scalars']['b']),interval(c['C6']),'/'.join(fmt(x) for x in c['pooled_rates']),str(c['maximum_run']),str(c['runs64']['full']['run13'])])
 s+=table(rows,['Arm','Six hits /16','b','C6','Opportunity-normalised bins1–4/5–8/9–16/17–32/33–64','Max run','Any13-run /16'])
 s+='\nBin rates pool the actual return counts and opportunities; they are occupancies, not first-return hazards. SCREEN.json retains all64 lags and the pooled bin denominators through the per-packet CASES.csv/ignored scores, plus EN/FI summaries. All body pairs stay in one group;36 pairs are not36 independent samples.\n\n'
 rows=[]
 for a in ['TB3',*ARMS]:
  c=screen['cells'][a];rows.append([a,*[interval(c['marginals155'][k]) for k in MARGINAL_NAMES],c['counts']['onset_corner'],fmt(c['card_v3']),fmt(c['provisional_cohort_v5'])])
 s+=table(rows,['Arm','155 F early','155 F late','155 log-rate slope','155 early/flat','Onset /16','Card-v3','Cohort-v5'])
 s+='\nThe155 marginals are C1/S2, C4/S2, opportunity-weighted midpoint log((C+.5)/O) slope, and unsmoothed early/flat ratio. Missing and positive/zero infinity remain explicit. Card-v3 and cohort-v5 are descriptive cohort rules, not per-packet success probabilities. Onset uses b≥110.904, S2≤66, C6≥32.5091324, early*1000≤227*S2.\n\n## Binding pilot\n\n'
 if not screen['advanced']:
  assert pilot['status']=='NOT_RUN';s+='**NOT RUN: no arm passes every screen floor. Verdict NONE for all four arms.** There are no fresh32-pair pilot estimates or p-values; these are unmeasured, not zero. No128-pair main is authorized in this task.\n'
 else:
  assert 'tests' in pilot
  rows=[]
  for a in screen['advanced']:
   c=pilot['cells'][a];t=pilot['tests'][a]
   rows.append([a,pilot['verdict'][a],fmt(t['p']),fmt(t['Holm_p']),f"{t['positive']}/{t['negative']}/{t['ties']}",interval(c['E8']),interval(c['S2']),c['counts']['onset_corner'],c['runs64']['full']['run13']])
  s+=table(rows,['Arm','Verdict','Raw p','Holm p','+/-/ties','E8','S2','Onset /32','13-run /32'])
 return s

def cases_csv(scores):
 cols=['stage','id','trial','language','b','C6','S2','E8',*MARGINAL_NAMES,'Lmax','run13','onset_corner',*['bin'+str(i+1) for i in range(5)],*['opp'+str(i+1) for i in range(5)],*THRESHOLDS]
 f=io.StringIO();w=csv.DictWriter(f,fieldnames=cols);w.writeheader()
 for z in scores:
  q={k:clean(z[k]) for k in cols if k in z};q.update({'bin'+str(i+1):x for i,x in enumerate(z['bins'])});q.update({'opp'+str(i+1):x for i,x in enumerate(z['bin_opportunities'])});w.writerow(q)
 return f.getvalue()
if __name__=='__main__':
 z=scientific_text(read('SCREEN.json'),read('PILOT.json'),read('CAPABILITY.json'));(OUT/'SCIENCE.md').write_text(z)
 scores=rows(GEN/'screen_scores.jsonl')
 if read('SCREEN.json')['advanced']:scores+=rows(GEN/'pilot_scores.jsonl')
 (OUT/'CASES.csv').write_text(cases_csv(scores))
