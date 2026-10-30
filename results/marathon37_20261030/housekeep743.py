"""Lane1 administrative ledger/map closeout, after scientific sealing."""
from common743 import *
import subprocess
def fold():
 origin=subprocess.check_output(['git','rev-parse','origin/main'],cwd=ROOT,text=True).strip();names=subprocess.check_output(['git','ls-tree','-r','--name-only','origin/main','notes/pending'],cwd=ROOT,text=True).splitlines();records=[]
 for name in names:
  if not name.endswith('_IDEAS_ROWS.md'):continue
  p=ROOT/name
  if not p.exists():continue
  b=subprocess.check_output(['git','show','origin/main:'+name],cwd=ROOT);assert p.read_bytes()==b
  with (ROOT/'notes/IDEAS.md').open('ab') as f:f.write(b'\n\n<!-- step743 delivery-only administrative fold: '+name.encode()+b' sha256:'+hashlib.sha256(b).hexdigest().encode()+b' -->\n\n'+b+b'\n')
  records.append(pin(p));p.unlink()
 save('DELIVERY_LEDGER_FOLD.json',{'origin':origin,'status':'PASS','folded':records,'scientific_use':False,'scope':'Administrative byte fold after all source choice, pilot values and failed-control seal. No running-step notes/results opened.'})
 return records
def run():
 clock('housekeeping_before',True);facts=load(P/'REPORT_FACTS.json');source=load(P/'SOURCE_AUDIT.json');sel=load(P/'PILOT_SELECTION.json');cat=load(P/'CATALOG.json');queue=load(P/'UNBUILT_IDEAS.json')['ideas'];folded=fold();text=(ROOT/'notes/IDEAS.md').read_text();assert '## Step743 Marathon37' not in text
 killed=sum(bool(k['fires']) for k in sel['kills'].values());daily=[
 'On October 30, I tested twelve ways that nine messages could share wording while keeping two deck machines fixed.',
 'All twelve produced the required openings and lengths, and three were selected because they moved more repeated text to different positions.',
 f'In the pilot, {killed} of the six source and machine combinations failed the preset checks.',
 'The final audit found a second control accounting error, so the study is marked FAILED_CONTROL and its measurements remain descriptive.',
 'No unknown text was decoded, and a corrected control state adapter is needed before another fresh comparison.'
 ]
 rows=['\n'.join(daily),'','## Step743 Marathon37 — source laws under unchanged machines','','|Date / Tier / ID|Proposal, expectation and nearest prior|Result and scope|','|---|---|---|']
 for c in cat['laws']:
  a=source['laws'][c['id']];nearest=', '.join(x['term'] for x in c['nearest']);selected=c['id'] in load(P/'MENU.json')['laws'];result=f"SOURCE_AUDIT64/64 outer; inherited baseline attempts{a['inherited_baseline_attempts']} shared; same1–4{a['same_bins'][0]:.6f},cross gain{a['cross_gain']:+.6f}. "
  if selected:result+='PILOT256 per host: '+ '; '.join(m+':'+(','.join(sel['kills'][c['id']+'__'+m]['fires']) or 'no kill') for m in ('K0','IRREG_R6_3'))+'. FAILED_CONTROL overall; numerical results descriptive.'
  else:result+='Not in frozen top3;0cipher blocks,0negative cipher coverage.'
  rows.append('|'+ '|'.join([f'2026-10-30 / Tier1 /743-{c["id"]}',c['algorithm']+' Scoped new:'+str(c['scoped_new'])+'. Nearest:'+nearest,result+' [Report](MARATHON37_20261030.md).'])+'|')
 rows += [
 '|2026-10-30 /Tier1 /743-controls|Authenticate740/735/public closure; actual faulty consumers; nine serialized verdicts; independent K0/R63/uniform rule controls; exact boundaries.|Preflight completed; source-retry accounting used the single logic correction with fresh64-block redraw. Final audit found production repair-count primitive0 versus ledger1: second wrong value =>FAILED_CONTROL, no second logic repair. All numerical counts unchanged.|',
 '|2026-10-30 /Tier1 /743-pilot|256 paired EN/FI blocks per source/host,64 common own-null blocks, fixed keys/books; kills before power.|2304 original packets/576 own nulls, every physical/null check;'+str(killed)+'/6 cells killed descriptively. No qualified source result, readable unknown text, Eye read/fit, removed key bits, family exclusion or gate credit.|',
 '|2026-10-30 /Tier1 /743-power-main|At most2 survivors; exact necessary-test caps and whole-rule80% power before2048/1024 fresh census.|NOT_APPLICABLE after frozen failed-control stop; no main. All fully killed cells also need no power branch. Preliminary two-replicate preflight power is only a rehearsal, not power credit.|',
 '|2026-10-30 /Tier1 /743-validation|All originals independently encode/decode; every null;16distinct balanced all-role slow blocks;8seed regenerations; canonical tables/2000 whole-block draws.|Completed pilot validation, all832 source-only full-size checks, final correctly failed-control table rebuild. No scientific counter or comparison changed in the final control-state audit; all rows/initial outputs preserved.|'
 ]
 for q in queue:rows.append('|'+ '|'.join(['2026-10-30 /Tier1 /743-'+q['id'],q['proposal']+' Nearest:'+q['nearest'],f"UNBUILT/UNTESTED; estimated{q['minutes_estimate']}min, subjective score{q['cheapness_times_plausibility']:.3f};0empirical/exclusion coverage."])+'|')
 rows+=['','NEXT: Repair the production finalizer’s control-state accounting and rerun the three frozen source laws on fresh paired blocks.','']
 (ROOT/'notes/IDEAS.md').write_text('\n'.join(rows)+'\n'+text)
 mp=ROOT/'data/research-map.json';x=load(mp);node=next(n for n in x['nodes'] if n['id']=='k0-source-side-lateness')
 node['observed']+=f' Step743 Marathon37:12 source laws/7 scoped new;64 fresh source blocks each, three selected for six unchanged K0/IRREG cells;256 pilot blocks and64 own nulls per role. {killed}/6 cells are descriptively killed. FAILED_CONTROL: a second wrong control-state value0 versus the repair ledger1; no main or weight.'
 node['limits']+=' Step743 preserves all numerical counts but earns no source/cipher or power credit after the literal second-wrong-value stop; all source priors and published targets are post hoc.'
 node['next']='Bind the production finalizer control-state counters to sealed receipts, then rerun the three frozen Marathon37 source laws on fresh paired blocks.'
 node['evidence'] += [{'path':'notes/MARATHON37_20261030.md','label':'Step743 source-law pilot and failed-control audit'},{'path':'results/marathon37_20261030/FINAL_CONTROL_AUDIT.json','label':'Production repair-state mismatch and mandatory stop'}]
 x['updated']='2026-10-30';x['history'].insert(0,{'date':'2026-10-30','summary':'Step743: source-law changes under unchanged machines complete the pilot; final repair-state coherence fails, so no main or family weight.'});mp.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
 save('HOUSEKEEPING.json',{'status':'PASS','folded_handoffs':len(folded),'daily_summary_full_sentences':5,'proposal_rows':12,'unbuilt_rows':6,'additional_control_pilot_power_validation_rows':4,'existing_map_node_updated':'k0-source-side-lateness','new_map_nodes':0,'AGENTS_modified':False});clock('housekeeping_checkpoint',True)
if __name__=='__main__':run()
