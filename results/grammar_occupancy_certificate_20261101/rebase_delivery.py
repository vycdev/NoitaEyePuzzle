print('OCCUPANCY_REBASE_DELIVERY_ENTRY',flush=True)
import os,signal,faulthandler
faulthandler.enable(); signal.alarm(0)
from pathlib import Path
R=Path(__file__).resolve().parent; REPO=R.parents[1]
os.environ.update(TMPDIR=str(R/'generated/tmp'),XDG_CACHE_HOME=str(R/'generated/cache'))
import json,hashlib,subprocess,time

def git(*args): return subprocess.check_output(['git',*args],cwd=REPO,text=True).strip()
def dump(p,x): p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
freeze=json.loads((R/'FREEZE.json').read_text()); rebased=git('rev-parse','HEAD~1')
pins={p:dict(sha256_unchanged=hashlib.sha256((R/p).read_bytes()).hexdigest()==v['sha256'],blob_unchanged=git('rev-parse',rebased+':results/grammar_occupancy_certificate_20261101/'+p)==v['blob']) for p,v in freeze['pins'].items()}
if not all(c['sha256_unchanged'] and c['blob_unchanged'] for c in pins.values()): raise RuntimeError('FROZEN_SOURCE_CHANGED')
provenance=dict(utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),original_paper='08e72f41ad17690bc6ce64d2b7c3af760bed2eb7',rebased_paper=git('rev-parse','HEAD~2'),original_freeze=freeze['original_commit'],original_freeze_utc=freeze['original_utc'],rebased_freeze=rebased,original_delivery='02deb5c4',rebased_delivery=git('rev-parse','HEAD'),onto=git('rev-parse','origin/main'),pins=pins,scientific_repair=False,scientific_rerun=False,push_attempt='Initial push rejected because origin advanced; clean automatic rebase.')
dump(R/'REBASE_PROVENANCE.json',provenance)
ledger=REPO/'notes/IDEAS.md'; text=ledger.read_text(); folds=[]
for step in (840,841):
    rel=f'notes/pending/step{step}_IDEAS_ROWS.md'; path=REPO/rel
    raw=path.read_bytes(); committed=subprocess.check_output(['git','show','HEAD:'+rel],cwd=REPO)
    if raw!=committed: raise RuntimeError('NOT_COMMITTED_READY')
    handoff=raw.decode(); digest=hashlib.sha256(raw).hexdigest()
    if 'completed' not in handoff.lower() and 'COMPLETE' not in handoff: raise RuntimeError('NOT_READY')
    # Normalize only report links from notes/pending to the shared notes ledger.
    normalized=handoff.replace('](../','](')
    folds.append(dict(step=step,path=rel,source_sha256=digest,source_blob=git('rev-parse','HEAD:'+rel),source_text=handoff,link_normalization='](../ -> ]( for notes/IDEAS.md',administrative_only=True))
    block=f'\n<!-- step839 delivery-rebase ready{step} administrative fold sha256:{digest} -->\n'+normalized+'\n'
    marker='## Previous daily summary — November 1, 2026, step836'
    text=text.replace(marker,block+marker,1); path.unlink()
text=text.replace('Fold only committed ready837; shared five-sentence brief/README/map and required checks.','Fold ready837 and newly committed840/841 handoffs after own science seals; shared brief/README/map and required checks.',1)
text=text.replace('837hand-off text/hash retained; planner accepts independent837cadence COMPLETED837/NEXT_DUE842.','837hand-off text/hash retained; planner accepts independent837cadence COMPLETED837/NEXT_DUE842. Delivery rebase folds committed ready840/841 administratively;840initial POST exception/prepilot repair and artifact guard failure,841framing/nonconcatenation limits retained; no scientific replay.',1)
ledger.write_text(text); dump(R/'REBASE_READY_HANDOFFS.json',dict(onto=provenance['onto'],folds=folds,scope='Committed handoff text only; no840/841 scientific directory or running-output access, no dependency/replay/cadence renewal.'))
note=REPO/'notes/GRAMMAR_OCCUPANCY_CERTIFICATE_20261101.md'; body=note.read_text()
body=body.replace('Lane1 folds only the already committed ready837 handoff, retaining its original\ntext/hash.','Lane1 initially folds the already committed ready837 handoff, retaining its original\ntext/hash. After all own science seals, the delivery rebase brings committed ready840\nand841 handoffs; these summaries are folded administratively without opening their\nscientific directories or running outputs.840 retains its initial POST constructor\nexception, pre-pilot repair/reseal and artifact-guard failure;841 retains its\nexternally framed code and failed arbitrary-concatenation qualification. No838\nrepair or cadence renewal is inferred from either. [Rebase provenance](../results/grammar_occupancy_certificate_20261101/REBASE_PROVENANCE.json)\nrecords the original/rebased commit mapping and identical frozen source blobs.')
note.write_text(body)
readme=REPO/'README.md'; body=readme.read_text(); body=body.replace('No840/841running outputs were inspected or awaited.','After own science seals, the delivery rebase brought committed ready840/841 summaries, folded administratively with840\'s initial constructor exception/pre-pilot repair/artifact guard failure and841\'s framing/nonconcatenation limits preserved. No840/841scientific directories or running outputs were inspected or awaited; no replay or cadence renewal.')
readme.write_text(body)
p=REPO/'data/research-map.json'; data=json.loads(p.read_text()); data['history'].insert(0,dict(date='2026-11-01',summary='Step839 delivery push rejected because origin advanced toaa81aee8; clean automatic rebase maps original paper08e72f41 to78a91ffd, original freeze863ca8f1 tod2f4761f, original delivery02deb5c4 to305d7a32. Original freeze ID/UTC/raw commit/source blobs remain in FREEZE; every frozen blob/hash verified identical, no scientific repair or rerun. Rebase brings newly committed ready840/841 handoffs, folded administratively from committed summaries only after all839science seals; no840/841 scientific directories or running outputs opened and no dependency/replay.840FINITE_INTERFACE_COMPLETE/ALIAS_SCOPED retains initial POST no-cover constructor exception/no credit, prepilot repair/reseal/repeated route and pre-pin artifact guard failure; EOF rests.841complete synthetic radius-one geometry retains external framing3labels/source and failed arbitrary concatenation, no efficient high-rate streaming correction proof.837independent completion cadence remains COMPLETED837/NEXT_DUE842; planned titles840/841 and839 extension earn no renewal.835ALIAS_SCOPED/QUALIFIED_PARTIAL/full-pilotfaultsNOT_RUN and838FAILED_REQUIRED_PILOT/no main/no cadence, all earlier810/822/823/824/827/829/834 qualifications and owner98%+equivalence gate unchanged. Shared ledger/README/map administrative update only.'))
p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
# Retain the first successful delivery-check receipts and log before rechecking.
(R/'DELIVERY_CHECKS_BEFORE_REBASE.json').write_bytes((R/'DELIVERY_CHECKS.json').read_bytes())
(R/'generated/map_test_before_rebase.log').write_bytes((R/'generated/map_test.log').read_bytes())
print(json.dumps(provenance,sort_keys=True))
