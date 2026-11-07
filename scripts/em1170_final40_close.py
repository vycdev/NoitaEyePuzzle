"""Add full-schedule control validation after the unchanged frozen campaign."""
from em1170_common import *
def main():
 clock('additional_closeout_before');assert (R/'FINAL1170.json').exists();assert (R/'EYE_NOT_RUN_UNGATED.json').exists();assert not (R/'EYE_IMPORT_STARTED1170.json').exists()
 fr=read(R/'DECODER_FREEZE1170.json');assert all(pin(ROOT/x['path'])==x for x in fr['code']),'A frozen source changed'
 parent=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();old=read(R/'REPLAY1170.json');snapshots=[]
 for name in ('REPLAY1170.json','RESOURCES1170.json','GENERATED_MANIFEST1170.json','FINAL1170.json'):
  src=R/name;dst=R/('INITIAL_CLOSE_'+name);assert not dst.exists();dst.write_bytes(src.read_bytes());snapshots.append(pin(dst))
 note=ROOT/'notes/EMDEC_20261107.md';np=G/'tmp/EMDEC_initial_close.md';np.write_bytes(note.read_bytes());snapshots.append(pin(np))
 subprocess.run([PY,'scripts/em1170_full40.py'],check=True);control=read(R/'CONTROLS_FULL40_1170.json');assert control['status']=='PASS'
 m=child('scripts/em1170_replay_json.py',[],120,'full40_final_replay')
 if m['reason'] in ('TIME','MEMORY'):m=child('scripts/em1170_replay_json.py',[],600,'full40_final_replay_rerun')
 assert m['reason']=='EXIT'
 m=child('scripts/em1170_resources.py',[],120,'resources_full40');assert m['reason']=='EXIT'
 rows=[json.loads(x) for x in (R/'CHILDREN1170.jsonl').read_text().splitlines()];resource=read(R/'RESOURCES1170.json');resource.update(children=len(rows),all_children_reaped=all(x['reaped'] for x in rows),monitor_faults=sum(x['reason']=='MONITOR_FAULT' for x in rows),monitor_reasons=dict(collections.Counter(x['reason'] for x in rows)),peak_all_bytes=max(x['peak_rss_bytes'] for x in rows),peak_production_bytes=max(x['peak_rss_bytes'] for x in rows if not x['tag'].startswith('preflight')),receipt_utc=dt.datetime.now(dt.timezone.utc).isoformat(),awake_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds());write(R/'RESOURCES1170.json',resource)
 sources=read(R/'SOURCES1170.json');resource.update(source_fetch_attempts=len(sources['attempts']),retained_public_books=len(sources['books']),public_book_downloads_note='The12count is retained public corpora; all skipped or failed public source requests are listed separately in SOURCES1170.');write(R/'RESOURCES1170.json',resource)
 new=read(R/'REPLAY1170.json');text=note.read_text();before=f"{old['certified_key_count']} complete certified key records, {old['characters']} emitted characters and {old['enumerated_key_rows_reencrypted']} enumerated reduced key rows";after=f"{new['certified_key_count']} complete certified key records, {new['characters']} emitted characters and {new['enumerated_key_rows_reencrypted']} enumerated reduced key rows";assert before in text;text=text.replace(before,after)
 initial_resource=read(R/'INITIAL_CLOSE_RESOURCES1170.json');text=text.replace(f"{initial_resource['awake_seconds']:.3f} seconds before final documentation",f"{resource['awake_seconds']:.3f} seconds before final documentation").replace(f"All {initial_resource['children']} recorded children",f"All {resource['children']} recorded children").replace(f"peak production RSS {initial_resource['peak_production_bytes']/1024**2:.3f} MiB",f"peak production RSS {resource['peak_production_bytes']/1024**2:.3f} MiB")
 text=text.replace('Final controls repeat after the probability-bookkeeping amendment.','The preplant true-start checks used three passes and repeat after the probability-bookkeeping amendment. Full-schedule closeout verification is recorded below.')
 extra='''## Full-schedule closeout verification

The same two exposed true-key starts were replayed through all40passes, including both sharpening phases. Both retained1,027/1,027letters,27/27successors and83/83naming entries in every iteration, and both full texts independently re-encrypt. Exact-zero support makes the true tables fixed points; this is a supplied-key implementation control, not an unknown-key recovery result. The additional checks run after the sealed fresh tests and the ungated Eye disposition, and change neither. Original closeout receipts are copied under INITIAL_CLOSE_* and retained in Git history. See [CONTROLS_FULL40_1170](../results/emdec_1170_20261107/CONTROLS_FULL40_1170.json) and [FULL40_CLOSEOUT1170](../results/emdec_1170_20261107/FULL40_CLOSEOUT1170.json).

Independent replay initially compared constructor tuple records with their JSON list representation. The corrected verifier normalizes the complete regenerated JSON object, including exact ciphertext and every certificate field. The original failed receipt is preserved in [REPLAY_TYPE_CORRECTION1170](../results/emdec_1170_20261107/REPLAY_TYPE_CORRECTION1170.json); no generator, decoder, sealed output or success rule changed. Generated SVG line-end whitespace was normalized for Git delivery, with the original rendering retained under ignored storage.

'''
 text=text.replace('NEXT: ',extra+'NEXT: ',1);note.write_text(text)
 ledger=ROOT/'notes/IDEAS.md';body=ledger.open(encoding='utf-8',newline='').read();body=body.replace('The fresh tests and their unfinished searches are recorded separately from those early successes.','Fresh practice tests recovered every letter with symbol names supplied, while giving only opening text did not qualify the search for a recovery gate.')
 # Keep the folded bytes verbatim and supply usable report links outside them.
 links=[];raw=body.encode();fold=read(R/'LEDGER_FOLD1170.json')
 for row in fold['files']:
  marker=f'<!-- FOLDED1170 {Path(row["path"]).name} {row["sha256"]} -->\n'.encode();at=raw.index(marker)+len(marker);payload=raw[at:at+row['bytes']];assert hashlib.sha256(payload).hexdigest()==row['sha256']
  for target in re.findall(r'\]\(\.\./([^()]+\.md)\)',payload.decode()):
   if (ROOT/'notes'/target).exists():links.append(target)
 if links and '<!-- FOLDED1170_RESOLVED_LINKS -->' not in body:body+='\n<!-- FOLDED1170_RESOLVED_LINKS -->\n\nFolded handoff reports: '+', '.join(f'[{x.removesuffix(".md")}]({x})' for x in dict.fromkeys(links))+'.\n'
 ledger.write_bytes(body.encode());raw=ledger.read_bytes();foldchecks=[]
 for row in fold['files']:
  marker=f'<!-- FOLDED1170 {Path(row["path"]).name} {row["sha256"]} -->\n'.encode();at=raw.index(marker)+len(marker);assert hashlib.sha256(raw[at:at+row['bytes']]).hexdigest()==row['sha256'];foldchecks.append(dict(path=row['path'],byte_verified_after_final_ledger_edit=True))
 import importlib.metadata,platform
 versions={}
 for name in ('numpy','scipy','matplotlib'):
  try:versions[name]=importlib.metadata.version(name)
  except importlib.metadata.PackageNotFoundError:versions[name]=None
 write(R/'ENVIRONMENT1170.json',dict(python=sys.version,platform=sys.platform,machine=platform.machine(),packages=versions,scope='Closeout environment snapshot; no packages installed by this run. Frozen numeric tables and executables have separate content pins.'))
 write(R/'FULL40_CLOSEOUT1170.json',dict(status='PASS',initial_close_commit=parent,initial_snapshots=snapshots,full_schedule_control=pin(R/'CONTROLS_FULL40_1170.json'),replay=pin(R/'REPLAY1170.json'),resources=pin(R/'RESOURCES1170.json'),frozen_sources_unchanged=True,decoder_or_gate_changes=False,fold_checks=foldchecks,Eye_input_reads=0))
 final=read(R/'FINAL1170.json');final.update(report=pin(note),replay=pin(R/'REPLAY1170.json'),resources=pin(R/'RESOURCES1170.json'),full_schedule_controls=pin(R/'CONTROLS_FULL40_1170.json'),additional_closeout=pin(R/'FULL40_CLOSEOUT1170.json'),measured_awake_seconds=resource['awake_seconds']);write(R/'FINAL1170.json',final)
 mapchecks();write(R/'CHECKS1170.json',dict(status='PASS',map_build_command=[PY,'scripts/build_research_map.py'],map_test_command=['node','tests/test_research_map.cjs'],all_returncodes_zero=True,after_final_ledger_edit=True,artifact_budget='Enforced after staging by the following checkpoint.'));clock('additional_closeout_complete');checkpoint('stage6 full40 true-start controls final byte-verified ledger and independent replay')
if __name__=='__main__':main()
