"""Deterministic numerical prose from scientific receipts; no new inference."""
import json,csv,math
from pathlib import Path
from inference import NAMES
from counters import FLOORS
D=Path(__file__).resolve().parent

def science(p):
 return {k:p[k] for k in ['verdict','trials','power','all_controls_valid','all_endpoints_completed','excluded_from_main','paired_exploratory']}

def numerical(e,p,rows,cert):
 out=['# Step506 numerical result','',f"Overall verdict: **{p['verdict']}**. Four excluded pilots, eight completed null endpoints; main production groups **0/16**, stopped by the frozen power gate. No unknown readable text appeared or was sought.",'','The finite mathematics concerns the iid uniform-index surrogate. The literal tagged null and floor-word nonlumpability counterexamples are separate.','',
 '|Carrier|N|Feasible P|Quotient states|Lifts/q|Full components|Completion products|Distinct packets|Stationary TV from uniform distinct packets|', '|---|---:|---:|---:|---:|---|---|---:|---:|']
 for c in e['carriers']:
  out.append(f"|{c['name']}|{c['N']}|{c['feasible_P']}|{c['quotient_states']}|{c['lifts']}|{c['full_components']}|{c['completion_products']}|{c['distinct_packets']}|{c['stationary_TV_uniform_packets']:.12g}|")
 out+=['',f"Total feasible P across carriers: {sum(c['feasible_P'] for c in e['carriers'])}; quotient states: {sum(c['quotient_states'] for c in e['carriers'])}. Full/quotient maximum numerical difference: {e['max_full_vs_quotient_error']:.12g}. Horizons0,1,2 also have exact rational P/quotient and cap3 packet checks; horizons16,2048,8192 have outward numerical enclosures.",'',
 '|Carrier|TV to component quotient at2048|TV at8192|Packet TV at2048|Packet TV at8192|8192 total TV error upper|', '|---|---:|---:|---:|---:|---:|']
 for c,cc in zip(e['carriers'],cert['carriers']):
  a,b=[next(x for x in c['horizons'] if x['h']==h) for h in (2048,8192)];err=next(x['certified_TV_upper'] for x in cc['enclosures'] if x['h']==8192)
  out.append(f"|{c['name']}|{a['TV_quotient']:.8g}|{b['TV_quotient']:.8g}|{a['TV_packets']:.8g}|{b['TV_packets']:.8g}|{err:.8g}|")
 out+=['','Values smaller than their error bounds are numerical agreement with the finite component target, not a strictly positive TV estimate. The disconnected carrier remains TV1/2 from its global uniform-P/packet target at every horizon. These are N3–N6 controls, not an N83 mixing certificate.',
 '',f"All positive tiny completion states have failure upper3*2^-1022 at cap100000, under ideal indices and under the enumerated iid floor-word fill law. This is a positive rational bound (log2 upper={cert['carriers'][0]['log2_failure_upper']:.12g}), not zero. EXACT's exp display underflows to0; NUMERICAL_CERTIFICATE supplies the outward interpretation. Zero-completion states have A_C=0 exactly. Maximum total TV enclosure: {max(x['certified_TV_upper'] for c in cert['carriers'] for x in c['enclosures']):.12g} <1e-6.",'',
 'The fixed physical instrument compares h0 with the **pre-fill** reachable-component quotient target: its protected identity-image event has mass1 versus1/3. Sixteen fixed identity events have doubled exact target tail2/43046721. Its two packet-bearing protected sites realize that event. This tests an endpoint observation before success conditioning; successful-packet targets instead use A_C. The instrument does not assert mixing at either production horizon.','',
 '|Pilot trial|Language|h|Accepted|Must-fixed|Protected labels displaced|Repeated endpoint|Status|S2|E8|Six floor bits (P,E,O,C,N,T)|Joint|Closure bound|', '|---|---|---:|---:|---:|---:|---|---|---:|---:|---|---|---|']
 for g in rows:
  for r in g['rows']:
   m=r['measurement'];bits=''.join(str(int(m['hits'][k])) for k in FLOORS);bound=f"[{m['closure_lower']},unbounded]" if m['closure_upper'] is None else str(m['closure_lower'])
   out.append(f"|{g['trial']}|{g['language']}|{r['horizon']}|{r['accepted']}|{r['must']}|{r['protected_image_displacement']}/{r['used']}|{g['repeat_endpoint']}|{r['status']}|{m['S2']}|{m['E8']:.9g}|{bits}|{m['joint']}|{bound}|")
 out+=['','Original H defines all constraints. Null H is independently redetected for endpoint measurement only. The8192 proposal stream extends the2048 prefix, including all self and rejected proposals. Fill starts at random-call offsets4096 and16384; the short fill and long proposal continuation overlap in tagged words. The receipt categories partition every horizon. No endpoint repeated within any pilot pair; caps0/8, invariant failures0/8.','',
 '|Endpoint|2048 hits/4|8192 hits/4|Mean8192−2048|Paired stratified bootstrap95 (exploratory n4)|Exact sign-flip p|Undefined draws/4000|', '|---|---:|---:|---:|---|---:|---:|']
 for k in NAMES:
  x=p['paired_exploratory']['endpoints'][k]
  if k in ('S2','E8'):a=b='—'
  else:
   key=lambda m:m['joint'] if k=='joint' else m['hits'][k]
   a=sum(key(g['rows'][0]['measurement']) for g in rows);b=sum(key(g['rows'][1]['measurement']) for g in rows)
  out.append(f"|{k}|{a}|{b}|{x['mean_difference']:.12g}|{x['interval95']}|{x['signflip_p']:.9g}|{x['undefined_bootstrap_draws']}|")
 power=p['power'];out+=['',f"Predeclared meaningful changes: S2=8 returns, E8=.08, every marginal floor/joint rate=.25. Pilot within-language whole-group SD: S2={power['endpoints']['S2']['within_language_sd']:.9g}, E8={power['endpoints']['E8']['within_language_sd']:.9g}. Normal working80% detectable scales at n16: S2={power['endpoints']['S2']['detectable80_normal_working']:.9g}, E8={power['endpoints']['E8']['detectable80_normal_working']:.9g}. These are unstable four-group plug-in calculations, not guaranteed power.",'',f"The declared monotone Bernoulli rate-change working alternative needs {power['required_discordances']} same-direction discordances at the two-sided Bonferroni9 alpha(.05/9). Power for a25-point change is {power['rate_power']:.12g}; the80% detectable change is {power['detectable80_rate']:.12g}. Every floor/joint endpoint inherits that discrete working-model limit. Observing zero pilot floor differences does not establish zero scatter or power against new rare discordances. E8 and the floor rates fail their prespecified scales, so the production comparison stops as UNPOWERED. No main paired16-group horizon estimate exists.",'',
 'Pilot intervals use4000 shared whole-original resamples, preserving two EN and two FI draws per resample. Undefined E8 stays null and would invalidate that draw rather than becoming0; all4000 pilot draws here are defined. These exploratory pilot summaries are excluded from any main hypothesis test. The sign-flip test requires sign-exchangeability under its working null; fixed tagged trial schedules are not independent random samples from a proved target.',
 '', 'UNPOWERED does not mean NO_DETECTED_HORIZON_EFFECT or MIXED. Even a powered nonrejection would not establish connectivity, uniform completed packets, a valid Eye p-value, a393/228 regrade or recovery-gate credit.']
 return '\n'.join(out)+'\n'

def write(dest,e,p,rows,cert):
 (dest/'NUMERICAL_REPORT.md').write_text(numerical(e,p,rows,cert))
 (dest/'PILOT_SCIENCE.json').write_text(json.dumps(p,indent=2,sort_keys=True)+'\n')

if __name__=='__main__':
 e=json.loads((D/'EXACT.json').read_text());p=science(json.loads((D/'PILOT.json').read_text()));rows=json.loads((D/'PILOT_MEASUREMENTS.json').read_text());cert=json.loads((D/'NUMERICAL_CERTIFICATE.json').read_text());write(D,e,p,rows,cert)
