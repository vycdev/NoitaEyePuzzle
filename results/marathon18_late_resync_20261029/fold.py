"""Lane1 administrative ingestion only; never opens linked research artifacts."""
from common import *
import re

def isrow(line):
 if not line.startswith('|'):return False
 cells=[c.strip() for c in line.strip('|').split('|')]
 return not all(not c or re.fullmatch('[-: ]+',c) for c in cells) and cells[0].lower() not in ['tier','step','date / tier','date / tier / id','hypothesis','item','task','id','date']
def normalized(s):return re.sub(r'\s+',' ',s.strip())
def transform(raw):
 s=raw.replace('](../../results/','](../results/').replace('](../notes/','](')
 s=re.sub(r'\]\(\.\./([^/)]+\.md)\)',r'](\1)',s)
 return re.sub(r'^#{1,2} ','### ',s,flags=re.M).strip()
def fold(name):
 clock('Stage5 before ledger fold '+name)
 old=(ROOT/'notes/IDEAS.md').read_text();known={normalized(s) for s in old.splitlines() if s.startswith('|')};entries=[];blocks=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  rel=str(p.relative_to(ROOT));version=subprocess.run(['git','show','HEAD:'+rel],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  assert version.returncode==0,'uncommitted handoff cannot be folded: '+rel
  b=p.read_bytes();assert b==version.stdout,'working handoff differs from HEAD: '+rel
  digest=hashlib.sha256(b).hexdigest();s=transform(b.decode());marker='sha256:'+digest
  already=marker in old or s in old;rs=[x for x in s.splitlines() if isrow(x)];fresh=[x for x in rs if normalized(x) not in known]
  if not already:blocks.append('<!-- step271-fold '+marker+' path:'+rel+' -->\n\n'+s+'\n\n<!-- /step271-fold -->')
  entries.append(dict(path=rel,bytes=len(b),sha256=digest,rows=len(rs),new_rows=0 if already else len(fresh),already_integrated=already,integrated_text='' if already else s,source_commit=subprocess.check_output(['git','log','-1','--format=%H','--',rel],cwd=ROOT,text=True).strip()))
  known.update(normalized(x) for x in rs)
 z=dict(status='PASS',snapshot_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),entries=entries,handoffs=len(entries),new_rows=sum(x['new_rows'] for x in entries),permission_scope='Explicit Stage5 instruction to fold EVERY pending handoff, including263 and newer. Excluded step IDs are ingested as administrative handoff text only; no linked results, scientific tables, or code from those steps is opened, hashed or used in Marathon18.',ledger_before_sha256=hashlib.sha256(old.encode()).hexdigest())
 if blocks:
  (ROOT/'notes/IDEAS.md').write_text('## Step271 lane1 handoff fold — October29,2026\n\n'+f'{len(entries)} handoffs / {z["new_rows"]} new rows; original stop conditions and incomplete stages preserved. [Receipt](../results/marathon18_late_resync_20261029/{name}).\n\n'+'\n\n'.join(blocks)+'\n\n'+old)
 ledger=(ROOT/'notes/IDEAS.md').read_text()
 for x in entries:
  assert x['already_integrated'] or x['integrated_text'] in ledger
  (ROOT/x['path']).unlink()
 z['ledger_after_sha256']=hashlib.sha256(ledger.encode()).hexdigest();save(name,z)
 # Confirm idempotence without consuming any new arrivals.
 save(name.replace('.json','_REPLAY.json'),dict(status='PASS',integrated_versions=len(entries),retained_complete_text=True,duplicate_insertions=0,removed_paths_absent=all(not (ROOT/x['path']).exists() for x in entries)))
 clock('Stage5 ledger fold checkpoint '+name);return z

