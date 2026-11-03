from fnob979_common import *
def main():
 checkpoint('stage0_before')
 paths=[OLD/'ENGINE_SPEC.md',OLD/'PILOT_FREEZE.json',OLD/'CELL_TABLE.json',B977/'MODELS.json',B977/'PILOT_FREEZE.json',B977/'TRUTH_DEPARTURES.json',B977/'TRUTH_DEPARTURES.csv',B977/'RECOUNT.json']
 for pat in ['fnc972_*','fnb977_*']:paths+=sorted((ROOT/'scripts').glob(pat))
 for sub in ['inputs','answers','outputs']:paths+=sorted((OG/sub).glob('*.json'))
 paths += [ROOT/m['path'] for m in read(B977/'MODELS.json')['models']]
 write(R/'PINS.json',dict(files={str(p.relative_to(ROOT)):dict(sha256=sha(p),bytes=p.stat().st_size)for p in paths if p.is_file()},policy='Exact named972 plants, witnesses, sources;977 models, sources and departure receipts read-only. No978 outputs; no Eye access before eligible pushed freeze.'))
 write(R/'START.json',dict(start_utc=START.isoformat(),head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),awake_cap_seconds=14400,new_search_cutoff_seconds=11700,pilot_machine_cap_seconds=6600,machine_cap_seconds=12000,workers=1,seed_namespace='979xxxxxx',owned=['scripts/fnob979_*','results/fn_obeam_979_20261103/','notes/FREE_NAMING_ORDERED_BEAM_20261103.md','notes/IDEAS.md','notes/pending/*_IDEAS_ROWS.md','data/research-map.json','research-map.html']))
 write(R/'FOLD_START.json',fold());checkpoint('stage0_checkpoint')
if __name__=='__main__':main()
