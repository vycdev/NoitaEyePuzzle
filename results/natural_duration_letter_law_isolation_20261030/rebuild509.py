#!/Users/vycdev/eyeloop/venv/bin/python
"""Empty deterministic seed-to-report rebuild; no source artifacts reused."""
from pipeline509 import *
from controls509 import prose

def main():
 clk('rebuild_start');frozen=json.loads((D/'FREEZE.json').read_text())
 for name,digest in frozen['pins'].items():assert sha(D/name)==digest
 for name,digest in frozen['inherited'].items():assert sha(OLD/name)==digest
 dest=G/'empty_rebuild/main';assert not dest.exists(),'rebuild destination must be empty'
 rows=produce('main',frozen['main_ids'],frozen['main_languages'],'empty_rebuild');report=compare(rows);original=json.loads((D/'MAIN_REPORT.json').read_text());assert canon(report)==canon(original);assert prose(report)==prose(original)
 save(dest/'comparison.json',report);(dest/'prose.txt').write_text(prose(report));initial=G/'run/main';names=sorted(p.name for p in initial.iterdir());assert all(sha(initial/n)==sha(dest/n) for n in names)
 save(D/'REBUILD.json',{'status':'PASS','scientific_files_compared':len(names),'comparison_sha256':hashlib.sha256(canon(report)).hexdigest(),'prose_sha256':hashlib.sha256(prose(report).encode()).hexdigest(),'original':str(initial.relative_to(D)),'rebuilt':str(dest.relative_to(D)),'replayed_seed_ids':frozen['main_ids'],'timing_excluded':True});clk('rebuild_complete')
if __name__=='__main__':main()
