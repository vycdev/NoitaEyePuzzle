import census as c,hashlib,json
c.stamp('manifest_before')
paths=[c.G/x for x in ('rows.json','census/tables.json','census/table.md','bootstrap.json','factory_rerun/jobs.json','factory_rerun/replay.jsonl','factory_rerun/replay.jsonl.IO.json','separate_rebuild/tables.json','separate_rebuild/table.md','canonical_rebuild/tables.json','canonical_rebuild/table.md','receipts/controls_first_failure.txt','receipts/pilot_before_extra_controls.json')]
paths+=sorted(c.D.glob('*.py'))
records=[]
for p in paths:
 h=hashlib.sha256()
 with p.open('rb') as f:
  for x in iter(lambda:f.read(1048576),b''):h.update(x)
 records.append({'path':str(p.relative_to(c.D)),'bytes':p.stat().st_size,'sha256':h.hexdigest()})
c.put(c.D/'GENERATED_MANIFEST.json',{'status':'PASS','files':records,'input_file_pins':'AUTH.json','nine_book_and_source_pins':'BOOK_PROVENANCE.json','bootstrap_seed':67120261030,'factory_namespace':644000000,'bulk_policy':'ignored task-owned generated files; retained main scientific and reproduction receipts listed','commands':'REPRODUCE.md'});c.stamp('manifest_checkpoint')
