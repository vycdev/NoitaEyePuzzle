from common import *
def main():
    clock('6 before artifact manifest')
    files=[]
    for p in sorted(GEN.rglob('*')):
        if p.is_file():
            z=pin(p);z['path']=str(p.relative_to(ROOT));files.append(z)
    save('GENERATED_MANIFEST.json',dict(files=files,bytes=sum(z['bytes'] for z in files),regeneration='REPRODUCE.md; fixed namespaces and all source pins in PROTOCOL/INPUT_CLOSURE/BOOK_PINS.'))
    save('ACCESS.json',dict(owned_writes=[str(OUT),str(ROOT/'notes/MARATHON21_SOURCE_LAW_13RUN_20261029.md'),str(ROOT/'notes/pending/step337_IDEAS_ROWS.md')],scientific_read_allowlist=read('INPUT_CLOSURE.json'),read_only_context=['AGENTS.md','notes/IDEAS.md','data/research-map.json','notes/READER_WINDOW_BURSTS_20261029.md','notes/CLASS_GATED_DOSE_20261029.md','notes/MARATHON20_MERGEABLE_DECKS_20261029.md','notes/LF_FAMILY_JOINT_CARD_20261029.md','notes/PERSISTENT_MASK_LAW_INDEPENDENT_REDTEAM_20261029.md','notes/MARATHON18_LATE_RESYNC_20261029.md','notes/MARATHON19_COVARIANT_FORGETTING_20261029.md'],initial_filename_discovery=read('OVERLAP.json')['discovery_correction'],private_fixture_access=False,eye_access=False,other_clone_writes=False,external_post=False,settings_or_unrelated_process_intervention=False))
    clock('6 manifest checkpoint')
if __name__=='__main__':main()