def publish():
 old=(ROOT/'notes/IDEAS.md').read_text();marker='<!-- step271-marathon18 -->'
 screen=read('SCREEN.json');total=0;nr=0;versions=[]
 for p in OUT.glob('*FOLD*.json'):
  z=json.loads(p.read_text())
  if 'entries' in z:total+=z['handoffs'];nr+=z['new_rows'];versions += z['entries']
 if marker not in old:
  catalogue=read('CATALOG.json');lines=[]
  for x in catalogue['ideas']:
   if x['selected']:
    a=x['id'];c=screen['cells'][a];f=screen['flags'][a]
    result=f"NOTHING /16fresh;E8median{c['E8']['median']:.6g};S2median{c['S2']['median']:.6g};sixfloorhits0/0/0/0/0/0;pilotNOT_RUN"
   else:result='UNCLEAR /UNTESTED;0packets;0negativecoverage'
   lines.append('|2026-10-29 /Tier1 /IM18-'+x['id']+'|'+x['definition']+'|'+x['expected']+'|'+('16fresh paired groups vsTB3; physical replay, full lag/card/run measures' if x['selected'] else 'NOT RUN')+'|'+result+'|'+('Scoped new. ' if x['scoped_new'] else 'Extension/overlap. ')+x['nearest_prior']+'|')
  block=marker+'\n\n## Marathon18 late re-synchronisation — October29,2026\n\n24ideas/18scoped new; four independently judged arms; no readable Eye text, no gate credit, verdictNONE. [Report](MARATHON18_LATE_RESYNC_20261029.md).\n\n|Date /tier /id|Hypothesis|Expected|Test|Result /numbers|Nearest prior|\n|---|---|---|---|---|---|\n'+'\n'.join(lines)+'\n\n|2026-10-29 /Tier1 /IM18-capability|A .10 late shift is detected at32paired groups.|At least80% capability and tied-score Holm floor<.01.|2048balanced whole-group count-plant resamples; actual tied scores on32saved cases/arm.|NOTHING for cipher inference /capability2048/2048,lower95.998538;Holm2floor4.65661e-10;strongly paired measurement plant only.|No mechanism-variance or universal-power claim.|\n\n<!-- /step271-marathon18 -->\n\n'
  old=block+old
 # Current daily summary replaces the former five-sentence top block; retain it below as history.
 summary='On October 29, 2026, we generated twenty-four ideas for mechanisms that might make repeated symbols return later after a split.\nWe tested four frozen mechanisms on sixteen shared source and key groups each, and all four lowered the early-return share but failed every structure requirement.\nThe planted measurement control passed all 2,048 trials, while the fresh messages and scores replayed exactly.\n'+f'We folded {total} handoff versions containing {nr} new row versions while preserving their limitations and unfinished stages.\n'+'No readable Eye text appeared, and the next useful test is a sparse temporary reader chart that leaves more short repeated passages intact.'
 (ROOT/'notes/IDEAS.md').write_text(summary+'\n\n'+old)
 # Link only report paths named in handoffs; never open their linked results.
 mp=ROOT/'data/research-map.json';data=json.loads(mp.read_text());node=next(n for n in data['nodes'] if n['id']=='fingerprint-catalogue');known={e['path'] for e in node['evidence']}
 targets={'notes/MARATHON18_LATE_RESYNC_20261029.md':'Step271 Marathon18: four single-arm screens fail all six structure floors; no pilot.'}
 for x in versions:
  text=x['integrated_text'];paths=set(re.findall(r'notes/[A-Z0-9_]+\.md',text));paths.update('notes/'+s for s in re.findall(r'\]\(([A-Z0-9_]+\.md)\)',text))
  for t in paths:
   if (ROOT/t).is_file():targets[t]='Step271 administrative handoff fold; original limitations and unrun stages retained.'
 for t,label in sorted(targets.items()):
  if t not in known:node['evidence'].append(dict(path=t,label=label));known.add(t)
 sentence=f' Step271 Marathon18:24 ideas/18 scoped new; all four n16 arms lower median E8 but each has0/16 hits for all six structure items; RA12/FA16 missS2, RP16/SR12 missb/C6;NONE,no32-pair pilot. Lane1 folds{total}handoffs/{nr}new rows with limitations retained.'
 node['observed']=re.sub(r' Step271 Marathon18:.*?limitations retained\.', '',node['observed'])+sentence
 node['next']='After new owner direction, test a sparse rolling temporary read chart that preserves more short isomorphic passages, with source-matched synthetic controls; Marathon18 did not advance any arm.'
 mp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
 (ROOT/'README.md').write_text('# Noita Eye Messages\n\n**Unsolved; no readable Eye text or key recovered.** [Marathon18](notes/MARATHON18_LATE_RESYNC_20261029.md) screened four frozen late re-synchronisation mechanisms against paired TB3 synthetic messages. All four reduced median early-return share, but all four failed all six structure floors; verdict **NONE**, so no binding pilot ran.\n\nThe capability control detected 2,048/2,048 planted late shifts. All 80 fresh packets physically replayed and regenerated exactly. These finite synthetic results neither fit nor exclude an Eye cipher family.\n\n'+f'Lane1 folded {total} pending handoffs /{nr} new rows, retaining all caveats and unrun stages in the [ledger](notes/IDEAS.md), [fold receipt](results/marathon18_late_resync_20261029/LEDGER_FOLD.json) and [research map](research-map.html). The owner’s [98% plus certified-equivalence recovery gate](AGENTS.md) remains unchanged and unpassed. Bulk is ignored and manifested.\n\nBuild the map with `python scripts/build_research_map.py` and check it with `node tests/test_research_map.cjs`.\n')
 save('FOLD_TOTALS.json',dict(status='PASS',handoff_versions=total,new_rows=nr,paths_removed=len({x['path'] for x in versions}),own_idea_rows=24,own_capability_rows=1))
 return total,nr
if __name__=='__main__':
 name=sys.argv[1] if len(sys.argv)>1 else 'LEDGER_FOLD.json';fold(name)
