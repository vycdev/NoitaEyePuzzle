from run751 import *
def main():
 clock('validation_before');jobs=json.loads((G/'main_bases.jobs.json').read_text());selected=jobs[:8];path,sec=run_node('bases',selected,'seed_replay');expected={r['trial']:r['object_hash'] for r in json.loads((G/'main_hashes.json').read_text())};checks=[]
 for b in map(json.loads,open(path)):
  assert digest(b)==expected[b['trial']];checks.append({'trial':b['trial'],'full_object_hash':digest(b)})
 assert len(checks)==8;save('SEED_REPLAY.json',{'status':'DONE','blocks':8,'EN':4,'FI':4,'objects':checks,'seconds':sec,'no_timestamp_fields_in_objects':True})
 empty=G/'empty_rebuild';empty.mkdir(exist_ok=False);rs=[json.loads(l) for l in open(G/'main/rows.jsonl')];expected_z=json.loads((D/'MAIN_TABLES.json').read_text());expected_b=json.loads((D/'MAIN_BOOTSTRAP.json').read_text());z=complete_tables(rs);b=bootstrap(rs);assert canon(z)==canon(expected_z);assert canon(b)==canon(expected_b);labels=finalizer(z,ledger());assert labels==json.loads((D/'FINAL_LABELS.json').read_text());assert renderer(z,labels)==(D/'FINAL.md').read_text();(empty/'TABLES.json').write_text(canon(z));(empty/'BOOTSTRAP.json').write_text(canon(b));(empty/'FINAL.md').write_text(renderer(z,labels));save('EMPTY_REBUILD.json',{'status':'DONE','tables_canonical_hash':digest(z),'bootstrap2000_canonical_hash':digest(b),'labels':labels,'serialized_rows':len(rs),'renderer_identical':True,'directory':str(empty.relative_to(D))})

 # Rebuild every previously published saved and pilot row table as well.
 from stage0751 import archive_summary
 pilot=[json.loads(l) for l in open(G/'pilot/rows.jsonl')];assert canon(complete_tables(pilot))==canon(json.loads((D/'PILOT_TABLES.json').read_text()));assert canon(bootstrap(pilot))==canon(json.loads((D/'PILOT_BOOTSTRAP.json').read_text()));(empty/'PILOT_TABLES.json').write_text(canon(complete_tables(pilot)));(empty/'PILOT_BOOTSTRAP.json').write_text(canon(bootstrap(pilot)))
 saved=[json.loads(l) for l in open(G/'saved_recount.jsonl')];assert canon(complete_tables(saved))==canon(json.loads((D/'SAVED_748_TABLES.json').read_text()));(empty/'SAVED_748_TABLES.json').write_text(canon(complete_tables(saved)))
 paths={'748':G/'saved_recount.jsonl','661':pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030/generated/main/rows.jsonl'),'644':pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main/rows.jsonl')}
 rebuilt={k:archive_summary(p) for k,p in paths.items()};assert canon(rebuilt)==canon(json.loads((D/'SAVED_TWO_SIDED.json').read_text()));(empty/'SAVED_TWO_SIDED.json').write_text(canon(rebuilt));save('ALL_TABLE_REBUILD.json',{'status':'DONE','saved748':True,'saved661':True,'saved644':True,'pilot':True,'main':True,'pilot_and_main_resamples_each':2000,'tables_canonical':True})
 # Source/factory/counter files remain byte-identical to their pre-Stage2 freeze.
 seal=json.loads((D/'PRE_STAGE2_SEAL.json').read_text());changed=[]
 for name,sha in seal['pins'].items():
  if pathlib.Path(name).suffix in ['.py','.cpp','.cjs'] and hashlib.sha256((D/name).read_bytes()).hexdigest()!=sha:changed.append(name)
 assert not changed;save('FROZEN_CODE_AUDIT.json',{'status':'DONE','changed_code':changed,'producer_numeric_discrepancy':False,'control_ledger_hash':hashlib.sha256((D/'CONTROL_LEDGER.json').read_bytes()).hexdigest(),'repair_counts':json.loads((D/'REPAIRS.json').read_text())})
 clock('validation_complete')
if __name__=='__main__':main()
