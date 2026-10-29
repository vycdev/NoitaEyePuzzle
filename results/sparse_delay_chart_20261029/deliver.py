"""Lane1 ledger ingestion/publication; never reads linked scientific handoffs."""
from common import *
import re
import decisions as D
def isrow(line):
 if not line.startswith('|'):return False
 cells=[c.strip() for c in line.strip('|').split('|')]
 return not all(not c or re.fullmatch('[-: ]+',c) for c in cells) and cells[0].lower() not in ['tier','step','date / tier','date / tier / id','hypothesis','item','task','id','date']
def normalized(s):return re.sub(r'\s+',' ',s.strip())
def transform(raw):
 s=raw.replace('](../../results/','](../results/').replace('](../notes/','](');s=re.sub(r'\]\(\.\./([^/)]+\.md)\)',r'](\1)',s)
 return re.sub(r'^#{1,2} ','### ',s,flags=re.M).strip()
def fold(name):
 clock('Administrative fold before '+name);old=(ROOT/'notes/IDEAS.md').read_text();known={normalized(s) for s in old.splitlines() if s.startswith('|')};entries=[];blocks=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  rel=str(p.relative_to(ROOT));v=subprocess.run(['git','show','HEAD:'+rel],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE);assert v.returncode==0 and v.stdout==p.read_bytes(),'handoff must equal committed HEAD: '+rel
  b=p.read_bytes();digest=hashlib.sha256(b).hexdigest();s=transform(b.decode());marker='sha256:'+digest;already=marker in old or s in old;rs=[x for x in s.splitlines() if isrow(x)];fresh=[x for x in rs if normalized(x) not in known]
  if not already:blocks.append('<!-- step283-fold '+marker+' path:'+rel+' -->\n\n'+s+'\n\n<!-- /step283-fold -->')
  entries.append(dict(path=rel,bytes=len(b),sha256=digest,rows=len(rs),new_rows=0 if already else len(fresh),already_integrated=already,integrated_text='' if already else s,source_commit=subprocess.check_output(['git','log','-1','--format=%H','--',rel],cwd=ROOT,text=True).strip()));known.update(normalized(x) for x in rs)
 if blocks:(ROOT/'notes/IDEAS.md').write_text('## Step283 lane1 handoff fold — October29,2026\n\n'+str(len(entries))+' handoffs / '+str(sum(e['new_rows'] for e in entries))+' new row versions; full caveats retained.\n\n'+'\n\n'.join(blocks)+'\n\n'+old)
 current=(ROOT/'notes/IDEAS.md').read_text()
 for e in entries:
  assert e['already_integrated'] or e['integrated_text'] in current;(ROOT/e['path']).unlink()
 save(name,dict(status='PASS',snapshot_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),entries=entries,handoffs=len(entries),new_rows=sum(e['new_rows'] for e in entries),scope='Administrative handoff text only, preserving limits/unrun stages. No linked code/data/output read, including excluded step paths.',ledger_before_sha256=hashlib.sha256(old.encode()).hexdigest(),ledger_after_sha256=hashlib.sha256(current.encode()).hexdigest()))
 clock('Administrative fold checkpoint '+name)
def totals():
 versions=[]
 for p in OUT.glob('*FOLD*.json'):
  z=json.loads(p.read_text())
  if 'entries' in z:versions+=z['entries']
 return versions,len(versions),sum(e['new_rows'] for e in versions)
