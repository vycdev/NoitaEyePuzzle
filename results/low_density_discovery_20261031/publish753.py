"""Final descriptive report layer; frozen solver files are not edited."""
import json
from runtime749 import *
import report753 as base
original_data=base.data;original_markdown=base.markdown

def data():
 d=original_data();d['bench_completed']={}
 for m in d['methods']:
  name=m['name'];p=ROOT/(m.get('completion_receipt') or f'BENCH_{name}.json')
  if p.exists():d['bench_completed'][name]=sum(bool(r.get('complete') and r.get('identity')) for r in json.loads(p.read_text()).get('rows',[]))
 d['n13_profile']=read('N13_PROFILE.json') if (ROOT/'N13_PROFILE.json').exists() else None
 d['hoist_proof']=read('HOIST_CNF_PROOF.json');d['timer_audit']=read('TIMER_AUDIT.json');d['bench_completion']=read('BENCH_COMPLETION.json');d['stage1_partial']=read('STAGE1_INTERRUPTED_ATTEMPT.json')
 return d

def markdown(d):
 s=original_markdown(d)
 # Readability corrections only; numeric values remain the serialized values.
 for a,b in [('owner’s98%','owner’s 98%'),('Start2026','Start: 2026'),('worker, all native/numerical pools1','worker, all native/numerical pools 1'),('exactly90,246','exactly 90,246'),('and105,387','and 105,387'),('and2 classes','and 2 classes'),('saved744400002','saved 744400002'),('lead’s27/42CPU','lead’s 27/42 CPU'),('was32.698/45.476CPU','was 32.698/45.476 CPU'),('has57,850','has 57,850'),('variables,1,129,966','variables, 1,129,966'),('clauses,675,791','clauses, 675,791'),('are1,000-conflict','are 1,000-conflict'),('copies121,640,965,056','copies 121,640,965,056'),('creating167,544','creating 167,544'),('than121billion','than 121 billion'),('realizesL117,16.714/site','realizes L117, 16.714/site'),('has30 complete','has 30 complete'),('withA≥4','with A≥4'),('Toycatalogues','Toy catalogues'),('each240seconds','each 240 seconds'),('within240seconds','within 240 seconds'),('at180seconds','at 180 seconds'),('at60seconds','at 60 seconds'),('allA letters','all A letters'),('inequality50*','inequality 50*'),('boundary50correct','boundary 50 correct'),('each1,000','each 1,000')]:s=s.replace(a,b)
 s=s.replace('|N9A5|0/4|','|N9A5|0/4 + 1 uncredited partial|')
 extra='\nThe N9/A5 third launch performed real partial work after two startup stalls, but the running controller exceeded the Stage 1 limit before it was stopped. Its last snapshot is retained in STAGE1_INTERRUPTED_ATTEMPT as **uncredited**, and the three remaining packets were not run. The table distinguishes counted full-cap runs from this partial attempt; no zero discovery cost or empty catalogue is inferred. All 20 previously sealed packet measurements were preserved exactly.\n'
 s=s.replace('## Stage2: oracle doses, report only',extra+'\n## Stage2: oracle doses, report only')
 bench='\n|Method|Complete exact catalogue checks / 30|Final bench status|\n|---|---:|---|\n'
 for m in d['methods']:
  if m['name'] in d['bench_completed']:bench+=f"|{m['name']}|{d['bench_completed'][m['name']]}/30|{m['bench']}|\n"
 bench+='\nM5 completed both requested cold-start controls with no class. No new method passed the entire BENCH. The pinned Glucose4.1 baseline defines the complete reference catalogues and was used only as the requested fallback reference; its REFERENCE status does not count as a new-method pass. The six fresh reference runs therefore test the existing baseline, and the frozen method label may be NOT_BUILT despite six real runs. The persistent completion worker retained all earlier results, used the original Stage 3 deadline and original per-packet caps, and never retried a killed method or a full-cap failure.\n'
 s=s.replace('Paired conflict and CPU ratios,',bench+'\nPaired conflict and CPU ratios,')
 n13='\nThe hoist-only N13 build was still in translation at the 90-second whole-pipeline cap, with zero native solve calls. HOIST_CNF_PROOF checks the concrete table relations on all 30 BENCH inputs and compares full clause-stream hashes on two spot inputs; the translation identity is a proof, not a completed new solver bench. A later build-only profile uses the same 90-second cap and leaves all solver clauses unchanged.\n'
 if d['n13_profile']:
  p=d['n13_profile'];layer=p.get('cnf_recorded_layer')
  n13+=f"The last recorded CNF layer is {layer}; the last snapshot contains {p.get('clauses_at_last_snapshot')} clauses and {p.get('sat_variables_at_last_snapshot')} SAT variables. These are censored construction measurements, not a search result.\n"
  events=p.get('events',[]);entered=[e for e in events if e['event']=='ENTER'];done=[e for e in events if e['event']=='EXIT']
  if entered and not done:
   e=entered[0];n13+=f"Clause {e['clause']:,}, with {e['raw_literals']:,} literals, entered the unchanged clause-adder at {e['wall']:.6f} wall seconds and had not returned by the 90-second cap. The 13.326-second layer snapshot precedes that long call; it is not the total CNF time.\n"
  else:n13+='Long-clause profile receipts: '+str([dict(literals=e['raw_literals'],wall=e['wall'],cpu=e['cpu']) for e in done[:6]])+'.\n'
 n13+='\nThe pinned emitter also tests tautology with `any(-x in row for x in row)` after making `row` a list. A positive selector clause of K distinct literals performs K² failed list-membership comparisons. At N13, K=55,848 gives 3,118,999,104 such comparisons for that clause alone; large support clauses add more work. Replacing membership with a set is an unbuilt translation optimization and receives no discovery credit.\n'
 s=s.replace('## Stage5: six fresh synthetic EYE-framed packets',n13+'\n## Stage5: six fresh synthetic EYE-framed packets')
 s=s.replace('M4 sample/forecast: '+str({k:v for k,v in d['M4'].items() if k not in ['sample','checkpoint']})+'. It is a planning envelope for truncated sample work, not an uncensored full-run result. Persistent learning limits a population-runtime interpretation.', 'M4’s exact BENCH did not finish. Its required 32-cube sample and runtime forecast were NOT_RUN under the rule forbidding unadmitted methods on target-shaped packets. No zero sample count or forecast is substituted. The full two-action dial has (11!)² possible cubes; enumeration is lazy and has no planted values.')
 audit='\nAdditional counter receipt: '+str(d['timer_audit'])+'. Aggregate M5 process CPU readings above wall time are preserved; their cause was not established. Periodic traceback diagnostics were subsequently moved from a watchdog thread to a periodic signal before later children. The self-only audit observed one native thread and matching main-thread/process CPU on the fixed workload. This diagnostic change is post hoc and has no class, score, source or CNF semantics.\n'
 s=s.replace('At least three unbuilt mechanisms, ranked by cheapness times plausibility:',audit+'\nAt least three unbuilt mechanisms, ranked by cheapness times plausibility:')
 s=s.replace('At least three unbuilt mechanisms, ranked by cheapness times plausibility:', 'At least three unbuilt mechanisms, ranked by cheapness times plausibility:\n\n1. Replace quadratic literal-list membership with a set lookup, and prove identical clause bytes on the fixed BENCH. This is the cheapest direct emitter improvement; it does not itself solve unknown keys.')
 s=s.replace('1. Replace the path-index','2. Replace the path-index').replace('2. Add assumption-core','3. Add assumption-core').replace('3. Develop reversible','4. Develop reversible')
 s=s.replace('prove clause-level identity on the fixed BENCH','prove projection equivalence on the fixed BENCH')
 s=s.replace('the three mechanisms above','the four mechanisms above')
 s=s.replace('N9’s realized lengths are in the table.','N9 realizes L119, 13.222/site.')
 s=s.replace('The all-actions/readers cells are detection controls.','The all-actions/readers detection controls both return the planted class and PASS. UNKNOWN in this table means that later catalogue continuation did not exhaust; it does not erase the first class. Two actions is the cheapest dose by supplied integer units that returns a class on both packets: 22 units versus 33 or 48.')
 s=s.replace('M5 claims no exclusion.','Pooled legality counts are 0/2,000, 33/2,000, 0/2,000 and 2/2,000 for action doses 1–4, and 0/2,000 for the swapped-reader diagnostic. GRADIENT therefore describes the broadened diagnostic around supplied keys, not a demonstrated gradient restricted to legal cold-start keys. M5 claims no exclusion.')
 s=s.replace('Exact powers: ≥5/6 atp.9=0.886; ≥2/6 atp.5=0.891; ≥2/6 atp.1=0.114.','Exact binomial powers: P(X≥5 | n=6, p=.9)=.885735; P(X≥2 | n=6, p=.5)=.890625; P(X≥2 | n=6, p=.1)=.114265. The lead’s three rounded figures are correct.')
 s=s.replace('Selection, frozen before fresh generation: **baseline**.','Selection, frozen before fresh generation: **baseline**. Its two N9 controls exhaust with 33 and 2 classes; paired conflict ratios are exactly 1 and 1, while CPU ratios are 1.009 and 1.375. The two saved EYE-framed reference screens reach no class at 180 seconds, after 341,558 and 250,675 conflicts. Both historical-versus-current EYE first-class ratios remain unlocated because both endpoints are censored.')
 for a,b in [('D1 has43,417/43,032 variables and748,905/741,615','D1 has 43,417/43,032 variables and 748,905/741,615'),('inside the23-read','inside the 23-read'),('consumed48.001','consumed 48.001'),('changeF','change F'),('inNA','in N×A'),('The749','The 749'),('about340solve','about 340 solve'),('Each dose has1,000','Each dose has 1,000'),('proved≤4m','proved ≤4m'),('its2,241','its 2,241'),('(limit999)','(limit 999)'),('give2^','give 2^'),('lead’s2^','lead’s 2^'),('pinned800,000','pinned 800,000'),('and8SHA256','and 8 SHA256'),('over32MiB','over 32MiB'),('at least5Sol','at least 5 Sol'),('after749','after 749')]:s=s.replace(a,b)
 if d['label']['method_label'] in ['NO_METHOD_GAIN','NOT_BUILT']:
  s=s[:s.rfind('NEXT:')]+'NEXT: During the five-step discovery rest, prove and benchmark set-based tautology checks on fixed synthetic clause streams, without discovery runs.\n'
 s=s.replace('No installation, external research post,','No package or global installation, external research post,')
 return s

if __name__=='__main__':
 base.data=data;base.markdown=markdown;base.main()
 # Keep the requested pending summary exactly two plain-English sentences.
 pending=ROOT.parents[1]/'notes/pending/step753_IDEAS_ROWS.md';text=pending.read_text();start=text.index('Step753 tested');end=text.index('\n\n|Idea',start);d=data();summary='Step753 measured the fourth-letter discovery wall on anonymous synthetic packets and checked sound solver variants. No new method completed the full benchmark; the result was '+d['label']['method_label']+', with no readable text, Eye access, evidence weight or owner-gate credit.';pending.write_text(text[:start]+summary+text[end:])
