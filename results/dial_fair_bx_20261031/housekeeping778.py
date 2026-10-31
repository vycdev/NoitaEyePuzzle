print('778_HOUSEKEEPING_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import pathlib,json,hashlib,re,datetime,os
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
def save(n,z):(D/n).write_text(json.dumps(z,sort_keys=True,indent=2)+'\n')
def run():
 path=ROOT/'notes/IDEAS.md';text=path.read_text();_,body=text.split('\n\n',1)
 summary='\n'.join([
 'The Eye messages remain unreadable.',
 'An independent rebuild confirmed the earlier comparison, while correcting a claim that confused total hits with hit rates.',
 'Fresh artificial messages tested the delayed reader at its narrower setting, and overlapping matching spans explained many oversized groups.',
 'The comparison cannot change the ranking because one required test was too weak at the planned sample size, and the parallel screens also remained inconclusive.',
 'These results still depend on assumed text matches and give no permission to fit a key to the real messages.'
 ])
 folded=[];sections=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  raw=p.read_text();normalized=re.sub(r'\]\(\.\./([A-Za-z0-9_]+\.md)\)',r'](\1)',raw)
  already=normalized.strip()in body
  if not already:sections.append('<!-- folded '+p.name+' -->\n'+normalized.strip())
  folded.append(dict(path=str(p.relative_to(ROOT)),sha256=hashlib.sha256(raw.encode()).hexdigest(),bytes=len(raw.encode()),already_present=already,links_normalized=True));p.unlink()
 own='''<!-- dial-fair-bx step778 -->
## Step778 — independent rebuild and the delayed reader's w1 BACK3X dial

|Date / Tier / ID|Hypothesis and frozen test|Result and numerical scope|
|---|---|---|
|2026-10-31 /Tier1 /778-rebuild|775's decision survives an independent detector, graph, encoder and paired recount.|UNCLEAR; REBUILD_SLIP: 1,235 pre-cohort blocks plus640 disjoint late controls, zero counter differences;128 corner packets encode exactly;8 saved trials replay.149/150 owner readings agree; MF rate ratio4.42087, not9 (raw hit ratio8.84 at unequal n).775 label holds. [Report](DIAL_FAIR_BX_20261031.md).|
|2026-10-31 /Tier1 /778-giants|W4/E5 −1/−2 overlap and neighbour ties explain giant growth.|DESCRIPTIVE;256 saved blocks per cell. BX exact overlap179/230 giants; deleting−1 leaves≤5 in169/230 versus2/230 for−2. Source largest w1/w2=64/150; removing central sites38/144, full neighbour families19/55. Guaranteed settled largest5 both. Fixed book strata retained; no new law or weight.|
|2026-10-31 /Tier1 /778-power|Both whole-rule planning targets reach.80 through the actual finalizer.|UNPOWERED: K0 atR=.17% power.67205; EVEN-or-better atR=.49% .96230;20,000 replicates/rate and exhaustive exact sign/40% boundaries. Pilot instrument43:8 p3.43356e-7 and175:7 p1.98339e-43;0 doubles,0 drops. Full census still runs.|
|2026-10-31 /Tier1 /778-primary|Frozen w1 BACK3X against unchanged K0_W1,K0_F1 and parent-bound own null.|UNCLEAR; UNPOWERED. n8192 each; CMm5=62/26/42/0. W1BX-only:reference-only62:26 p7.85743e-5,62:42 p.0309632,62:0 p2.16840e-19. Zero null corners bound≤.000450201 at exact95%. No score move or Eye run.|
|2026-10-31 /Tier1 /778-repeats|Repeat the old BX/F1 and unedited W2/F1 comparisons; test the optional inherited F1 fence.|REPORT_ONLY: n4096 BX/F1 CMm5=15:20 pF1=.249780 (old14:40 used8192); W2/F1=23:20 pW2=.380396; CM5F=6:1 pW2=.0625. R63_F1_BX n2048 CMm/CMm5/CM5F=11/3/2. No weight.|
|2026-10-31 /Tier1 /778-validation|All physical, source, null, object and canonical consumer checks pass.|PASS;35,840 originals incl pilot,36,807,680 characters;8,256 null replays;171 fresh CMm5 corners plus64 balanced primary controls;8 fresh and8 saved trial object replays. Main58 whole-trial drops (EN5/FI53),pilot0;no-value draws0;STARTUP_STALL0.2 post-cohort no-value repairs,0 logic/formatting repairs,1 proved bookkeeping receipt correction. Input/ordering/startup qualifications are explicit in the report.|
|2026-10-31 /Tier1 /778-next-power|Decompose the frozen rule's power loss and find the smallest n meeting both80% targets without drawing a cohort.|UNBUILT;10min;subjective plausibility.95;cheapness-times-plausibility5.7;0 empirical credit. Best NEXT, requires new direction.|
|2026-10-31 /Tier1 /778-next-cuts|Certify minimal detector-window bridge cuts in saved w2 giants by book.|UNBUILT;20min;subjective plausibility.8;score2.4;0 empirical credit.|
|2026-10-31 /Tier1 /778-next-books|Freeze a leave-one-public-book-out transport test of the same existing laws.|UNBUILT;60min;subjective plausibility.55;score.55;0 empirical credit.|

The executor applies no scoreboard change. The frozen power failure takes precedence over apparent fresh advantages. All findings are conditional on map/sites plaintext equalities, with no readable unknown Eye text, key-bit removal, cipher SIGNAL, Tier2 promotion, recovery-gate credit or authorization to fit the eyes.
'''
 if '<!-- dial-fair-bx step778 -->'not in body:sections.insert(0,own.strip())
 path.write_text(summary+'\n\n'+'\n\n'.join(sections)+('\n\n'if sections else'')+body)
 mp=ROOT/'data/research-map.json';data=json.loads(mp.read_text(encoding='utf-8-sig'));node=next(n for n in data['nodes']if n['id']=='stateful')
 addition=' Step778 independently rebuilds775 with zero counter differences (REBUILD_SLIP only for MF:4.42-fold rate versus8.84-fold raw hits at unequal n). Frozen w1 BACK3X CMm5=62/8192 versus26 K0_W1,42 K0_F1 and0 own null. The verdict is UNPOWERED: K0 planning power.67205, EVEN-or-better.96230; no scoreboard move. Saved −1/−2 overlap carries179/230 BX giants; deleting−1 breaks169/230 to≤5. All conclusions remain conditional on the map/sites and source prior.'
 if 'Step778 independently'in node['observed']:node['observed']=node['observed'].split(' Step778 independently')[0]
 node['observed']+=addition
 if 'Step778 w1'in node['limits']:node['limits']=node['limits'].split(' Step778 w1')[0]
 node['limits']+=' Step778 w1 and40% are also post hoc. The power gate failed; all report-only/fence outcomes have zero score weight. No result establishes a better Eye fit or removes key bits.'
 node['next']='Decompose the frozen rule’s power loss and compute the smallest sample size meeting both80% targets, without drawing a cohort or fitting the eyes. Keep stopped unknown-key recovery searches stopped until new owner direction.'
 for target,label in [('notes/DIAL_FAIR_BX_20261031.md','Step778 independent rebuild and fair w1 BACK3X census'),('results/dial_fair_bx_20261031/FINAL_LABEL.json','Frozen UNPOWERED verdict; REBUILD_SLIP reporting correction')]:
  if not any(e['path']==target for e in node['evidence']):node['evidence'].append(dict(path=target,label=label))
 data['updated']='2026-10-31';mp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
 save('PENDING_FOLD.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=folded,pending_contents_only=True,no_detailed_776_777_reports_read=True,daily_summary_sentences=5,own_tier1_rows=9,map_existing_node='stateful'))
 print(json.dumps(dict(folded=[x['path']for x in folded],summary_sentences=5,rows=9,map_node='stateful')),flush=True)
if __name__=='__main__':run()