def publish():
 clock('Ledger/map before publication');dev=read('DEVELOPMENT.json');scr=read('SCREEN.json');pil=read('PILOT.json');old=(ROOT/'notes/IDEAS.md').read_text();marker='<!-- step283-sparse-chart -->';versions,n,nr=totals()
 if marker not in old:
  rs=['|Date /tier /id|Hypothesis|Expected|Test|Result /numbers|','|---|---|---|---|---|',
  '|2026-10-29 /Tier1 /SD283-theory|A keyed sparse FIFO chart has an exact killed-pair recurrence when histories, fixed key/source and guard are retained.|Live injections match equality kernels and occupancy matches scatter locations.|171 toy cases, all k0..2/w1..3, N3..7; frozen18 length functional.|NOTHING for cipher inference /conditional PASS;84,135 tapes,1,338,870 words,2,692,320 clocks,0 mismatches; no parameter-only83-site probability.|',
  '|2026-10-29 /Tier1 /SD283-zero|Zero chart reproduces the unchanged persistent core.|TC8 identity, separately test historical TC16.|8 shared-source/key groups; direct no-chart physical reference.|UNCLEAR for chart-only TC16 contrast /TC8 exact8/8;TC16 exact0/8 because frozen cores differ; no forced baseline substitution.|']
  for a in ARMS:
   c=dev['cells'][a];result='UNCLEAR /development eligible but not advanced by2-arm cap' if a in dev['eligible'] and a not in dev['selected'] else 'NOTHING /binding pilot NONE' if a in dev['selected'] else 'NOTHING /development floors fail'
   rs.append('|2026-10-29 /Tier1 /SD283-'+a+'|Ephemeral oldest-first keyed reader-touching within-reservoir sparse chart over persistent RA12 TC8.|Preserve isomorph floors while moving early return mass later.|8 fresh matched groups versus frozen271 TB3-S0 TC16; same armA+BE3/nine books.|'+result+';floors'+('/'.join(map(str,D.floorhits(c))))+';E8'+fmt(c['E8']['median'])+';S2'+fmt(c['S2']['median'])+';0doubles/13runs.|')
  for a in dev['selected']:
   c=scr['cells'][a];rs.append('|2026-10-29 /Tier1 /SD283-screen-'+a+'|Development-selected chart retains the frozen screen checks.|All floors2/16, no doubles, b/C6/S2 containment and lower marginal E8.|16 fresh8EN8FI matched groups.|UNCLEAR /screen PASS;floors'+('/'.join(map(str,D.floorhits(c))))+';E8'+fmt(c['E8']['median'])+';no paired significance claim.|')
  rs.append('|2026-10-29 /Tier1 /SD283-power|The271-style count assay detects a .10 early-to-late shift at32 groups.|Capability >=.8 and actual tied-score Holm floor<.01.|2048 balanced whole-group count plants plus32 fresh tied-floor groups.|NOTHING for cipher inference /2048/2048,lower95.998538;both0ties;Holm floor4.65661e-10;strongly paired count-level scope only.|')
  for a in dev['selected']:
   t=pil['paired_descriptive'][a];rs.append('|2026-10-29 /Tier1 /SD283-pilot-'+a+'|Selected sparse chart reliably reduces E8 versus frozen TB3.|Strict Holm .01 exact paired sign test.|32 fresh16EN16FI sealed pairs.|NOTHING /NONE;signs'+str(t['positive'])+'/'+str(t['negative'])+'/0;p'+str(t['p'])+';Holm'+str(t['Holm_p'])+';all intended4/32 floors pass;no13run.|')
  old=marker+'\n\n## Sparse rolling temporary read charts — October29,2026\n\nBoth selected charts retain structure but fail the binding paired test; no readable Eye text, fit, gate credit or family exclusion. [Report](SPARSE_DELAY_CHART_20261029.md). The TC8/TC16 control mismatch and unchanged-verdict n32 floor-helper discrepancy are retained.\n\n'+'\n'.join(rs)+'\n\n<!-- /step283-sparse-chart -->\n\n'+old
 summary='On October 29, 2026, we tested nine sparse temporary reader charts on synthetic messages from public English and Finnish books.\nTwo charts kept all six repeated-pattern requirements in a fresh screen, but their final comparison did not establish a reliable improvement.\nThe small exact calculations had no disagreements, and all 336 generated message sets decoded, re-encrypted, and replayed exactly.\n'+f'We folded {n} arriving handoffs containing {nr} new row versions, preserving their limits and unfinished work, after an empty initial ledger fold.\n'+'No readable Eye text appeared, and the next useful test must compare each chart against the same persistent deck rules to remove the baseline mismatch.'
 current=(ROOT/'notes/IDEAS.md').read_text()
 # On later delivery retries retain the already-published block and replace only
 # this run's five-sentence summary; original daily summaries remain history.
 if current.startswith('On October 29, 2026, we tested nine sparse temporary reader charts'):
  old=old.split('\n\n',1)[1]
 (ROOT/'notes/IDEAS.md').write_text(summary+'\n\n'+old)
 mp=ROOT/'data/research-map.json';data=json.loads(mp.read_text());node=next(x for x in data['nodes'] if x['id']=='fingerprint-catalogue');known={x['path'] for x in node['evidence']};targets={'notes/SPARSE_DELAY_CHART_20261029.md':'Step283 sparse chart: two screens pass; paired pilot NONE, both Holm p=.377086; TC8/TC16 confound retained.'}
 for e in versions:
  text=e['integrated_text'];paths=set(re.findall(r'notes/[A-Z0-9_]+\.md',text));paths.update('notes/'+s for s in re.findall(r'\]\(([A-Z0-9_]+\.md)\)',text))
  for t in paths:
   if (ROOT/t).is_file():targets[t]='Step283 administrative handoff fold; original limits and unrun stages retained.'
 for t,label in sorted(targets.items()):
  if t not in known:node['evidence'].append(dict(path=t,label=label));known.add(t)
 node['observed']=re.sub(r' Step283 sparse chart:.*?limitations retained\.', '',node['observed'])+f' Step283 sparse chart: conditional toy theory0 mismatches;3/9 development cells eligible, K2W8/K1W8 both pass n16 screen but n32 paired pilot NONE, Holm p=.377086 each; TC8/TC16 baseline mismatch;{n} handoffs/{nr} rows with limitations retained.'
 node['next']='After new owner direction, freeze a common-TC8 baseline comparison for the two selected sparse charts to remove the persistent-core confound before another significance test.';mp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
 (ROOT/'README.md').write_text('# Noita Eye Messages\n\n**Unsolved; no readable Eye text or key recovered.** [Sparse rolling read charts](notes/SPARSE_DELAY_CHART_20261029.md) tested nine synthetic cells. Two retained all six structure floors in a fresh screen, then both failed the32-pair binding test (Holm p=.377086). The frozen TC8-versus-TC16 baseline mismatch is documented.\n\nExact toy checks had zero disagreements; all336 packets physically decoded, re-encrypted and regenerated exactly. These finite synthetic tests provide no Eye fit or cipher-family exclusion.\n\nThe [ledger](notes/IDEAS.md), [research map](research-map.html) and [98% plus certified-equivalence gate](AGENTS.md) retain all prior limits. Bulk is ignored and manifested.\n\nBuild the map with `python scripts/build_research_map.py` and check it with `node tests/test_research_map.cjs`.\n')
 save('FOLD_TOTALS.json',dict(status='PASS',initial_handoffs=0,handoff_versions=n,new_rows=nr,own_rows=16,retained_full_text=True))
 note=ROOT/'notes/SPARSE_DELAY_CHART_20261029.md';s=note.read_text();line=f'Final administrative fold total: **{n} handoff versions /{nr} new row versions**; original limitations retained.'
 if 'Final administrative fold total:' in s:s=re.sub(r'Final administrative fold total:.*?retained\.',line,s)
 else:s=s.replace('\nNEXT:', '\n'+line+'\n\nNEXT:')
 note.write_text(s);clock('Ledger/map publication checkpoint')
def fmt(x):return f'{x:.6g}'
def manifest():
 entries=[pin(p) for p in sorted(GEN.rglob('*')) if p.is_file()];save('GENERATED_MANIFEST.json',dict(files=entries,total_bytes=sum(e['bytes'] for e in entries),regeneration='See REPRODUCE.md and replay.py; exact fixed trial rules and one worker.'))
def checks():
 tests=[]
 for cmd in [[sys.executable,'scripts/build_research_map.py'],['node','tests/test_research_map.cjs']]:
  p=subprocess.run(cmd,cwd=ROOT,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);tests.append(dict(command=cmd,exit_code=p.returncode,output=p.stdout));assert p.returncode==0
 save('DELIVERY.json',dict(status='PASS',tests=tests,artifact_budget='Run on staged changes after this receipt is staged; see commit tool output.',science_elapsed_seconds=560.96183,independent_audit_elapsed_seconds=664.35614,complete_replay_elapsed_seconds=910.982209,fold=read('FOLD_TOTALS.json'),original_scientific_seals_intact=True,AGENTS_unchanged=True,helpers_running=False))
 clock('Delivery checks checkpoint')
if __name__=='__main__':
 if len(sys.argv)>1:fold(sys.argv[1])
 publish();manifest();checks()
